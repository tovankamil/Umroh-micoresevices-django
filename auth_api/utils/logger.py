# utils/logger.py
import logging
import json
from pythonjsonlogger import jsonlogger
from django.conf import settings

class CustomJsonFormatter(jsonlogger.JsonFormatter):
    def __init__(self, *args, **kwargs):
        # Get environment from settings with fallback
        self.environment = getattr(settings, 'ENVIRONMENT', 'development')
        super().__init__(*args, **kwargs)
    
    def add_fields(self, log_record, record, message_dict):
        super().add_fields(log_record, record, message_dict)
        
        # Add environment to every record
        log_record['environment'] = self.environment
        
        # Add all extra fields to the log record
        if hasattr(record, 'extra') and isinstance(record.extra, dict):
            for key, value in record.extra.items():
                # Ensure the value is JSON serializable
                try:
                    json.dumps(value)
                    log_record[key] = value
                except (TypeError, ValueError):
                    log_record[key] = str(value)
        
        # Also handle direct extra attributes
        for attr_name in dir(record):
            if attr_name.startswith('_') or attr_name in ['extra', 'getMessage', 'name', 'msg', 'args', 'levelname', 'levelno', 'pathname', 'filename', 'module', 'exc_info', 'exc_text', 'stack_info', 'created', 'msecs', 'relativeCreated', 'thread', 'threadName', 'processName', 'process']:
                continue
                
            attr_value = getattr(record, attr_name)
            if attr_value and not callable(attr_value) and attr_name not in log_record:
                try:
                    json.dumps(attr_value)
                    log_record[attr_name] = attr_value
                except (TypeError, ValueError):
                    log_record[attr_name] = str(attr_value)

def get_logger(name):
    """
    Helper function untuk mendapatkan logger dengan konfigurasi JSON
    """
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        # Create handler
        handler = logging.StreamHandler()
        
        # Create JSON formatter
        formatter = CustomJsonFormatter(
            '%(asctime)s %(levelname)s %(name)s %(message)s',
            rename_fields={
                'asctime': 'timestamp',
                'levelname': 'level',
                'name': 'logger_name'
            },
            static_fields={
                'service': 'auth-api',
                'environment': getattr(settings, 'ENVIRONMENT', 'development'),
            }
        )
        
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = False
    
    return logger

# Custom logger class dengan method yang lebih baik
class CustomLogger:
    def __init__(self, name):
        self.logger = get_logger(name)
    
    def info(self, message, extra=None):
        if extra and isinstance(extra, dict):
            # Ensure all values are JSON serializable
            safe_extra = {}
            for k, v in extra.items():
                try:
                    json.dumps(v)
                    safe_extra[k] = v
                except (TypeError, ValueError):
                    safe_extra[k] = str(v)
            
            # Create a log record with extra data
            self.logger.info(message, extra=safe_extra)
        else:
            self.logger.info(message)
    
    def error(self, message, extra=None):
        if extra and isinstance(extra, dict):
            safe_extra = {}
            for k, v in extra.items():
                try:
                    json.dumps(v)
                    safe_extra[k] = v
                except (TypeError, ValueError):
                    safe_extra[k] = str(v)
            self.logger.error(message, extra=safe_extra)
        else:
            self.logger.error(message)
    
    def warning(self, message, extra=None):
        if extra and isinstance(extra, dict):
            safe_extra = {}
            for k, v in extra.items():
                try:
                    json.dumps(v)
                    safe_extra[k] = v
                except (TypeError, ValueError):
                    safe_extra[k] = str(v)
            self.logger.warning(message, extra=safe_extra)
        else:
            self.logger.warning(message)