from rest_framework import serializers

class OrdersRequestSerializer(serializers.Serializer):
    """
    Serializer for validating query parameters for the Orders List API.
    """
    created_after = serializers.DateTimeField(
        required=False,
        help_text="ISO 8601 date-time string (e.g., 2023-01-01T00:00:00Z). Filters orders created after this timestamp."
    )
    next_token = serializers.CharField(
        required=False,
        help_text="A token provided by a previous get_orders response to fetch the next page of results."
    )

    # We don't need create() or update() methods as this serializer is only for validation.
    # If we were using it for model instance creation/updating, those would be necessary.
