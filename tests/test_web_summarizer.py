import unittest
from unittest.mock import patch, MagicMock
import requests
from bs4 import BeautifulSoup
from src.web_summarizer import Website

class TestWebsite(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.test_url = "https://example.com"
        self.test_html = """
        <html>
            <head>
                <title>Test Page</title>
                <meta name="description" content="Test description">
                <meta name="author" content="Test Author">
            </head>
            <body>
                <h1>Test Heading</h1>
                <p>This is a test paragraph with some content to summarize.</p>
                <p>Another paragraph with more content for testing purposes.</p>
                <script>console.log("This should be removed");</script>
                <style>body { color: red; }</style>
            </body>
        </html>
        """
        self.test_summary = "This is a test summary of the web content."
        
    @patch('requests.get')
    def test_fetch_content_success(self, mock_get):
        """Test successful content fetching and parsing."""
        # Mock the response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = self.test_html
        mock_get.return_value = mock_response
        
        # Create Website instance
        website = Website(self.test_url)
        
        # Verify content was fetched and parsed correctly
        self.assertEqual(website.title, "Test Page")
        self.assertIn("Test Heading", website.content)
        self.assertIn("test paragraph", website.content)
        self.assertNotIn("console.log", website.content)  # Script should be removed
        self.assertNotIn("body { color: red; }", website.content)  # Style should be removed
        
    @patch('requests.get')
    def test_fetch_content_failure(self, mock_get):
        """Test content fetching failure."""
        # Mock a failed request
        mock_get.side_effect = requests.exceptions.RequestException("Connection error")
        
        # Create Website instance
        website = Website(self.test_url)
        
        # Verify content is empty
        self.assertEqual(website.content, "")
        
    @patch('openai.ChatCompletion.create')
    @patch('requests.get')
    def test_summarize_success(self, mock_get, mock_openai):
        """Test successful summarization."""
        # Mock the response for content fetching
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = self.test_html
        mock_get.return_value = mock_response
        
        # Mock the OpenAI API response
        mock_openai.return_value = {
            'choices': [{'message': {'content': self.test_summary}}]
        }
        
        # Create Website instance and summarize
        website = Website(self.test_url)
        website.summarize()
        
        # Verify summary was generated correctly
        self.assertEqual(website.summary, self.test_summary)
        
        # Verify OpenAI was called with correct parameters
        mock_openai.assert_called_once()
        args, kwargs = mock_openai.call_args
        self.assertEqual(kwargs['model'], "gpt-3.5-turbo")
        self.assertEqual(len(kwargs['messages']), 2)
        self.assertIn("Test Page", kwargs['messages'][1]['content'])
        
    @patch('requests.get')
    def test_summarize_no_content(self, mock_get):
        """Test summarization when no content is available."""
        # Mock a failed request
        mock_get.side_effect = requests.exceptions.RequestException("Connection error")
        
        # Create Website instance and try to summarize
        website = Website(self.test_url)
        website.summarize()
        
        # Verify summary is empty
        self.assertEqual(website.summary, "")
        
    @patch('openai.ChatCompletion.create')
    @patch('requests.get')
    def test_summarize_api_error(self, mock_get, mock_openai):
        """Test summarization when OpenAI API fails."""
        # Mock the response for content fetching
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = self.test_html
        mock_get.return_value = mock_response
        
        # Mock an OpenAI API error
        mock_openai.side_effect = Exception("API error")
        
        # Create Website instance and summarize
        website = Website(self.test_url)
        website.summarize()
        
        # Verify summary indicates failure
        self.assertEqual(website.summary, "Failed to generate summary")
        
    @patch('builtins.print')
    @patch('openai.ChatCompletion.create')
    @patch('requests.get')
    def test_display_summary(self, mock_get, mock_openai, mock_print):
        """Test displaying the summary."""
        # Mock the response for content fetching
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = self.test_html
        mock_get.return_value = mock_response
        
        # Mock the OpenAI API response
        mock_openai.return_value = {
            'choices': [{'message': {'content': self.test_summary}}]
        }
        
        # Create Website instance, summarize, and display
        website = Website(self.test_url)
        website.summarize()
        website.display_summary()
        
        # Verify print was called with correct summary
        mock_print.assert_called()
        args, kwargs = mock_print.call_args
        self.assertIn(self.test_summary, str(args))
        
    @patch('builtins.print')
    def test_display_summary_no_summary(self, mock_print):
        """Test displaying when no summary is available."""
        # Create Website instance without content
        website = Website(self.test_url)
        website.display_summary()
        
        # Verify print was called with error message
        mock_print.assert_called_with("No summary available. Please run summarize() first.")
        
    @patch('requests.get')
    def test_long_content_truncation(self, mock_get):
        """Test that very long content is truncated for summarization."""
        # Create a very long HTML content
        long_content = "<p>" + "This is a test sentence. " * 1000 + "</p>"
        long_html = f"<html><head><title>Long Page</title></head><body>{long_content}</body></html>"
        
        # Mock the response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = long_html
        mock_get.return_value = mock_response
        
        # Create Website instance
        website = Website(self.test_url)
        
        # Verify content was truncated (should be much shorter than original)
        self.assertLess(len(website.content), len(long_content))
        
    @patch('requests.get')
    def test_content_cleaning(self, mock_get):
        """Test that content is properly cleaned."""
        # Mock the response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = self.test_html
        mock_get.return_value = mock_response
        
        # Create Website instance
        website = Website(self.test_url)
        
        # Verify extra whitespace is removed
        self.assertNotIn("  ", website.content)  # No double spaces
        self.assertNotIn("\n\n", website.content)  # No double newlines
        
        # Verify content contains expected text
        self.assertIn("Test Heading", website.content)
        self.assertIn("test paragraph", website.content)

if __name__ == '__main__':
    unittest.main()