# tests.py
from django.test import TestCase
from django.db import IntegrityError
from django.contrib.auth import get_user_model
from django.db import transaction
from ..models import UserProfile  # Import UserProfile model

CustomUser = get_user_model()


class CustomUserModelTest(TestCase):
    def setUp(self):
        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpassword123',
            'first_name': 'Test',
            'last_name': 'User'
        }

    def test_create_user(self):
        """Test create new user with valid data"""
        user = CustomUser.objects.create_user(**self.user_data)
        self.assertEqual(user.email, 'test@example.com')
        self.assertEqual(user.username, 'testuser')
        self.assertFalse(user.is_verified)
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertIsNotNone(user.created_at)
        self.assertIsNotNone(user.updated_at)
    
    def test_create_superuser(self):
        """Test create super user"""
        superuser = CustomUser.objects.create_superuser(
            email="admin@example.com",
            username="admin",
            password="adminpassword123"
        )
        self.assertEqual(superuser.email, 'admin@example.com')
        self.assertEqual(superuser.username, 'admin')
        self.assertTrue(superuser.is_staff)
        self.assertTrue(superuser.is_superuser)
        self.assertTrue(superuser.is_active)
        self.assertIsNotNone(superuser.created_at)
        self.assertIsNotNone(superuser.updated_at)
    
    def test_email_unique_constraint(self):
        """Test email must be unique"""
        # Create first user
        CustomUser.objects.create_user(**self.user_data)
        
        # Try to create second user with same email
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                CustomUser.objects.create_user(
                    email='test@example.com',  # Same email
                    username='differentuser',
                    password='differentpassword123'
                )
    
    def test_string_representation(self):
        """Test string representation returns email"""
        user = CustomUser.objects.create_user(**self.user_data)
        self.assertEqual(str(user), 'test@example.com')

    def test_email_required(self):
        """Test email is required"""
        # Test empty email
        with self.assertRaises(ValueError) as context:
            CustomUser.objects.create_user(
                email='',
                username='testuser',
                password='validpassword123'
            )
        self.assertIn("Email field must be set", str(context.exception))
        
        # Test None email
        with self.assertRaises(ValueError) as context:
            CustomUser.objects.create_user(
                email=None,
                username='testuser',
                password='validpassword123'
            )
        self.assertIn("Email field must be set", str(context.exception))
    
    def test_username_required(self):
        """Test username is required"""
        with self.assertRaises(ValueError) as context:
            CustomUser.objects.create_user(
                email='test@example.com',
                username='',  # Empty username
                password='validpassword123'
            )
        self.assertIn("Username field must be set", str(context.exception))
        
    def test_username_required_with_none(self):
        """Test username cannot be None"""
        with self.assertRaises(ValueError) as context:
            CustomUser.objects.create_user(
                email='test@example.com',
                username=None,  # None username
                password='validpassword123'
            )
        self.assertIn("Username field must be set", str(context.exception))

    def test_password_required(self):
        """Test that password is required"""
        # Test None password
        with self.assertRaises(ValueError) as context:
            CustomUser.objects.create_user(
                email="test1@example.com",
                username="testuser1",
                password=None  # None password
            )
        self.assertIn("Password field must be set", str(context.exception))
        
        # Test empty password string
        with self.assertRaises(ValueError) as context:
            CustomUser.objects.create_user(
                email="test2@example.com",
                username="testuser2",
                password=""  # Empty password
            )
        self.assertIn("Password field must be set", str(context.exception))
    
    def test_user_verification(self):
        """Test user verification status"""
        user = CustomUser.objects.create_user(**self.user_data)
        self.assertFalse(user.is_verified)  # Should be False by default
        
        # Verify the user
        user.is_verified = True
        user.save()
        user.refresh_from_db()  # Reload from database
        self.assertTrue(user.is_verified)

    def test_phone_number_optional(self):
        """Test phone number is optional"""
        user = CustomUser.objects.create_user(**self.user_data)
        self.assertIsNone(user.phone_number)  # Should be None by default
        
        # Set phone number
        user.phone_number = '+628123456789'
        user.save()
        user.refresh_from_db()  # Reload from database
        self.assertEqual(user.phone_number, '+628123456789')
    
    def test_username_unique_constraint(self):
        """Test username must be unique"""
        # Create first user
        CustomUser.objects.create_user(**self.user_data)
        
        # Try to create second user with same username
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                CustomUser.objects.create_user(
                    email='different@example.com',
                    username='testuser',  # Same username
                    password='differentpassword123'
                )

    def test_user_profile_creation(self):
        """Test that user profile can be created"""
        user = CustomUser.objects.create_user(**self.user_data)
        
        # Create user profile using UserProfile.objects (not user.objects)
        profile = UserProfile.objects.create(
            user=user,
            bio='Test bio',
            location='Test Location',
            website='https://example.com'
        )
        
        self.assertEqual(profile.user, user)
        self.assertEqual(profile.bio, 'Test bio')
        self.assertEqual(str(profile), f"{user.email}'s Profile")
        
        # Test accessing profile through reverse relation
        self.assertEqual(user.profile, profile)

    def test_user_profile_optional_fields(self):
        """Test that user profile optional fields work correctly"""
        user = CustomUser.objects.create_user(**self.user_data)
        
        # Create profile with only required field (user)
        profile = UserProfile.objects.create(user=user)
        
        self.assertIsNotNone(profile)
        self.assertEqual(profile.user, user)
        self.assertEqual(profile.bio, '')  # Should be empty by default
        self.assertEqual(profile.location, '')  # Should be empty by default
        self.assertIsNone(profile.birth_date)  # Should be None by default
        self.assertEqual(profile.website, '')  # Should be empty by default