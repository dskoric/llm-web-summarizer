import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import openai
import os
from dotenv import load_dotenv

class SeleniumWebsite:
    def __init__(self, url, options=None, wait_time=10):
        """
        Initialize the SeleniumWebsite with URL and browser options.
        
        Args:
            url (str): The URL of the website to summarize
            options (Options, optional): Selenium browser options. Defaults to None.
            wait_time (int, optional): Time to wait for page to load. Defaults to 10 seconds.
        """
        self.url = url
        self.content = ""
        self.title = ""
        self.summary = ""
        self.wait_time = wait_time
        
        # Load environment variables
        load_dotenv()
        
        # Set OpenAI API key
        openai.api_key = os.getenv("OPENAI_API_KEY")
        
        # Set up browser options if not provided
        if options is None:
            options = Options()
            options.add_argument("--headless")  # Run in headless mode
            options.add_argument("--disable-gpu")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--window-size=1920,1080")
        
        # Initialize the WebDriver
        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )
        
        # Fetch content when initializing
        self.fetch_content()
        
    def fetch_content(self):
        """Fetch and parse web content using Selenium"""
        try:
            # Navigate to the URL
            self.driver.get(self.url)
            
            # Wait for the page to load
            time.sleep(self.wait_time)
            
            # Get page title
            self.title = self.driver.title
            
            # Get page source after JavaScript execution
            page_source = self.driver.page_source
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
                
            # Extract text content
            text = soup.get_text()
            
            # Clean up text: remove extra whitespace and line breaks
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            self.content = '\n'.join(chunk for chunk in chunks if chunk)
            
        except Exception as e:
            print(f"Error fetching {self.url}: {e}")
            self.content = ""
        finally:
            # Close the browser
            self.driver.quit()
            
    def wait_for_element(self, locator, timeout=10):
        """
        Wait for a specific element to be present on the page.
        
        Args:
            locator (tuple): A tuple of (By, value) for the element to wait for
            timeout (int): Maximum time to wait in seconds
            
        Returns:
            WebElement: The found element
        """
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            return element
        except Exception as e:
            print(f"Error waiting for element {locator}: {e}")
            return None
            
    def take_screenshot(self, filename="screenshot.png"):
        """Take a screenshot of the current page"""
        try:
            self.driver.save_screenshot(filename)
            print(f"Screenshot saved as {filename}")
        except Exception as e:
            print(f"Error taking screenshot: {e}")
            
    def summarize(self, model="gpt-3.5-turbo"):
        """Summarize the website content using OpenAI's API"""
        if not self.content:
            print("No content to summarize")
            return
            
        # Truncate content if too long (to avoid API limits)
        max_tokens = 4000  # Adjust based on model's context window
        if len(self.content) > max_tokens * 4:  # Rough estimate of tokens (1 token ≈ 4 chars)
            self.content = self.content[:max_tokens * 4]
            
        # Create prompt for summarization
        prompt = f"""
        Please provide a concise summary of the following web content.
        
        Title: {self.title}
        URL: {self.url}
        
        Content:
        {self.content}
        
        Summary:
        """
        
        try:
            # Make API request to OpenAI
            response = openai.ChatCompletion.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that summarizes web content accurately and concisely."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,  # Adjust as needed
                temperature=0.3  # Lower temperature for more focused summaries
            )
            
            # Extract summary from response
            self.summary = response.choices[0].message['content'].strip()
            
        except Exception as e:
            print(f"Error generating summary: {e}")
            self.summary = "Failed to generate summary"
            
    def display_summary(self):
        """Display the summary of the website content"""
        if not self.summary:
            print("No summary available. Please run summarize() first.")
            return
            
        print(f"Summary of {self.title} ({self.url}):\n")
        print(self.summary)