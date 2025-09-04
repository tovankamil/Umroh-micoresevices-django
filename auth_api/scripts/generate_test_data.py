# test_logger_simple.py
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auth_api.settings')
django.setup()

from logs.logger import get_logger

def test_simple_logging():
    print("Testing simple JSON logging...")
    
    # Get logger
    logger = get_logger('test')
    
    # Test basic logging
    logger.debug('Debug message test')
    logger.info('Info message test', extra={'user': 'testuser', 'action': 'test'})
    logger.warning('Warning message test')
    logger.error('Error message test', extra={'error_code': 500, 'module': 'test'})
    
    print("Check console output and logs/application.log file")

if __name__ == "__main__":
    test_simple_logging()