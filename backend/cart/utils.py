"""
Panier : utilisateur connecté (modèles Cart / CartItem) ou visiteur (session).
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any

SESSION_CART_KEY = "guest_cart"


@dataclass
class GuestCartLine:
    """Ligne de panier invité (équivalent minimal d’un CartItem pour les templates)."""

    product: Any
    quantity: int

    @property
    def line_total(self) -> Decimal:
        return self.product.price * self.quantity


def _session_lines(request) -> list[dict]:
    raw = request.session.get(SESSION_CART_KEY)
    if not isinstance(raw, list):
        return []
    return [dict(x) for x in raw]


def _set_session_lines(request, lines: list[dict]) -> None:
    request.session[SESSION_CART_KEY] = lines
    request.session.modified = True


def get_cart(request) -> dict:
    """
    Retourne un dict commun :
      - cart : instance Cart ou None (invité)
      - items : liste de CartItem (user) ou GuestCartLine (invité)
      - subtotal : Decimal (produits uniquement)
      - shipping_fee : Decimal
      - grand_total : Decimal (sous-total + livraison)
      - is_guest : bool
    """
    from orders.models import Cart
    from orders.shipping import shipping_fee_for_subtotal

    if request.user.is_authenticated:
        cart, _ = Cart.objects.prefetch_related("items__product").get_or_create(
            user=request.user
        )
        items = list(cart.items.select_related("product").all())
        subtotal = sum(
            (i.line_total for i in items),
            start=Decimal("0"),
        )
        shipping_fee = shipping_fee_for_subtotal(subtotal)
        grand_total = subtotal + shipping_fee
        return {
            "cart": cart,
            "items": items,
            "subtotal": subtotal,
            "shipping_fee": shipping_fee,
            "grand_total": grand_total,
            "is_guest": False,
        }

    from products.models import Product

    lines = _session_lines(request)
    items: list[GuestCartLine] = []
    cleaned: list[dict] = []
    for row in lines:
        pid = row.get("product_id")
        try:
            qty = int(row.get("quantity", 1))
        except (TypeError, ValueError):
            qty = 1
        try:
            product = Product.objects.get(pk=pid)
        except (Product.DoesNotExist, TypeError, ValueError):
            continue
        qty = max(1, min(qty, product.stock))
        items.append(GuestCartLine(product=product, quantity=qty))
        cleaned.append({"product_id": product.pk, "quantity": qty})
    if cleaned != lines:
        _set_session_lines(request, cleaned)
    subtotal = sum((i.line_total for i in items), start=Decimal("0"))
    shipping_fee = shipping_fee_for_subtotal(subtotal)
    grand_total = subtotal + shipping_fee
    return {
        "cart": None,
        "items": items,
        "subtotal": subtotal,
        "shipping_fee": shipping_fee,
        "grand_total": grand_total,
        "is_guest": True,
    }


def add_product_to_cart(
    request,
    product,
    *,
    quantity: int | None = None,
    increment: bool = False,
) -> None:
    """Ajoute ou met à jour une ligne (DB ou session)."""
    from orders.models import Cart, CartItem

    if product.stock <= 0:
        return

    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if increment or quantity is None:
            if created:
                cart_item.quantity = 1
            else:
                cart_item.quantity = min(cart_item.quantity + 1, product.stock)
        else:
            q = max(1, min(int(quantity), product.stock))
            cart_item.quantity = q
        cart_item.save()
        return

    lines = _session_lines(request)
    idx = next(
        (i for i, r in enumerate(lines) if r.get("product_id") == product.pk),
        None,
    )
    if increment or quantity is None:
        if idx is None:
            lines.append({"product_id": product.pk, "quantity": 1})
        else:
            lines[idx]["quantity"] = min(lines[idx]["quantity"] + 1, product.stock)
    else:
        q = max(1, min(int(quantity), product.stock))
        if idx is None:
            lines.append({"product_id": product.pk, "quantity": q})
        else:
            lines[idx]["quantity"] = q
    _set_session_lines(request, lines)


def set_guest_line_quantity(request, product_id: int, quantity: int) -> None:
    from products.models import Product

    try:
        product = Product.objects.get(pk=product_id)
    except Product.DoesNotExist:
        return
    lines = _session_lines(request)
    for row in lines:
        if row.get("product_id") == product_id:
            q = max(1, min(int(quantity), product.stock))
            row["quantity"] = q
            break
    _set_session_lines(request, lines)


def remove_guest_line(request, product_id: int) -> None:
    lines = [r for r in _session_lines(request) if r.get("product_id") != product_id]
    _set_session_lines(request, lines)


def merge_guest_cart_if_any(request) -> None:
    """Après connexion : fusionne le panier session dans le panier base de données."""
    if not request.user.is_authenticated:
        return
    lines = _session_lines(request)
    if not lines:
        return
    from orders.models import Cart, CartItem
    from products.models import Product

    cart, _ = Cart.objects.get_or_create(user=request.user)
    for row in lines:
        try:
            product = Product.objects.get(pk=row["product_id"])
        except (Product.DoesNotExist, KeyError):
            continue
        qty = max(1, min(int(row.get("quantity", 1)), product.stock))
        cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if created:
            cart_item.quantity = qty
        else:
            cart_item.quantity = min(cart_item.quantity + qty, product.stock)
        cart_item.save()
    request.session.pop(SESSION_CART_KEY, None)
    request.session.modified = True


def clear_cart(request) -> None:
    """Vide le panier (après commande ou action manuelle)."""
    from orders.models import Cart

    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            cart.items.all().delete()
    else:
        request.session.pop(SESSION_CART_KEY, None)
        request.session.modified = True
