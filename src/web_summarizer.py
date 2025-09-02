import requests
from bs4 import BeautifulSoup
import openai
import os
from dotenv import load_dotenv

class Website:
    def __init__(self, url):
        self.url = url
        self.content = ""
        self.title = ""
        self.summary = ""
        
        # Load environment variables
        load_dotenv()
        
        # Set OpenAI API key
        openai.api_key = os.getenv("OPENAI_API_KEY")
        
        # Fetch content when initializing
        self.fetch_content()
        
    def fetch_content(self):
        """Fetch and parse web content from the URL"""
        try:
            # Send HTTP request
            response = requests.get(self.url, headers={'User-Agent': 'Mozilla/5.0'})
            response.raise_for_status()  # Raise exception for bad status codes
            
            # Parse HTML content
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract page title
            self.title = soup.title.string if soup.title else "No title found"
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
                
            # Extract text content
            text = soup.get_text()
            
            # Clean up text: remove extra whitespace and line breaks
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            self.content = '\n'.join(chunk for chunk in chunks if chunk)
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching {self.url}: {e}")
            self.content = ""
            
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