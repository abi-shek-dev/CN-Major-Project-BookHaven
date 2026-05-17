"""
BookHaven - Store URL Configuration
All store app routes with clean naming conventions.
"""

from django.urls import path
from . import views

urlpatterns = [
    # ── Core Pages ─────────────────────────────────────────────────────────────
    path('', views.home, name='home'),

    # ── Books ──────────────────────────────────────────────────────────────────
    path('books/', views.book_list, name='book_list'),
    path('books/<int:pk>/', views.book_detail, name='book_detail'),

    # ── AI Summary (AJAX) ──────────────────────────────────────────────────────
    path('books/<int:pk>/summary/', views.get_ai_summary, name='ai_summary'),

    # ── Cart ───────────────────────────────────────────────────────────────────
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('cart/count/', views.cart_count_api, name='cart_count'),

    # ── Checkout ───────────────────────────────────────────────────────────────
    path('checkout/', views.checkout, name='checkout'),
    path('order/success/<int:order_id>/', views.order_success, name='order_success'),

    # ── Wishlist ───────────────────────────────────────────────────────────────
    path('wishlist/<int:pk>/toggle/', views.toggle_wishlist, name='toggle_wishlist'),

    # ── Newsletter ─────────────────────────────────────────────────────────────
    path('subscribe/', views.subscribe, name='subscribe'),

    # ── Auth ───────────────────────────────────────────────────────────────────
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),

    # ── Review ─────────────────────────────────────────────────────────────────
    path('books/<int:pk>/review/', views.submit_review, name='submit_review'),
]
