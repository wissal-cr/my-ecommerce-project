from django.db import models
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField(max_length=250, unique=True, verbose_name="Nom")
    slug = models.SlugField(max_length=250, unique=True, blank=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "categorie"
            candidate = base
            i = 2
            while Category.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base}-{i}"
                i += 1
            self.slug = candidate
        super().save(*args, **kwargs)

class Product(models.Model):
    name = models.CharField(max_length=250, verbose_name="Nom")
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix")
    stock = models.PositiveIntegerField(default=0, verbose_name="quantité en stock")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='products', verbose_name="catégorie")
    # Nouveau champ image
    image = models.ImageField(null=True, blank=True, upload_to='products/')

    def __str__(self):
        return self.name
    