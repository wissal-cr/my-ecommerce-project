from django.contrib import admin
from .models import Category, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    # Génère automatiquement le slug à partir du nom
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # Colonnes affichées dans la liste des produits
    list_display = ('name', 'category', 'price', 'stock')
    # Ajoute un filtre latéral par catégorie
    list_filter = ('category',)
    # Ajoute une barre de recherche
    search_fields = ('name', 'description')