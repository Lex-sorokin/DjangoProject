from django.conf import settings
from django.core.cache import cache
from catalog.models import Product


def get_products_from_cache():
    """Задание 4: Низкоуровневое кеширование для общего списка продуктов."""
    if not settings.CACHE_ENABLED:
        return Product.objects.all()

    cache_key = 'products_list'
    products = cache.get(cache_key)

    if products is not None:
        return products

    products = Product.objects.all()
    cache.set(cache_key, products, 60 * 15)  # Кеш на 15 минут
    return products


def get_products_by_category(category_id):
    """Задание 3 и 4: Возвращает закешированный список продуктов указанной категории."""
    if not settings.CACHE_ENABLED:
        return Product.objects.filter(category_id=category_id)

    cache_key = f'products_category_{category_id}'
    products = cache.get(cache_key)

    if products is not None:
        return products

    products = Product.objects.filter(category_id=category_id)
    cache.set(cache_key, products, 60 * 15)
    return products
