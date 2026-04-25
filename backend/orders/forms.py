from django import forms

from .models import Order


class OrderForm(forms.ModelForm):
    """Formulaire généré à partir du modèle Order (champs éditables au checkout)."""

    class Meta:
        model = Order
        fields = ("shipping_address",)
        widgets = {
            "shipping_address": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 6,
                    "required": True,
                    "placeholder": "Rue, ville, code postal…",
                }
            ),
        }
        labels = {
            "shipping_address": "Adresse de livraison",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["shipping_address"].required = True
