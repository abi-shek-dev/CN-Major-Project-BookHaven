"""
BookHaven - Template Context Processors
Injects global data (categories, cart count) into every template automatically.
"""

from .models import Category, Cart


def global_context(request):
    """
    Provides globally-available context to all templates.
    Eliminates the need to pass categories/cart_count in every view.
    """
    categories = Category.objects.all()
    cart_count = 0

    if request.session.session_key:
        try:
            cart = Cart.objects.get(session_key=request.session.session_key)
            cart_count = cart.get_item_count()
        except Cart.DoesNotExist:
            pass

    return {
        'categories': categories,
        'cart_count': cart_count,
    }
