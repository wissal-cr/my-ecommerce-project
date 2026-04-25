from django.urls import path

from .views import CreateOrderView, OrderConfirmationView, OrderListView

urlpatterns = [
    path("checkout/", CreateOrderView.as_view(), name="checkout"),
    path("mes-commandes/", OrderListView.as_view(), name="order_list"),
    path(
        "confirmation/<int:pk>/",
        OrderConfirmationView.as_view(),
        name="order_confirmation",
    ),
]
