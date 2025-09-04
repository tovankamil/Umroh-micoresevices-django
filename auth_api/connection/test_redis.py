# yourapp/management/commands/test_redis.py
from django.core.management.base import BaseCommand
from django.core.cache import cache
from django.conf import settings
import time

class Command(BaseCommand):
    help = 'Tests the connection to Redis cache'

    def handle(self, *args, **options):
        self.stdout.write("Testing Redis connection...")
        
        # Test 1: Basic set and get
        test_key = 'redis_test_key'
        test_value = 'Hello, Redis! @ ' + str(time.time())
        
        try:
            # Write to cache
            cache.set(test_key, test_value, timeout=10)
            self.stdout.write(
                self.style.SUCCESS(f'✓ Successfully set key: "{test_key}"')
            )
            
            # Read from cache
            retrieved_value = cache.get(test_key)
            
            if retrieved_value == test_value:
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Successfully retrieved key. Value: "{retrieved_value}"')
                )
                self.stdout.write(
                    self.style.SUCCESS('✅ Redis connection is working perfectly!')
                )
            else:
                self.stdout.write(
                    self.style.WARNING('⚠️  Retrieved value does not match written value.')
                )
                self.stdout.write(f'Set: "{test_value}"')
                self.stdout.write(f'Got: "{retrieved_value}"')
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Failed to connect to Redis: {e}')
            )
            # Optional: Print more details about the configuration
            self.stdout.write(f'Redis settings: {settings.CACHES["default"]["LOCATION"]}')