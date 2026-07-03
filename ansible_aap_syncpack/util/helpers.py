"""
Helper utilities for AAP 2.7 SyncPack
"""

import time
import logging
from typing import Optional, Any, Callable
import requests


def retry_on_failure(func: Callable, max_retries: int = 3, delay: int = 5,
                    logger: Optional[logging.Logger] = None) -> Any:
    """
    Retry a function on failure with exponential backoff
    
    Args:
        func: Function to execute
        max_retries: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        logger: Optional logger instance
        
    Returns:
        Result of successful function execution
        
    Raises:
        Last exception if all retries fail
    """
    logger = logger or logging.getLogger(__name__)
    
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = delay * (2 ** attempt)  # Exponential backoff
                logger.warning(f"Attempt {attempt + 1} failed: {str(e)}. Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                logger.error(f"All {max_retries} attempts failed")
                raise


def validate_http_response(response: requests.Response, expected_status: int = 200,
                          logger: Optional[logging.Logger] = None) -> dict:
    """
    Validate HTTP response and return JSON data
    
    Args:
        response: HTTP response object
        expected_status: Expected HTTP status code
        logger: Optional logger instance
        
    Returns:
        JSON response data
        
    Raises:
        RuntimeError: If response status doesn't match expected
    """
    logger = logger or logging.getLogger(__name__)
    
    if response.status_code != expected_status:
        error_msg = f"HTTP {response.status_code}: {response.text}"
        logger.error(error_msg)
        raise RuntimeError(error_msg)
    
    try:
        return response.json()
    except ValueError:
        logger.warning("Response is not valid JSON")
        return {}


def sanitize_url(url: str) -> str:
    """
    Sanitize URL by removing trailing slashes and normalizing format
    
    Args:
        url: URL to sanitize
        
    Returns:
        Sanitized URL
    """
    return url.rstrip('/')


def mask_sensitive_data(data: str, show_chars: int = 4) -> str:
    """
    Mask sensitive data for logging
    
    Args:
        data: Sensitive string to mask
        show_chars: Number of characters to show at start
        
    Returns:
        Masked string
    """
    if not data or len(data) <= show_chars:
        return "***"
    return f"{data[:show_chars]}***"
