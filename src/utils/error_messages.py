"""Error message utilities"""
from typing import Optional, Dict, Any
from openai import APIError, RateLimitError, APIConnectionError, APITimeoutError


class ErrorMessageFormatter:
    """Formats errors into simple messages"""
    
    @staticmethod
    def format_api_error(error: Exception, operation: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Format API error into a simple message"""
        context_str = ""
        if context:
            context_items = [f"{k}: {v}" for k, v in context.items()]
            context_str = f" ({', '.join(context_items)})"
        
        if isinstance(error, RateLimitError):
            return f"Rate limit exceeded while {operation}{context_str}. Wait a few minutes and try again."
        
        elif isinstance(error, APIConnectionError):
            return f"Connection failed while {operation}{context_str}. Check your internet and API key."
        
        elif isinstance(error, APITimeoutError):
            return f"Request timed out while {operation}{context_str}. Try again."
        
        elif isinstance(error, APIError):
            status_code = getattr(error, 'status_code', None)
            if status_code == 401:
                return f"Invalid API key while {operation}{context_str}. Check your OPENAI_API_KEY."
            elif status_code == 429:
                return f"Too many requests while {operation}{context_str}. Wait and try again."
            elif status_code and 500 <= status_code < 600:
                return f"OpenAI server error while {operation}{context_str}. Try again later."
            else:
                error_msg = str(error) or "Unknown API error"
                return f"API error while {operation}{context_str}: {error_msg}"
        
        else:
            error_msg = str(error) or "Unknown error"
            return f"Error during {operation}{context_str}: {error_msg}"
    
    @staticmethod
    def format_file_error(error: Exception, file_path: str, operation: str) -> str:
        """Format file error into a simple message"""
        error_type = type(error).__name__
        
        if isinstance(error, FileNotFoundError):
            return f"File not found: {file_path}"
        
        elif isinstance(error, PermissionError):
            return f"Permission denied {operation} file: {file_path}"
        
        elif isinstance(error, (UnicodeDecodeError, UnicodeEncodeError)):
            return f"Encoding error {operation} file: {file_path}"
        
        else:
            error_msg = str(error) or "Unknown error"
            return f"Error {operation} file {file_path}: {error_msg}"
    
    @staticmethod
    def format_validation_error(error_type: str, details: str, suggestions: Optional[list] = None) -> str:
        """Format validation error into a simple message"""
        msg = f"{error_type} validation failed: {details}"
        
        if suggestions:
            msg += f" Suggestions: {', '.join(suggestions)}"
        
        return msg
    
    @staticmethod
    def format_transformation_error(phase: str, error: Exception, context: Optional[Dict[str, Any]] = None) -> str:
        """Format transformation error into a simple message"""
        context_str = ""
        if context:
            context_items = [f"{k}: {v}" for k, v in context.items()]
            context_str = f" ({', '.join(context_items)})"
        
        error_msg = str(error) or "Unknown error"
        return f"Transformation failed during {phase}{context_str}: {error_msg}"


def get_user_friendly_error(error: Exception, operation: str, **context) -> str:
    """Get a simple error message for an exception"""
    formatter = ErrorMessageFormatter()
    
    # Check if it's an API error
    if isinstance(error, (APIError, RateLimitError, APIConnectionError, APITimeoutError)):
        return formatter.format_api_error(error, operation, context if context else None)
    
    # Check if it's a file error
    if isinstance(error, (FileNotFoundError, PermissionError, UnicodeDecodeError, UnicodeEncodeError)):
        file_path = context.get('file_path', 'unknown file')
        file_operation = context.get('file_operation', 'accessing')
        return formatter.format_file_error(error, file_path, file_operation)
    
    # Generic error
    return formatter.format_transformation_error(operation, error, context if context else None)
