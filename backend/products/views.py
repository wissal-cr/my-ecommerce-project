from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import DetailView, ListView
from django.views.generic.edit import CreateView, DeleteView, UpdateView

from .forms import CategoryForm, ProductForm
from .models import Category, Product


def staff_check(user):
    return user.is_authenticated and user.is_staff


class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return staff_check(self.request.user)


class ProductListView(ListView):
    model = Product
    template_name = "products/product_list.html"
    context_object_name = "products"


class ProductDetailsView(DetailView):
    model = Product
    template_name = "productDetail.html"
    context_object_name = "product"


# --- CRUD (réservé au personnel : is_staff) ---


class StaffProductListView(LoginRequiredMixin, StaffRequiredMixin, ListView):
    model = Product
    template_name = "products/product_manage_list.html"
    context_object_name = "products"
    ordering = ["name"]


class ProductCreateView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = "products/product_form.html"
    success_url = reverse_lazy("product_manage_list")


class ProductUpdateView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "products/product_form.html"
    success_url = reverse_lazy("product_manage_list")


class ProductDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = Product
    template_name = "products/product_confirm_delete.html"
    success_url = reverse_lazy("product_manage_list")


# --- CRUD Catégories (réservé au personnel : is_staff) ---


class StaffCategoryListView(LoginRequiredMixin, StaffRequiredMixin, ListView):
    model = Category
    template_name = "products/category_manage_list.html"
    context_object_name = "categories"
    ordering = ["name"]


class CategoryCreateView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = "products/category_form.html"
    success_url = reverse_lazy("category_manage_list")


class CategoryUpdateView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = "products/category_form.html"
    success_url = reverse_lazy("category_manage_list")


class CategoryDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = Category
    template_name = "products/category_confirm_delete.html"
    success_url = reverse_lazy("category_manage_list")
