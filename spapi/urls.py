from django.urls import path
from .views import OrdersListView # Updated import

app_name = 'spapi' # Good practice to namespace app URLs

urlpatterns = [
    # Use .as_view() for class-based views
    path('orders/', OrdersListView.as_view(), name='get_orders'),
	# Example for a future product listings endpoint
    # path('products/', views.get_product_listings_view, name='get_product_listings'),
]


