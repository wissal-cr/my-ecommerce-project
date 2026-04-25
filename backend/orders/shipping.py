"""
Logique de livraison (frais de port) — utilisée par le panier et la commande.
"""

from decimal import Decimal

from django.conf import settings


def shipping_fee_for_subtotal(products_subtotal: Decimal) -> Decimal:
    """
    Retourne les frais de livraison (MAD) pour un sous-total produits donné.

    - SHIPPING_FLAT_RATE : forfait appliqué si la livraison n’est pas offerte.
    - FREE_SHIPPING_MIN_SUBTOTAL : si défini (non None), livraison gratuite
      lorsque le sous-total produits est >= à ce montant.
    """
    flat = Decimal(str(getattr(settings, "SHIPPING_FLAT_RATE", "0")))
    threshold = getattr(settings, "FREE_SHIPPING_MIN_SUBTOTAL", None)
    if threshold is not None:
        threshold_dec = Decimal(str(threshold))
        if products_subtotal >= threshold_dec:
            return Decimal("0")
    return flat
