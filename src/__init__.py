"""
LLM Web Summarizer Package

This package provides tools for summarizing web content using Large Language Models.
"""

from .web_summarizer import Website
from .utils import (
    clean_text,
    truncate_text,
    is_valid_url,
    extract_domain,
    extract_metadata,
    estimate_tokens
)

__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

__all__ = [
    'Website',
    'clean_text',
    'truncate_text',
    'is_valid_url',
    'extract_domain',
    'extract_metadata',
    'estimate_tokens'
]