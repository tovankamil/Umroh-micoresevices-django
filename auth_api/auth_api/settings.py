import os
import logging
import inspect
from pathlib import Path
import json
from datetime import datetime

# Import untuk JSON formatter dengan error handling
try:
    from pythonjsonlogger import jsonlogger
    JSON_LOGGER_AVAILABLE = True
except ImportError:
    JSON_LOGGER_AVAILABLE = False
    jsonlogger = None
    print("Warning: python-json-logger not installed. Using fallback formatters.")
    
try:
    import logstash
    LOGSTASH_AVAILABLE = True
except ImportError:
    LOGSTASH_AVAILABLE = False
    print("Warning: python-logstash not installed. Using fallback logging.")

BASE_DIR = Path(__file__).resolve().parent.parent

# Quick-start development settings - unsuitable for production
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'django-insecure-change-this-in-production')
DEBUG = True
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'your-production-domain.com']

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'elasticapm.contrib.django',
    
    # Third party apps
    'rest_framework',
   
    # Your apps
    'auth_api',
    'accounts',
]

# Custom User Model Configuration
AUTH_USER_MODEL = 'accounts.CustomUser'

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    
    # Custom middleware untuk logging request_id
    'auth_api.middleware.RequestLoggingMiddleware',
    'elasticapm.contrib.django.middleware.TracingMiddleware'
]

ROOT_URLCONF = 'auth_api.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'auth_api.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 8,
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-id'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# =============================================================================
# LOGGING CONFIGURATION (DISEDERHANAKAN)
# =============================================================================

# Buat directory untuk log files
LOG_DIR = BASE_DIR / 'logs'
LOG_DIR.mkdir(exist_ok=True)
LOGSTASH_HOST = os.getenv('LOGSTASH_HOST', 'localhost')
LOGSTASH_PORT = int(os.getenv('LOGSTASH_PORT', 5000))

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'format': '''
                %(asctime)s %(levelname)s %(name)s %(message)s
                %(pathname)s %(funcName)s %(lineno)d %(request_id)s
            ''',
            'datefmt': '%Y-%m-%dT%H:%M:%SZ',
        },
    },
    'handlers': {
        'logstash': {
            'level': 'INFO',
            'class': 'logstash.TCPLogstashHandler',
            'host': LOGSTASH_HOST,
            'port': LOGSTASH_PORT,
            'version': 1,
            'message_type': ['django', 'auth-api', 'accounts', 'authentication'],
            'fqdn': False,
            'tags': ['django', 'auth-api', 'accounts', 'authentication'],
        },
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'json',
        },
         'elasticapm': {
            'level': 'INFO',
            'class': 'elasticapm.contrib.django.handlers.LoggingHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['logstash', 'console','elasticapm'],
            'level': 'INFO',
            'propagate': True,
        },
        'auth_api': {
            'handlers': ['logstash', 'console'],
            'level': 'DEBUG',
            'propagate': True,
        },
         'accounts': {
            'handlers': ['logstash', 'console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
ELASTIC_APM = {
    'SERVICE_NAME': 'django-app',  # Nama aplikasi Anda
    'SECRET_TOKEN': 'apmsecret123',  # Sama dengan di docker-compose
    'SERVER_URL': 'http://localhost:8200',  # Gunakan nama service Docker
    'ENVIRONMENT': 'development',
    'DEBUG': True,
    'DISABLE_SEND': False,
}
ELASTICSEARCH_AUTH = ('elastic', 'changeme')
# =============================================================================
# DJANGO REST FRAMEWORK CONFIG
# =============================================================================

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.BasicAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}

# =============================================================================
# CUSTOM SETTINGS
# =============================================================================

# Custom user model
AUTH_USER_MODEL = 'accounts.CustomUser'

# Login/Logout URLs
LOGIN_URL = '/admin/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'

# Test logging configuration
try:
    logger = logging.getLogger(__name__)
    logger.info("Django settings loaded successfully")
except Exception as e:
    print(f"Error testing logging configuration: {e}")

# Pastikan semua directory yang diperlukan ada
for directory in [LOG_DIR, STATIC_ROOT, MEDIA_ROOT]:
    directory.mkdir(exist_ok=True)

print(f"Application started with DEBUG={DEBUG}")