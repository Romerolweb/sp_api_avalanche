from sp_api.api import Orders
from sp_api.base import Marketplaces, SellingApiRequestThrottledException, SellingApiServerException
from django.conf import settings
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class SPAPIService:
    """
    A service layer to interact with the Amazon Selling Partner API.
    It uses the python-amazon-sp-api library.
    """

    def __init__(self):
        self.credentials = {
            'refresh_token': settings.SPAPI_REFRESH_TOKEN,
            'lwa_app_id': settings.SPAPI_LWA_APP_ID,
            'lwa_client_secret': settings.SPAPI_LWA_CLIENT_SECRET,
            'aws_secret_key': settings.SPAPI_AWS_SECRET_KEY,
            'aws_access_key': settings.SPAPI_AWS_ACCESS_KEY,
            'role_arn': settings.SPAPI_ROLE_ARN,
        }
        # Ensure all necessary credentials are provided
        for key, value in self.credentials.items():
            if value is None:
                logger.error(f"SP-API credential {key} is not set in Django settings.")
                # In a real application, you might raise an exception here
                # or handle it in a way that prevents the app from starting
                # if credentials are vital.

        self.marketplace_id = settings.SPAPI_MARKETPLACE_ID
        try:
            self.marketplace = Marketplaces[settings.SPAPI_ENDPOINT_REGION]
        except KeyError:
            logger.error(f"Invalid SPAPI_ENDPOINT_REGION: {settings.SPAPI_ENDPOINT_REGION}. Using North America (NA) as default.")
            self.marketplace = Marketplaces.NA # Default to North America if region is invalid


    def get_orders(self, created_after: Optional[str] = None, next_token: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Fetches orders from the SP-API.

        Args:
            created_after: An ISO 8601 date string. Orders created after this date will be returned.
            next_token: A token to fetch the next page of results.

        Returns:
            A dictionary containing the API response or None if an error occurs.
        """
        if not all(self.credentials.values()):
            logger.error("SP-API service cannot operate due to missing credentials.")
            return None

        try:
            orders_api = Orders(credentials=self.credentials, marketplace=self.marketplace)

            params = {
                'MarketplaceIds': [self.marketplace_id]
            }
            if created_after:
                params['CreatedAfter'] = created_after
            if next_token:
                params['NextToken'] = next_token

            response = orders_api.get_orders(**params)
            # The response object from python-amazon-sp-api is a AttrDict,
            # which behaves like a dictionary.
            return response.payload
        except SellingApiRequestThrottledException:
            logger.error("SP-API request was throttled. Please try again later.")
            # Potentially implement retry logic here with backoff
            return None
        except SellingApiServerException as e:
            logger.error(f"SP-API server error: {e}")
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred while fetching orders: {e}")
            return None

    # Example of another method (can be expanded later)
    # def get_product_listings(self, sku: str) -> Optional[Dict[str, Any]]:
    #     """
    #     Fetches product listing details for a given SKU.
    #     """
    #     if not all(self.credentials.values()):
    #         logger.error("SP-API service cannot operate due to missing credentials.")
    #         return None
    #     try:
    #         # Assuming there's a CatalogItems API client in python-amazon-sp-api
    #         # from sp_api.api import CatalogItems
    #         # catalog_api = CatalogItems(credentials=self.credentials, marketplace=self.marketplace)
    #         # response = catalog_api.get_catalog_item(seller_sku=sku, marketplace_id=self.marketplace_id)
    #         # return response.payload
    #         logger.info("get_product_listings method is a placeholder and not fully implemented.")
    #         return {"message": "Placeholder for product listings"}
    #     except Exception as e:
    #         logger.error(f"An unexpected error occurred while fetching product listings: {e}")
    #         return None

# Example usage (for testing purposes, not for production views directly):
# if __name__ == '__main__':
#     # This block would require Django settings to be configured to run.
#     # You'd typically test this through Django's shell or management commands.
#     print("Attempting to initialize SPAPIService (requires Django settings)")
#     # service = SPAPIService()
#     # if all(service.credentials.values()):
#     #     print("Service initialized. Attempting to fetch orders (requires valid credentials).")
#     #     # Provide a recent date for 'CreatedAfter' in ISO 8601 format, e.g., '2023-01-01T00:00:00Z'
#     #     orders_data = service.get_orders(created_after='YYYY-MM-DDTHH:MM:SSZ')
#     #     if orders_data:
#     #         print("Orders fetched successfully:")
#     #         print(orders_data)
#     #     else:
#     #         print("Failed to fetch orders.")
#     # else:
#     #     print("SPAPIService could not be initialized due to missing credentials.")
