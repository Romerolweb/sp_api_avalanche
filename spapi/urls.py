from django.urls import path
from . import views

app_name = 'spapi' # Good practice to namespace app URLs

urlpatterns = [
    path('orders/', views.get_orders_view, name='get_orders'),
	# Example for a future product listings endpoint
    # path('products/', views.get_product_listings_view, name='get_product_listings'),
]


