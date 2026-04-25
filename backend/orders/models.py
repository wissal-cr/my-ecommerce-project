from django.db import models
from django.conf import settings
from products.models import Product

# --- SYSTÈME DE PANIER ---

class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Panier de {self.user.username}"

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    @property
    def line_total(self):
        return self.product.price * self.quantity


# --- SYSTÈME DE COMMANDE ---

class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Total à payer")
    shipping_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Frais de livraison",
    )
    status = models.CharField(max_length=50, default='En attente')
    created_at = models.DateTimeField(auto_now_add=True)
    shipping_address = models.TextField()

    def __str__(self):
        return f"Commande {self.id} - {self.user.username}"

    @property
    def products_subtotal(self):
        from decimal import Decimal
        return sum(
            (line.line_total for line in self.items.all()),
            start=Decimal("0"),
        )

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2) # Prix au moment de l'achat

    def __str__(self):
        return f"{self.quantity} x {self.product.name} (Commande {self.order.id})"

    @property
    def line_total(self):
        return self.price * self.quantity