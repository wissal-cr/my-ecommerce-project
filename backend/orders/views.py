from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import redirect, render
from django.views import View
from django.views.generic import DetailView, ListView

from cart.utils import clear_cart, get_cart, merge_guest_cart_if_any

from .forms import OrderForm
from .models import Order, OrderItem


class CreateOrderView(LoginRequiredMixin, View):
    """Affiche le formulaire de commande (GET) et enregistre la commande (POST)."""

    template_name = "orders/shipping.html"

    def get(self, request):
        merge_guest_cart_if_any(request)
        data = get_cart(request)
        if not data["items"]:
            messages.warning(request, "Votre panier est vide.")
            return redirect("cart_detail")
        form = OrderForm()
        return render(
            request,
            self.template_name,
            {
                "form": form,
                "subtotal": data["subtotal"],
                "shipping_fee": data["shipping_fee"],
                "grand_total": data["grand_total"],
                "items": data["items"],
            },
        )

    def post(self, request):
        merge_guest_cart_if_any(request)
        data = get_cart(request)
        if not data["items"]:
            messages.error(request, "Votre panier est vide.")
            return redirect("cart_detail")

        form = OrderForm(request.POST)
        if not form.is_valid():
            messages.error(request, "Veuillez corriger le formulaire.")
            return render(
                request,
                self.template_name,
                {
                    "form": form,
                    "subtotal": data["subtotal"],
                    "shipping_fee": data["shipping_fee"],
                    "grand_total": data["grand_total"],
                    "items": data["items"],
                },
            )

        order = form.save(commit=False)
        order.user = request.user
        order.shipping_fee = data["shipping_fee"]
        order.total = data["grand_total"]
        order.status = "En attente"

        with transaction.atomic():
            order.save()
            for line in data["items"]:
                OrderItem.objects.create(
                    order=order,
                    product=line.product,
                    quantity=line.quantity,
                    price=line.product.price,
                )
            clear_cart(request)

        messages.success(request, "Commande enregistrée. Merci !")
        return redirect("order_confirmation", pk=order.pk)


class OrderConfirmationView(LoginRequiredMixin, DetailView):
    """Détails de la commande après validation."""

    model = Order
    template_name = "orders/confirmation.html"
    context_object_name = "order"

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related(
            "items__product"
        )


class OrderListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = "orders/order_list.html"
    context_object_name = "orders"
    ordering = ["-created_at"]

    def get_queryset(self):
        qs = (
            Order.objects.filter(user=self.request.user)
            .prefetch_related("items__product")
            .order_by("-created_at")
        )
        return qs
