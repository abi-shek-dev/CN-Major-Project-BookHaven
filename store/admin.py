"""
BookHaven - Admin Configuration
Enhanced admin with image previews, inline editors, and custom displays.
"""

from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import (
    Category, Book, Subscriber, Cart, CartItem,
    Order, OrderItem, UserProfile, Wishlist, Review
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display  = ['icon', 'name', 'slug', 'book_count', 'created_at']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name', 'description']
    list_per_page = 20

    def book_count(self, obj):
        count = obj.books.count()
        return format_html(
            '<span style="background:#ede9fe;color:#7c3aed;padding:2px 10px;'
            'border-radius:50px;font-size:.8rem;font-weight:600">{}</span>', count
        )
    book_count.short_description = 'Books'


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display   = [
        'cover_preview', 'title', 'author', 'category',
        'price', 'stock', 'rating', 'flags'
    ]
    list_filter    = ['category', 'is_best_seller', 'is_new_arrival', 'is_audiobook', 'is_featured']
    search_fields  = ['title', 'author', 'isbn']
    list_editable  = ['price', 'stock']
    readonly_fields = ['cover_preview_large', 'rating', 'created_at', 'updated_at']
    list_per_page  = 25

    fieldsets = (
        ('📖 Book Information', {
            'fields': ('title', 'author', 'category', 'description', 'isbn', 'language', 'pages', 'published_year')
        }),
        ('🖼️ Cover Image', {
            'fields': ('cover_preview_large', 'cover_image', 'cover_url'),
            'description': 'Upload an image OR paste an external URL — uploaded image takes priority.'
        }),
        ('💰 Pricing & Inventory', {
            'fields': ('price', 'stock', 'rating')
        }),
        ('🏷️ Featured Flags', {
            'fields': ('is_best_seller', 'is_new_arrival', 'is_audiobook', 'is_featured')
        }),
        ('📅 Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def cover_preview(self, obj):
        url = obj.get_cover()
        if url:
            return format_html(
                '<img src="{}" style="width:38px;height:52px;object-fit:cover;'
                'border-radius:5px;box-shadow:0 2px 8px rgba(0,0,0,0.25)">', url
            )
        return mark_safe(
            '<div style="width:38px;height:52px;background:linear-gradient(135deg,#6c63ff,#a78bfa);'
            'border-radius:5px;display:flex;align-items:center;justify-content:center;'
            'font-size:1.2rem">📚</div>'
        )
    cover_preview.short_description = ''

    def cover_preview_large(self, obj):
        url = obj.get_cover()
        if url:
            return format_html(
                '<img src="{}" style="height:160px;border-radius:8px;box-shadow:0 4px 16px rgba(0,0,0,0.2)">', url
            )
        return '—'
    cover_preview_large.short_description = 'Current Cover'

    def flags(self, obj):
        badges = []
        if obj.is_best_seller:
            badges.append('<span style="background:#fef3c7;color:#d97706;padding:1px 8px;border-radius:50px;font-size:.72rem">🏆 Bestseller</span>')
        if obj.is_new_arrival:
            badges.append('<span style="background:#d1fae5;color:#059669;padding:1px 8px;border-radius:50px;font-size:.72rem">✨ New</span>')
        if obj.is_audiobook:
            badges.append('<span style="background:#dbeafe;color:#2563eb;padding:1px 8px;border-radius:50px;font-size:.72rem">🎧 Audio</span>')
        if obj.is_featured:
            badges.append('<span style="background:#fce7f3;color:#be185d;padding:1px 8px;border-radius:50px;font-size:.72rem">⭐ Featured</span>')
        return mark_safe(' '.join(badges)) if badges else '—'
    flags.short_description = 'Flags'


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display  = ['email', 'subscribed_at', 'active_badge']
    list_filter   = ['is_active']
    search_fields = ['email']
    list_per_page = 30

    def active_badge(self, obj):
        if obj.is_active:
            return mark_safe('<span style="background:#d1fae5;color:#059669;padding:2px 10px;border-radius:50px;font-size:.8rem">✓ Active</span>')
        return mark_safe('<span style="background:#fee2e2;color:#dc2626;padding:2px 10px;border-radius:50px;font-size:.8rem">Inactive</span>')
    active_badge.short_description = 'Status'


class CartItemInline(admin.TabularInline):
    model          = CartItem
    extra          = 0
    readonly_fields = ['book', 'quantity', 'subtotal']

    def subtotal(self, obj):
        return f"₹{obj.get_subtotal():.2f}"
    subtotal.short_description = 'Subtotal'


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['session_key', 'created_at', 'item_count', 'cart_total']
    inlines      = [CartItemInline]

    def item_count(self, obj):
        return obj.items.count()
    item_count.short_description = 'Items'

    def cart_total(self, obj):
        return f"₹{obj.get_total():.2f}"
    cart_total.short_description = 'Total'


class OrderItemInline(admin.TabularInline):
    model          = OrderItem
    extra          = 0
    readonly_fields = ['book_title', 'book_author', 'price', 'quantity', 'subtotal']

    def subtotal(self, obj):
        return f"₹{obj.get_subtotal():.2f}"
    subtotal.short_description = 'Subtotal'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display   = ['id', 'full_name', 'email', 'total_amount', 'status_badge', 'ordered_at']
    list_filter    = ['is_paid', 'status']
    search_fields  = ['full_name', 'email']
    readonly_fields = ['ordered_at', 'session_key']
    inlines        = [OrderItemInline]
    list_per_page  = 25

    def status_badge(self, obj):
        colors = {
            'pending':    ('#fef3c7', '#d97706'),
            'processing': ('#dbeafe', '#2563eb'),
            'shipped':    ('#e0e7ff', '#4338ca'),
            'delivered':  ('#d1fae5', '#059669'),
            'cancelled':  ('#fee2e2', '#dc2626'),
        }
        bg, fg = colors.get(obj.status, ('#f3f4f6', '#374151'))
        paid   = ' ✓ Paid' if obj.is_paid else ''
        return format_html(
            '<span style="background:{};color:{};padding:3px 12px;border-radius:50px;'
            'font-size:.78rem;font-weight:700">{}{}</span>',
            bg, fg, obj.get_status_display(), paid
        )
    status_badge.short_description = 'Status'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display  = ['user', 'phone', 'created_at']
    search_fields = ['user__username', 'user__email', 'phone']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display  = ['book', 'user', 'star_display', 'created_at']
    list_filter   = ['rating']
    search_fields = ['book__title', 'user__username', 'comment']
    readonly_fields = ['created_at']

    def star_display(self, obj):
        return '★' * obj.rating + '☆' * (5 - obj.rating)
    star_display.short_description = 'Rating'


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display  = ['user', 'book', 'added_at']
    search_fields = ['user__username', 'book__title']
