from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def mad(value):
    """Affiche un montant au format type maquette : 1 490,89 MAD."""
    if value is None:
        return ""
    try:
        if isinstance(value, Decimal):
            v = value
        else:
            v = Decimal(str(value))
    except Exception:
        return ""
    s = f"{v:.2f}"
    int_part, dec = s.split(".")
    # espaces milliers style FR
    rev = int_part[::-1]
    chunks = [rev[i : i + 3] for i in range(0, len(rev), 3)]
    int_fmt = " ".join(c[::-1] for c in reversed(chunks))
    return f"{int_fmt},{dec} MAD"
