# test_logging.py
import os
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auth_api.settings')
django.setup()

import logging
logger = logging.getLogger('auth_api')

# Generate test logs
logger.info("Test info message from Django")
logger.error("Test error message from Django", extra={
    'user_id': 123,
    'action': 'test_action'
})

print("Test logs generated")