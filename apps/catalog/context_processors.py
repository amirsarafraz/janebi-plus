from .models import Category


def nav_categories(request):
    categories = Category.objects.filter(is_active=True)
    return {'nav_categories': categories}
