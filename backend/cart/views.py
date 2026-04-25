from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.decorators.http import require_http_methods
from django.views.generic import DetailView

from orders.models import CartItem
from products.models import Product

from .utils import (
    add_product_to_cart,
    get_cart,
    merge_guest_cart_if_any,
    remove_guest_line,
    set_guest_line_quantity,
)


@require_http_methods(["GET", "POST"])
def AddToCartView(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if product.stock <= 0:
        messages.error(request, "Produit en rupture de stock")
        return redirect("product_detail", pk=pk)

    if request.method == "POST":
        try:
            qty = int(request.POST.get("quantity", 1))
        except (TypeError, ValueError):
            qty = 1
        add_product_to_cart(request, product, quantity=qty, increment=False)
        messages.success(request, "Panier mis à jour.")
        return redirect("cart_detail")

    add_product_to_cart(request, product, increment=True)
    return redirect("cart_detail")


class CartDetailsView(DetailView):
    """
    Vue détail panier (énoncé: utiliser get_object()).
    On renvoie soit le Cart de l'utilisateur, soit un objet "guest cart".
    """

    template_name = "cart/detail_cart.html"
    context_object_name = "cart"

    def get_object(self, queryset=None):
        data = get_cart(self.request)
        return data.get("cart")

    def get_context_data(self, **kwargs):
        if self.request.user.is_authenticated:
            merge_guest_cart_if_any(self.request)
        ctx = super().get_context_data(**kwargs)
        ctx.update(get_cart(self.request))
        return ctx


class CartItemDeleteView(View):
    template_name = "cart/cartitem_delete.html"

    def get(self, request, pk):
        if request.user.is_authenticated:
            item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
            return render(request, self.template_name, {"item": item, "is_guest": False})
        product = get_object_or_404(Product, pk=pk)
        return render(request, self.template_name, {"product": product, "is_guest": True})

    def post(self, request, pk):
        if request.user.is_authenticated:
            item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
            item.delete()
        else:
            remove_guest_line(request, pk)
        messages.success(request, "Article retiré du panier.")
        return redirect("cart_detail")


class CartItemUpdateView(View):
    def post(self, request, pk):
        try:
            quantity = int(request.POST.get("quantity", 1))
        except (TypeError, ValueError):
            quantity = 1

        if request.user.is_authenticated:
            item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
            if quantity < 1:
                quantity = 1
            if quantity > item.product.stock:
                quantity = item.product.stock
            item.quantity = quantity
            item.save()
        else:
            set_guest_line_quantity(request, pk, quantity)

        return redirect("cart_detail")
