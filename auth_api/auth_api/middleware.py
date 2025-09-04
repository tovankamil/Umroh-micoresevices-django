# auth_api/middleware.py
import uuid
import logging
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)

class RequestLoggingMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Generate unique request ID
        request.request_id = str(uuid.uuid4())
        logger.info(
            f"Request started: {request.method} {request.path}",
            extra={
                'request_id': request.request_id,
                'method': request.method,
                'path': request.path,
                'user_agent': request.META.get('HTTP_USER_AGENT', '')
            }
        )
        return None
        
    def process_response(self, request, response):
        # Tambahkan request_id ke header response
        if hasattr(request, 'request_id'):
            response['X-Request-ID'] = request.request_id
            logger.info(
                f"Request completed: {response.status_code}",
                extra={
                    'request_id': request.request_id,
                    'status_code': response.status_code,
                    'method': request.method,
                    'path': request.path
                }
            )
        return response
    
    def process_exception(self, request, exception):
        if hasattr(request, 'request_id'):
            logger.error(
                f"Request error: {exception}",
                exc_info=True,
                extra={
                    'request_id': request.request_id,
                    'method': request.method,
                    'path': request.path
                }
            )