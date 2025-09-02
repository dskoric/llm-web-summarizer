import re
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup

def clean_text(text):
    """Clean text by removing extra whitespace and special characters"""
    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\'\"]', '', text)
    return text.strip()

def truncate_text(text, max_length=4000):
    """Truncate text to specified length while preserving sentence boundaries"""
    if len(text) <= max_length:
        return text
    
    # Try to find the last sentence boundary within the limit
    truncated = text[:max_length]
    last_period = truncated.rfind('.')
    last_exclamation = truncated.rfind('!')
    last_question = truncated.rfind('?')
    
    # Use the last sentence boundary if it's within 90% of the max length
    last_boundary = max(last_period, last_exclamation, last_question)
    if last_boundary > max_length * 0.9:
        return text[:last_boundary + 1]
    
    # Otherwise, just truncate at max_length and add ellipsis
    return truncated + '...'

def is_valid_url(url):
    """Check if URL is valid and accessible"""
    try:
        result = urlparse(url)
        if not all([result.scheme, result.netloc]):
            return False
        
        # Check if URL is accessible
        response = requests.head(url, timeout=5, 
                                headers={'User-Agent': 'Mozilla/5.0'})
        return response.status_code == 200
    except:
        return False

def extract_domain(url):
    """Extract domain name from URL"""
    try:
        parsed_url = urlparse(url)
        domain = parsed_url.netloc
        # Remove 'www.' prefix if present
        if domain.startswith('www.'):
            domain = domain[4:]
        return domain
    except:
        return None

def extract_metadata(soup):
    """Extract metadata from BeautifulSoup object"""
    metadata = {
        'title': '',
        'description': '',
        'author': '',
        'publish_date': ''
    }
    
    # Extract title
    if soup.title:
        metadata['title'] = soup.title.string.strip()
    
    # Extract meta description
    meta_desc = soup.find('meta', attrs={'name': 'description'})
    if meta_desc and 'content' in meta_desc.attrs:
        metadata['description'] = meta_desc['content'].strip()
    
    # Extract author
    meta_author = soup.find('meta', attrs={'name': 'author'})
    if meta_author and 'content' in meta_author.attrs:
        metadata['author'] = meta_author['content'].strip()
    
    # Extract publish date
    meta_date = soup.find('meta', attrs={'name': 'date'})
    if meta_date and 'content' in meta_date.attrs:
        metadata['publish_date'] = meta_date['content'].strip()
    
    return metadata

def estimate_tokens(text):
    """Estimate number of tokens in text (rough approximation)"""
    # Simple approximation: 1 token ≈ 4 characters
    return len(text) // 4