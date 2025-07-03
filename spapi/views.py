from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .services import SPAPIService
from .serializers import OrdersRequestSerializer # Import the serializer
import logging

logger = logging.getLogger(__name__)

class OrdersListView(APIView):
    """
    API view to fetch orders from the Selling Partner API.
    Accepts 'created_after' (ISO 8601 datetime) and 'next_token' (string) as query parameters.
    """

    def get(self, request, *args, **kwargs):
        # Validate query parameters
        serializer = OrdersRequestSerializer(data=request.query_params)
        if not serializer.is_valid():
            logger.error(f"Invalid query parameters for OrdersListView: {serializer.errors}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        validated_data = serializer.validated_data
        created_after_dt = validated_data.get('created_after')
        next_token = validated_data.get('next_token') # This is already a string

        created_after_str = None
        if created_after_dt:
            # Ensure it's timezone-aware (DateTimeField should handle this if default timezone is set)
            # Convert to UTC and format as ISO 8601 string ending with 'Z'
            if created_after_dt.tzinfo is None or created_after_dt.tzinfo.utcoffset(created_after_dt) is None:
                # If naive, assume UTC, though DRF's DateTimeField usually makes it aware
                # This case might need more robust handling depending on TIME_ZONE setting in Django
                logger.warning(f"created_after datetime object '{created_after_dt}' is naive. Assuming UTC.")
                # from django.utils import timezone
                # created_after_dt = timezone.make_aware(created_after_dt, timezone.utc)

            created_after_str = created_after_dt.strftime('%Y-%m-%dT%H:%M:%SZ')

        service = SPAPIService()

        if not all(service.credentials.values()):
            logger.error("SP-API service not available due to missing credentials.")
            return Response({"error": "Service configuration error. SP-API credentials missing."},
                            status=status.HTTP_503_SERVICE_UNAVAILABLE)

        logger.info(f"Attempting to fetch orders. CreatedAfter: {created_after_str}, NextToken: {next_token}")

        try:
            orders_data = service.get_orders(created_after=created_after_str, next_token=next_token)

            if orders_data is not None:
                return Response(orders_data)
            else:
                logger.warning("get_orders service call returned None.")
                return Response({"error": "Failed to fetch orders from SP-API. The service might be temporarily unavailable or request was throttled."},
                                status=status.HTTP_502_BAD_GATEWAY)

        except Exception as e:
            logger.error(f"Unexpected error in OrdersListView: {e}", exc_info=True)
            return Response({"error": "An unexpected server error occurred."},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# The old get_orders_view function is now replaced by OrdersListView.
# The spApiShowToken function was already commented out.