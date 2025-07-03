from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .services import SPAPIService
import logging

logger = logging.getLogger(__name__)

@require_http_methods(["GET"])
def get_orders_view(request):
    """
    API view to fetch orders from the Selling Partner API.
    Accepts 'created_after' and 'next_token' as query parameters.
    """
    # Ensure SPAPIService is initialized correctly (it logs errors if not)
    # In a more robust application, you might want to handle service initialization failure
    # more explicitly here, perhaps returning a 503 Service Unavailable.
    service = SPAPIService()

    if not all(service.credentials.values()):
        logger.error("SP-API service not available due to missing credentials.")
        return JsonResponse({"error": "Service configuration error. SP-API credentials missing."}, status=503) # Service Unavailable

    created_after = request.GET.get('created_after')
    next_token = request.GET.get('next_token')

    logger.info(f"Attempting to fetch orders. CreatedAfter: {created_after}, NextToken: {next_token}")

    try:
        orders_data = service.get_orders(created_after=created_after, next_token=next_token)

        if orders_data is not None:
            # The actual structure of orders_data depends on the SP-API response.
            # It might be {'Orders': [...], 'NextToken': '...'} or similar.
            return JsonResponse(orders_data, safe=False) # safe=False if orders_data is a list
        else:
            # This case might occur if the service.get_orders itself returned None
            # due to an internal error it handled (like throttling or server error).
            logger.warning("get_orders service call returned None.")
            # Consider what status code is most appropriate.
            # If it's due to throttling, 429 Too Many Requests might be better,
            # but the service layer currently doesn't propagate that specific detail.
            return JsonResponse({"error": "Failed to fetch orders from SP-API. The service might be temporarily unavailable or request was throttled."}, status=502) # Bad Gateway or 503

    except Exception as e:
        # This catches unexpected errors in the view itself or from unhandled exceptions in the service.
        logger.error(f"Unexpected error in get_orders_view: {e}", exc_info=True)
        return JsonResponse({"error": "An unexpected server error occurred."}, status=500)

# Remove or comment out the old placeholder function
# def spApiShowToken():
#     print("hello")