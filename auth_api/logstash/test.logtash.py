# test_logstash.py
import logging
import json
import socket
import time

def test_logstash_connection():
    """Test koneksi langsung ke Logstash"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 5000))
        
        test_data = {
            "message": "Test message from direct socket",
            "level": "INFO",
            "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ'),
            "service": "django-auth-api"
        }
        
        sock.sendall(json.dumps(test_data).encode() + b'\n')
        sock.close()
        print("✓ Test data sent successfully to Logstash")
        return True
    except Exception as e:
        print(f"✗ Failed to send data to Logstash: {e}")
        return False

def test_django_logging():
    """Test logging melalui Django"""
    try:
        import os
        import django
        from django.conf import settings
        
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'auth_api.settings')
        django.setup()
        
        logger = logging.getLogger('django')
        logger.info("Test log message from Django", extra={
            'request_id': 'test-123',
            'user_id': 1
        })
        print("✓ Test log sent through Django")
        return True
    except Exception as e:
        print(f"✗ Failed to send log through Django: {e}")
        return False

if __name__ == "__main__":
    print("Testing Logstash connection...")
    test_logstash_connection()
    
    print("\nTesting Django logging...")
    test_django_logging()