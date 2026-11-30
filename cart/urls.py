# cart/urls.py
from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.cart_detail_view, name='detail'),
    path('add/', views.add_to_cart_view, name='add'),
    path('remove/<int:item_id>/', views.remove_from_cart_view, name='remove'),
    path('checkout/', views.checkout_view, name='checkout'),
]