import json
from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import login

from authentication.serializers import UserRegistrationSerializer, UserLoginSerializer, UserSerializer
from accounts.models import CustomUser
from utils.response import customReponse
from utils.logger import get_logger
from elasticapm import capture_span

logger = get_logger(__name__)

class UserRegistrationView(APIView):
    permission_classes = (permissions.AllowAny,)
    @capture_span(span_type='custom', span_subtype='user_registration')
    def post(self, request):
        logger.info('Registration attempt', extra={
            'action': 'registration',
            'username': request.data.get('username', 'unknown')
        })
        
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Generate tokens
            refresh = RefreshToken.for_user(user)
            data ={
                'user': UserSerializer(user).data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
            
            logger.info('User registration successful', extra={
                'action': 'registration',
                'user_id': user.id,
                'username': user.username
            })
            
            return customReponse.success(
                message="New User created successfully",
                data=data
            )

        logger.warning('User registration failed: Invalid data', extra={
            'action': 'registration',
            'errors': serializer.errors
        })
        
        return customReponse.not_found(
            message="Invalid data",
            errors=serializer.errors
        )


class UserLoginView(APIView):
    permission_classes = (permissions.AllowAny,)
    
    def post(self, request):
        logger.info(json.dumps({
     'message': 'Registration attempt',
     'action': 'registration',
     'username': request.data.get('username', 'unknown')
     }))
        
        serializer = UserLoginSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            
            # Optional: If you want to use session-based auth alongside JWT
            login(request, user)
            
            data ={
                'user': UserSerializer(user).data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
            
            logger.info('User login successful', extra={
                'action': 'login',
                'user_id': user.id,
                'username': user.username
            })
            
            return customReponse.success(
                message="User logged in successfully",
                data=data
            )
         
        logger.warning('User login failed: Invalid credentials', extra={
            'action': 'login',
            'errors': serializer.errors
        })
        
        return customReponse.not_found(
            message="Invalid data",
            errors=serializer.errors
        )


class UserLogoutView(APIView):
    def post(self, request):
        logger.info('Logout attempt', extra={
            'action': 'logout',
            'user_id': request.user.id,
            'username': request.user.username
        })
        
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            
            logger.info('User logout successful', extra={
                'action': 'logout',
                'user_id': request.user.id,
                'username': request.user.username
            })
            
            return Response({"message": "Successfully logged out."}, status=status.HTTP_205_RESET_CONTENT)
            
        except Exception as e:
            logger.error('Logout failed', extra={
                'action': 'logout',
                'error': str(e),
                'user_id': request.user.id
            })
            
            return customReponse.not_found(
                message="Invalid data",
                errors=str(e)
            )


class UserProfileView(APIView):
    def get(self, request):
        logger.debug('Profile access', extra={
            'action': 'profile_view',
            'user_id': request.user.id
        })
        
        serializer = UserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)