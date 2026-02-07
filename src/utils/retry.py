"""Retry utility for OpenAI API calls"""
import time
from typing import Callable, Any, TypeVar, Optional
from openai import OpenAI, APIError, RateLimitError, APIConnectionError, APITimeoutError

import config

T = TypeVar('T')

# Retryable exceptions
RETRYABLE_EXCEPTIONS = (
    RateLimitError,
    APIConnectionError,
    APITimeoutError,
    APIError,  # Will check status code for 500-level errors
)

# Max retry attempts
MAX_RETRIES = int(getattr(config, 'MAX_API_RETRIES', 3))
# Base retry delay
BASE_RETRY_DELAY = float(getattr(config, 'BASE_RETRY_DELAY', 2.0))


def retry_api_call(
    func: Callable[[], T],
    operation_name: str = "API call",
    max_retries: int = MAX_RETRIES,
    base_delay: float = BASE_RETRY_DELAY,
) -> T:
    """Retry an OpenAI API call with exponential backoff"""
    last_exception = None
    
    for attempt in range(max_retries + 1):
        try:
            return func()
        except RETRYABLE_EXCEPTIONS as e:
            # Only retry 500-level server errors for generic APIError
            if isinstance(e, APIError) and not isinstance(e, (RateLimitError, APIConnectionError, APITimeoutError)):
                if hasattr(e, 'status_code') and e.status_code and (e.status_code < 500 or e.status_code >= 600):
                    # Not a server error
                    if config.VERBOSE:
                        print(f"  ✗ {operation_name} failed with non-retryable error: {e}")
                    raise
            
            last_exception = e
            if attempt < max_retries:
                delay = base_delay * (2 ** attempt)
                
                # Check for retry_after hint in rate limit errors
                if isinstance(e, RateLimitError) and hasattr(e, 'response') and e.response:
                    retry_after = e.response.headers.get('retry-after')
                    if retry_after:
                        try:
                            delay = float(retry_after)
                        except (ValueError, TypeError):
                            pass
                
                if config.VERBOSE:
                    print(f"  ⚠ {operation_name} failed (attempt {attempt + 1}/{max_retries + 1}): {e}")
                    print(f"    Retrying in {delay:.1f} seconds...")
                
                time.sleep(delay)
            else:
                # All retries failed
                if config.VERBOSE:
                    print(f"  ✗ {operation_name} failed after {max_retries + 1} attempts: {e}")
                raise
        except Exception as e:
            # Non-retryable exception
            if config.VERBOSE:
                print(f"  ✗ {operation_name} failed with non-retryable error: {e}")
            raise
    
    # Fallback
    if last_exception:
        raise last_exception
    raise RuntimeError(f"{operation_name} failed unexpectedly")
