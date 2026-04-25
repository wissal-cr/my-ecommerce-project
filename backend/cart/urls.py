from django.urls import path
from .views import AddToCartView, CartDetailsView, CartItemDeleteView, CartItemUpdateView

urlpatterns = [
    path('add/<int:pk>/', AddToCartView, name='add_to_cart'),
    path('', CartDetailsView.as_view(), name='cart_detail'),
    path('delete/<int:pk>/', CartItemDeleteView.as_view(), name='delete_item'),
    path('update/<int:pk>/', CartItemUpdateView.as_view(), name='update_item'),
]