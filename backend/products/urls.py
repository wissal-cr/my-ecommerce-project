from django.urls import path

from .views import (
    CategoryCreateView,
    CategoryDeleteView,
    CategoryUpdateView,
    ProductCreateView,
    ProductDeleteView,
    ProductDetailsView,
    ProductListView,
    ProductUpdateView,
    StaffCategoryListView,
    StaffProductListView,
)

urlpatterns = [
    path("", ProductListView.as_view(), name="product_list"),
    path("product/<int:pk>/", ProductDetailsView.as_view(), name="product_detail"),
    path("gestion/", StaffProductListView.as_view(), name="product_manage_list"),
    path("gestion/nouveau/", ProductCreateView.as_view(), name="product_create"),
    path("gestion/<int:pk>/modifier/", ProductUpdateView.as_view(), name="product_update"),
    path("gestion/<int:pk>/supprimer/", ProductDeleteView.as_view(), name="product_delete"),
    path("gestion/categories/", StaffCategoryListView.as_view(), name="category_manage_list"),
    path(
        "gestion/categories/nouvelle/",
        CategoryCreateView.as_view(),
        name="category_create",
    ),
    path(
        "gestion/categories/<int:pk>/modifier/",
        CategoryUpdateView.as_view(),
        name="category_update",
    ),
    path(
        "gestion/categories/<int:pk>/supprimer/",
        CategoryDeleteView.as_view(),
        name="category_delete",
    ),
]