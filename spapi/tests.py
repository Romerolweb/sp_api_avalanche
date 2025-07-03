from django.urls import reverse
from rest_framework.test import APIClient # Use DRF's APIClient
from rest_framework import status
from unittest.mock import patch # MagicMock is usually not needed for simple cases
# from django.utils import timezone # For creating datetime objects if needed

class SPAPIViewsTestCase(TestCase): # Django's TestCase is fine
    def setUp(self):
        self.client = APIClient() # Use APIClient
        self.orders_url = reverse('spapi:get_orders')

    @patch('spapi.views.SPAPIService')
    def test_get_orders_view_success(self, MockSPAPIService):
        mock_service_instance = MockSPAPIService.return_value
        mock_service_instance.credentials = { # Simulate valid credentials
            'refresh_token': 'fake_token', 'lwa_app_id': 'fake_id',
            'lwa_client_secret': 'fake_secret', 'aws_secret_key': 'fake_aws',
            'aws_access_key': 'fake_aws_key', 'role_arn': 'fake_arn'
        }
        mock_orders_data = {"Orders": [{"id": "123", "status": "Shipped"}], "NextToken": "sometoken"}
        mock_service_instance.get_orders.return_value = mock_orders_data

        # Valid ISO 8601 format for 'created_after'
        valid_created_after = '2023-01-01T00:00:00Z'
        response = self.client.get(self.orders_url, {'created_after': valid_created_after, 'next_token': 'testtoken'})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # response.data is DRF's equivalent of response.json()
        self.assertEqual(response.data, mock_orders_data)
        mock_service_instance.get_orders.assert_called_once_with(created_after=valid_created_after, next_token='testtoken')
        MockSPAPIService.assert_called_once()

    @patch('spapi.views.SPAPIService')
    def test_get_orders_view_invalid_created_after(self, MockSPAPIService):
        """ Test with an invalid 'created_after' date format. """
        # MockSPAPIService is patched but not directly used here as validation should fail first
        response = self.client.get(self.orders_url, {'created_after': 'not-a-date'})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('created_after', response.data) # Check that the error is related to 'created_after'
        # Ensure the service method was not called due to validation failure
        MockSPAPIService.return_value.get_orders.assert_not_called()


    @patch('spapi.views.SPAPIService')
    def test_get_orders_view_missing_credentials(self, MockSPAPIService):
        mock_service_instance = MockSPAPIService.return_value
        # Simulate only one missing credential for brevity
        mock_service_instance.credentials = {'refresh_token': None}

        response = self.client.get(self.orders_url)

        self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
        self.assertEqual(response.data, {"error": "Service configuration error. SP-API credentials missing."})
        MockSPAPIService.assert_called_once()

    @patch('spapi.views.SPAPIService')
    def test_get_orders_view_service_failure(self, MockSPAPIService):
        mock_service_instance = MockSPAPIService.return_value
        mock_service_instance.credentials = {'refresh_token': 'fake_token'} # Valid credentials
        mock_service_instance.get_orders.return_value = None # Simulate service failure

        response = self.client.get(self.orders_url)

        self.assertEqual(response.status_code, status.HTTP_502_BAD_GATEWAY)
        self.assertEqual(response.data, {"error": "Failed to fetch orders from SP-API. The service might be temporarily unavailable or request was throttled."})
        mock_service_instance.get_orders.assert_called_once_with(created_after=None, next_token=None)
        MockSPAPIService.assert_called_once()

    @patch('spapi.views.SPAPIService')
    def test_get_orders_view_unexpected_exception_in_service(self, MockSPAPIService):
        mock_service_instance = MockSPAPIService.return_value
        mock_service_instance.credentials = {'refresh_token': 'fake_token'}
        mock_service_instance.get_orders.side_effect = Exception("Unexpected boom!")

        response = self.client.get(self.orders_url)

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(response.data, {"error": "An unexpected server error occurred."})
        mock_service_instance.get_orders.assert_called_once_with(created_after=None, next_token=None)
        MockSPAPIService.assert_called_once()

    # Rate limiting tests are harder to do in isolation without specific setup
    # or by overriding settings. For now, we'll assume DRF's rate limiting works as configured.
    # A simple check could be to make many requests and see if a 429 is eventually returned,
    # but that's more of an integration/load test.
    # from django.test import override_settings
    # @override_settings(REST_FRAMEWORK={'DEFAULT_THROTTLE_RATES': {'anon': '1/day'}})
    # @patch('spapi.views.SPAPIService')
    # def test_get_orders_view_rate_limit(self, MockSPAPIService):
    #     # ... setup mock ...
    #     # response1 = self.client.get(self.orders_url)
    #     # self.assertEqual(response1.status_code, status.HTTP_200_OK)
    #     # response2 = self.client.get(self.orders_url) # Second request
    #     # self.assertEqual(response2.status_code, status.HTTP_429_TOO_MANY_REQUESTS)
    #     pass # Placeholder for now
