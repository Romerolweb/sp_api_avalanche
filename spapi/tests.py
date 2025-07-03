from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch, MagicMock # For Python 3.3+

class SPAPIViewsTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        # It's good practice to define the URL name from urls.py
        # Ensure 'spapi' is the app_name and 'get_orders' is the name of the URL pattern
        self.orders_url = reverse('spapi:get_orders')

    @patch('spapi.views.SPAPIService') # Path to SPAPIService where it's used in views.py
    def test_get_orders_view_success(self, MockSPAPIService):
        """
        Test the get_orders_view successfully returns data.
        """
        # Configure the mock service instance and its methods
        mock_service_instance = MockSPAPIService.return_value
        mock_service_instance.credentials = { # Simulate valid credentials
            'refresh_token': 'fake_token',
            'lwa_app_id': 'fake_id',
            'lwa_client_secret': 'fake_secret',
            'aws_secret_key': 'fake_aws_secret',
            'aws_access_key': 'fake_aws_access',
            'role_arn': 'fake_arn',
        }
        mock_orders_data = {"Orders": [{"id": "123", "status": "Shipped"}], "NextToken": "sometoken"}
        mock_service_instance.get_orders.return_value = mock_orders_data

        # Make a GET request to the view
        response = self.client.get(self.orders_url, {'created_after': '2023-01-01T00:00:00Z'})

        # Assertions
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), mock_orders_data)
        mock_service_instance.get_orders.assert_called_once_with(created_after='2023-01-01T00:00:00Z', next_token=None)
        MockSPAPIService.assert_called_once() # Ensure service was instantiated

    @patch('spapi.views.SPAPIService')
    def test_get_orders_view_missing_credentials(self, MockSPAPIService):
        """
        Test the get_orders_view returns 503 if credentials are not configured.
        """
        mock_service_instance = MockSPAPIService.return_value
        mock_service_instance.credentials = {'refresh_token': None} # Simulate missing credentials

        response = self.client.get(self.orders_url)

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"error": "Service configuration error. SP-API credentials missing."})
        MockSPAPIService.assert_called_once() # Service is still instantiated

    @patch('spapi.views.SPAPIService')
    def test_get_orders_view_service_failure(self, MockSPAPIService):
        """
        Test the get_orders_view returns 502 if the service layer call fails (returns None).
        """
        mock_service_instance = MockSPAPIService.return_value
        mock_service_instance.credentials = {'refresh_token': 'fake_token'} # Valid credentials
        mock_service_instance.get_orders.return_value = None # Simulate service failure

        response = self.client.get(self.orders_url)

        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.json(), {"error": "Failed to fetch orders from SP-API. The service might be temporarily unavailable or request was throttled."})
        mock_service_instance.get_orders.assert_called_once_with(created_after=None, next_token=None)
        MockSPAPIService.assert_called_once()

    @patch('spapi.views.SPAPIService')
    def test_get_orders_view_unexpected_exception(self, MockSPAPIService):
        """
        Test the get_orders_view returns 500 on an unexpected exception from the service.
        """
        mock_service_instance = MockSPAPIService.return_value
        mock_service_instance.credentials = {'refresh_token': 'fake_token'} # Valid credentials
        mock_service_instance.get_orders.side_effect = Exception("Unexpected boom!") # Simulate unexpected error

        response = self.client.get(self.orders_url)

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {"error": "An unexpected server error occurred."})
        mock_service_instance.get_orders.assert_called_once_with(created_after=None, next_token=None)
        MockSPAPIService.assert_called_once()
