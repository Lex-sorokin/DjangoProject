from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from catalog.models import Product, Category
from catalog.forms import ProductForm, ProductModeratorForm
from catalog.services import get_products_from_cache, get_products_by_category


class ContactView(View):
    template_name = "catalog/contacts.html"

    def get(self, request, *args, **kwargs):
        return render(request, self.template_name)

    def post(self, request, *args, **kwargs):
        name = request.POST.get("name")
        phone = request.POST.get("phone")
        message = request.POST.get("message")

        return HttpResponse(f"Спасибо, {name}! Сообщение получено.")


class ProductListView(ListView):
    model = Product

    def get_queryset(self):
        # Задание 4: Используем низкоуровневое кеширование из сервиса
        return get_products_from_cache()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context


@method_decorator(cache_page(60 * 15), name='dispatch')
class ProductDetailView(LoginRequiredMixin, DetailView):
    model = Product


class CategoryProductListView(ListView):
    # Задание 3: Отдельное представление для списка продуктов в категории
    model = Product
    template_name = 'catalog/category_products.html'
    context_object_name = 'products'

    def get_queryset(self):
        category_id = self.kwargs.get('pk')
        return get_products_by_category(category_id)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        category_id = self.kwargs.get('pk')
        context['category'] = get_object_or_404(Category, pk=category_id)
        return context


class ProductCreateView(LoginRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    success_url = reverse_lazy('catalog:product_list')

    def form_valid(self, form):
        # Автоматически привязываем текущего пользователя
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ProductUpdateView(LoginRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    success_url = reverse_lazy('catalog:product_list')

    def get_form_class(self):
        user = self.request.user
        # Если это владелец — даем полную форму редактирования
        if user == self.object.owner:
            return ProductForm
        # Если это модератор с нужным правом — даем форму модерации
        if user.has_perm('catalog.can_unpublish_product'):
            return ProductModeratorForm
        # Всем остальным запрещаем доступ
        raise PermissionDenied


class ProductDeleteView(LoginRequiredMixin, DeleteView):
    model = Product
    success_url = reverse_lazy('catalog:product_list')

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        user = self.request.user
        # Удалять может только владелец ИЛИ модератор с правом на удаление
        if obj.owner != user and not user.has_perm('catalog.delete_product'):
            raise PermissionDenied
        return obj


# Опционально: отдельная кнопка быстрой отмены публикации для модератора
class UnpublishProductView(LoginRequiredMixin, View):
    def post(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        if not request.user.has_perm('catalog.can_unpublish_product'):
            raise PermissionDenied
        product.is_published = False
        product.save()
        return redirect('catalog:product_list')
