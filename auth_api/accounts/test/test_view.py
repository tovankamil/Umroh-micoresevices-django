from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from unittest.mock import patch
from accounts.models import CustomUser


class UserAuthenticationTests(APITestCase):

    def setUp(self):
        self.user_data = {
            'username': 'testuser',
            'email': 'testuser@example.com',
            'password': 'password123',
            'first_name': 'Test',
            'last_name': 'User',
        }
        self.user = CustomUser.objects.create_user(**self.user_data)
        
        # CORRECTED: Use the exact names from your urls.py
        self.login_url = reverse('login') 
        self.register_url = reverse('register')
        self.logout_url = reverse('logout')
        self.profile_url = reverse('user_profile')

    def test_user_registration_success(self):
        """
        Ensure we can register a new user successfully.
        """
        new_user_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'password456',
            'password_confirmation': 'password456',  # <-- FIXED
            'first_name': 'New',
            'last_name': 'User',
        }
        response = self.client.post(self.register_url, new_user_data, format='json')

        # Use .json() to get the parsed JSON data for inspection and assertions
        response_data = response.json()
               
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('message', response_data)
        self.assertEqual(response_data['message'], 'New User created succesfully')
        self.assertIn('data', response_data)
        self.assertIn('user', response_data['data'])
        self.assertIn('refresh', response_data['data'])
        self.assertIn('access', response_data['data'])
        self.assertEqual(CustomUser.objects.count(), 2)
        self.assertEqual(CustomUser.objects.get(username='newuser').email, 'newuser@example.com')


    def test_user_registration_invalid_data(self):
        """
        Ensure registration fails with invalid data.
        """
        invalid_data = {
            'username': '',
            'email': 'invalid-email',
            'password': 'short',
            'password_confirmation': 'short',
        }
        response = self.client.post(self.register_url, invalid_data, format='json')
        response_data = response.json()
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('message', response_data)
        self.assertEqual(response_data['message'], 'Invalid data')
        self.assertIn('errors', response_data)
        self.assertIn('username', response_data['errors'])
        self.assertIn('email', response_data['errors'])


    # def test_user_login_success(self):
    #     """
    #     Ensure a user can log in with valid credentials.
    #     """
    #     login_data = {
    #         'email': 'testuser@example.com',  # <-- FIXED
    #         'password': 'password123',
    #     }
    #     response = self.client.post(self.login_url, login_data, format='json')
    #     response_data = response.json()

    #     self.assertEqual(response.status_code, status.HTTP_200_OK)
    #     self.assertIn('message', response_data)
    #     self.assertEqual(response_data['message'], 'User logged in successfully')
    #     self.assertIn('data', response_data)
    #     self.assertIn('user', response_data['data'])
    #     self.assertIn('refresh', response_data['data'])
    #     self.assertIn('access', response_data['data'])
    #     self.assertEqual(response_data['data']['user']['username'], 'testuser')


    # def test_user_login_failure_invalid_credentials(self):
    #     """
    #     Ensure login fails with incorrect credentials.
    #     """
    #     invalid_login_data = {
    #         'email': 'testuser@example.com', # <-- FIXED
    #         'password': 'wrong_password',
    #     }
    #     response = self.client.post(self.login_url, invalid_login_data, format='json')
    #     response_data = response.json()
        
    #     self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    #     self.assertIn('message', response_data)
    #     self.assertEqual(response_data['message'], 'Invalid data')
    #     self.assertIn('errors', response_data)
    #     self.assertIn('non_field_errors', response_data['errors'])


    # @patch('rest_framework_simplejwt.tokens.RefreshToken.blacklist')
    # def test_user_logout_success(self, mock_blacklist):
    #     """
    #     Ensure a user can be logged out by blacklisting the refresh token.
    #     """
    #     login_data = {
    #         'email': 'testuser@example.com', # <-- FIXED
    #         'password': 'password123',
    #     }
    #     login_response = self.client.post(self.login_url, login_data, format='json')
    #     response_data = login_response.json()
    #     refresh_token = response_data['data']['refresh']

    #     logout_data = {
    #         'refresh': refresh_token
    #     }
    #     response = self.client.post(self.logout_url, logout_data, format='json')

    #     self.assertEqual(response.status_code, status.HTTP_205_RESET_CONTENT)
    #     self.assertIn('message', response.json())
    #     self.assertEqual(response.json()['message'], 'Successfully logged out.')
    #     mock_blacklist.assert_called_once()

    # def test_user_logout_failure_invalid_token(self):
    #     """
    #     Ensure logout fails with an invalid or missing refresh token.
    #     """
    #     invalid_logout_data = {
    #         'refresh': 'invalid_token'
    #     }
    #     response = self.client.post(self.logout_url, invalid_logout_data, format='json')
    #     response_data = response.json()

    #     self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    #     self.assertIn('message', response_data)
    #     self.assertEqual(response_data['message'], 'Invalid data')


    # def test_user_profile_authenticated(self):
    #     """
    #     Ensure an authenticated user can access their profile.
    #     """
    #     login_data = {
    #         'email': 'testuser@example.com', # <-- FIXED
    #         'password': 'password123',
    #     }
    #     login_response = self.client.post(self.login_url, login_data, format='json')
    #     response_data = login_response.json()
    #     access_token = response_data['data']['access']
    #     self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + access_token)

    #     response = self.client.get(self.profile_url)
    #     response_data = response.json()
        
    #     self.assertEqual(response.status_code, status.HTTP_200_OK)
    #     self.assertEqual(response_data['username'], 'testuser')
    #     self.assertEqual(response_data['email'], 'testuser@example.com')

    # def test_user_profile_unauthenticated(self):
    #     """
    #     Ensure an unauthenticated user cannot access the profile view.
    #     """
    #     response = self.client.get(self.profile_url)
    #     self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    #     self.assertEqual(response.json()['detail'], 'Authentication credentials were not provided.')