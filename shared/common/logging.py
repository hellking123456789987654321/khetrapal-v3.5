"""
Structured Logging System

Provides centralized, structured logging with:
- JSON formatting for machine parsing
- Context injection (trace_id, user_id, etc.)
- Multiple output destinations
- Log level management
- Performance metrics
- Security event logging
"""

import logging
import sys
import json
import traceback
from datetime import datetime
from typing import Any, Dict, Optional
from pathlib import Path
from contextvars import ContextVar
from pythonjsonlogger import jsonlogger


# Context variables for request tracking
trace_id_ctx: ContextVar[Optional[str]] = ContextVar('trace_id', default=None)
user_id_ctx: ContextVar[Optional[str]] = ContextVar('user_id', default=None)
request_id_ctx: ContextVar[Optional[str]] = ContextVar('request_id', default=None)


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter with additional context"""
    
    def add_fields(self, log_record: Dict[str, Any], record: logging.LogRecord, message_dict: Dict[str, Any]) -> None:
        """Add custom fields to log record"""
        super().add_fields(log_record, record, message_dict)
        
        # Add timestamp
        log_record['timestamp'] = datetime.utcnow().isoformat() + 'Z'
        
        # Add log level
        log_record['level'] = record.levelname
        
        # Add logger name
        log_record['logger'] = record.name
        
        # Add context from contextvars
        trace_id = trace_id_ctx.get()
        if trace_id:
            log_record['trace_id'] = trace_id
        
        user_id = user_id_ctx.get()
        if user_id:
            log_record['user_id'] = user_id
        
        request_id = request_id_ctx.get()
        if request_id:
            log_record['request_id'] = request_id
        
        # Add exception information if present
        if record.exc_info:
            log_record['exception'] = {
                'type': record.exc_info[0].__name__,
                'message': str(record.exc_info[1]),
                'traceback': traceback.format_exception(*record.exc_info)
            }
        
        # Add source location
        log_record['source'] = {
            'file': record.pathname,
            'line': record.lineno,
            'function': record.funcName
        }


class StructuredLogger:
    """Structured logger with context management"""
    
    def __init__(self, name: str, level: str = "INFO", output: str = "stdout"):
        self.name = name
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level.upper()))
        self.logger.propagate = False
        
        # Remove existing handlers
        self.logger.handlers.clear()
        
        # Add handler based on output
        if output == "stdout":
            handler = logging.StreamHandler(sys.stdout)
        elif output == "stderr":
            handler = logging.StreamHandler(sys.stderr)
        else:
            # File output
            handler = logging.FileHandler(output)
        
        # Set JSON formatter
        formatter = CustomJsonFormatter(
            '%(timestamp)s %(level)s %(name)s %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def _log(self, level: str, message: str, **kwargs) -> None:
        """Internal logging method"""
        extra = {'extra_fields': kwargs}
        getattr(self.logger, level)(message, extra=extra)
    
    def debug(self, message: str, **kwargs) -> None:
        """Log debug message"""
        self._log('debug', message, **kwargs)
    
    def info(self, message: str, **kwargs) -> None:
        """Log info message"""
        self._log('info', message, **kwargs)
    
    def warning(self, message: str, **kwargs) -> None:
        """Log warning message"""
        self._log('warning', message, **kwargs)
    
    def error(self, message: str, **kwargs) -> None:
        """Log error message"""
        self._log('error', message, **kwargs)
    
    def critical(self, message: str, **kwargs) -> None:
        """Log critical message"""
        self._log('critical', message, **kwargs)
    
    def exception(self, message: str, **kwargs) -> None:
        """Log exception with traceback"""
        self.logger.exception(message, extra={'extra_fields': kwargs})
    
    def security_event(
        self,
        event_type: str,
        severity: str,
        message: str,
        **kwargs
    ) -> None:
        """Log security event"""
        self.info(
            message,
            event_type=event_type,
            severity=severity,
            security_event=True,
            **kwargs
        )
    
    def audit(
        self,
        action: str,
        resource: str,
        result: str,
        **kwargs
    ) -> None:
        """Log audit event"""
        self.info(
            f"Audit: {action} on {resource} - {result}",
            audit_event=True,
            action=action,
            resource=resource,
            result=result,
            **kwargs
        )
    
    def performance(
        self,
        operation: str,
        duration_ms: float,
        **kwargs
    ) -> None:
        """Log performance metric"""
        self.info(
            f"Performance: {operation} took {duration_ms:.2f}ms",
            performance_metric=True,
            operation=operation,
            duration_ms=duration_ms,
            **kwargs
        )


class LogContext:
    """Context manager for adding context to logs"""
    
    def __init__(
        self,
        trace_id: Optional[str] = None,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None
    ):
        self.trace_id = trace_id
        self.user_id = user_id
        self.request_id = request_id
        self.tokens = {}
    
    def __enter__(self):
        if self.trace_id:
            self.tokens['trace_id'] = trace_id_ctx.set(self.trace_id)
        if self.user_id:
            self.tokens['user_id'] = user_id_ctx.set(self.user_id)
        if self.request_id:
            self.tokens['request_id'] = request_id_ctx.set(self.request_id)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        for key, token in self.tokens.items():
            if key == 'trace_id':
                trace_id_ctx.reset(token)
            elif key == 'user_id':
                user_id_ctx.reset(token)
            elif key == 'request_id':
                request_id_ctx.reset(token)


def get_logger(name: str, level: str = "INFO", output: str = "stdout") -> StructuredLogger:
    """Get or create a structured logger"""
    return StructuredLogger(name, level, output)


# Example usage
if __name__ == "__main__":
    logger = get_logger("test_logger", level="DEBUG")
    
    # Basic logging
    logger.info("Application started", version="1.0.0", environment="production")
    
    # With context
    with LogContext(trace_id="abc123", user_id="user456"):
        logger.info("Processing request")
        
        try:
            raise ValueError("Something went wrong")
        except ValueError:
            logger.exception("Error occurred")
    
    # Security event
    logger.security_event(
        event_type="authentication_failure",
        severity="high",
        message="Failed login attempt",
        username="admin",
        ip_address="192.168.1.1",
        attempts=5
    )
    
    # Audit log
    logger.audit(
        action="delete_user",
        resource="user/123",
        result="success",
        actor="admin_user"
    )
    
    # Performance metric
    logger.performance(
        operation="database_query",
        duration_ms=45.3,
        query_type="SELECT",
        rows_returned=150
    )
