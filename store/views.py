"""
BookHaven - Views
Clean, modular view functions for all store pages.
Context processors handle categories + cart_count globally.
"""

import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import (
    Book, Category, Subscriber, Cart, CartItem,
    Order, OrderItem, UserProfile, Wishlist, Review
)
from .services.ai_service import get_book_summary


# ─── Cart Helpers ─────────────────────────────────────────────────────────────

def get_or_create_cart(request):
    """Return (or create) the session cart for this visitor."""
    if not request.session.session_key:
        request.session.create()
    cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key)
    return cart


# ─── Authentication ───────────────────────────────────────────────────────────

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        fname    = request.POST.get('first_name', '').strip()
        lname    = request.POST.get('last_name', '').strip()
        email    = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        confirm  = request.POST.get('confirm_password', '')

        if password != confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'store/signup.html')

        if len(password) < 8:
            messages.error(request, 'Password must be at least 8 characters.')
            return render(request, 'store/signup.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'An account with this email already exists. Please log in.')
            return redirect('login')

        # Generate unique username from email prefix
        base = email.split('@')[0]
        username = base
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base}{counter}"
            counter += 1

        user = User.objects.create_user(
            username=username, email=email, password=password,
            first_name=fname, last_name=lname,
        )
        UserProfile.objects.create(user=user)
        login(request, user)
        messages.success(request, f'Welcome to BookHaven, {fname or username}! 🎉')
        return redirect('home')

    return render(request, 'store/signup.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        email    = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(request, username=user_obj.username, password=password)
            if user:
                login(request, user)
                display = user.first_name or user.username
                messages.success(request, f'Welcome back, {display}! 👋')
                return redirect(request.GET.get('next', 'home'))
            else:
                messages.error(request, 'Incorrect password. Please try again.')
        except User.DoesNotExist:
            messages.error(request, 'No account found with this email address.')

    return render(request, 'store/login.html')


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out. See you soon! 👋')
    return redirect('home')


@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    orders   = Order.objects.filter(email=request.user.email)
    wishlist = Wishlist.objects.filter(user=request.user).select_related('book')

    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name', request.user.first_name)
        request.user.last_name  = request.POST.get('last_name', request.user.last_name)
        request.user.save()
        profile.phone   = request.POST.get('phone', profile.phone)
        profile.address = request.POST.get('address', profile.address)
        profile.bio     = request.POST.get('bio', profile.bio)
        profile.save()
        messages.success(request, 'Profile updated successfully! ✅')
        return redirect('profile')

    return render(request, 'store/profile.html', {
        'profile': profile, 'orders': orders, 'wishlist': wishlist,
    })


# ─── Home ─────────────────────────────────────────────────────────────────────

def home(request):
    context = {
        'best_sellers':  Book.objects.filter(is_best_seller=True)[:8],
        'new_arrivals':  Book.objects.filter(is_new_arrival=True)[:8],
        'audiobooks':    Book.objects.filter(is_audiobook=True)[:4],
        'featured_books': Book.objects.filter(is_featured=True)[:3],
        'featured_cats': Category.objects.all()[:6],
        'total_books':   Book.objects.count(),
        'total_authors': Book.objects.values('author').distinct().count(),
    }
    return render(request, 'store/home.html', context)


# ─── Book Listing ──────────────────────────────────────────────────────────────

def book_list(request):
    books          = Book.objects.select_related('category').all()
    category_slug  = request.GET.get('category', '')
    search_query   = request.GET.get('q', '').strip()
    sort_by        = request.GET.get('sort', '')
    book_type      = request.GET.get('type', '')
    selected_cat   = None

    if category_slug:
        selected_cat = get_object_or_404(Category, slug=category_slug)
        books = books.filter(category=selected_cat)

    if search_query:
        books = books.filter(
            Q(title__icontains=search_query) |
            Q(author__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    if book_type == 'bestseller':
        books = books.filter(is_best_seller=True)
    elif book_type == 'new':
        books = books.filter(is_new_arrival=True)
    elif book_type == 'audio':
        books = books.filter(is_audiobook=True)

    sort_map = {
        'price_asc':  'price',
        'price_desc': '-price',
        'rating':     '-rating',
        'newest':     '-created_at',
        'title':      'title',
    }
    books = books.order_by(sort_map.get(sort_by, '-created_at'))

    return render(request, 'store/book_list.html', {
        'books':            books,
        'selected_category': selected_cat,
        'search_query':     search_query,
        'sort_by':          sort_by,
        'book_type':        book_type,
        'total_results':    books.count(),
    })


def book_detail(request, pk):
    book         = get_object_or_404(Book.objects.select_related('category'), pk=pk)
    reviews      = book.reviews.select_related('user').all()
    related      = Book.objects.filter(category=book.category).exclude(pk=pk)[:4]
    in_wishlist  = False
    user_reviewed = False

    if request.user.is_authenticated:
        in_wishlist   = Wishlist.objects.filter(user=request.user, book=book).exists()
        user_reviewed = Review.objects.filter(user=request.user, book=book).exists()

    return render(request, 'store/book_detail.html', {
        'book':          book,
        'reviews':       reviews,
        'related':       related,
        'in_wishlist':   in_wishlist,
        'user_reviewed': user_reviewed,
    })


# ─── AI Summary (AJAX endpoint) ───────────────────────────────────────────────

def get_ai_summary(request, pk):
    """AJAX-only endpoint — returns JSON with the AI-generated summary."""
    book   = get_object_or_404(Book, pk=pk)
    result = get_book_summary(book.title, book.author)
    return JsonResponse(result)


# ─── Reviews ─────────────────────────────────────────────────────────────────

@login_required
@require_POST
def submit_review(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if Review.objects.filter(user=request.user, book=book).exists():
        messages.warning(request, 'You have already reviewed this book.')
        return redirect('book_detail', pk=pk)

    rating  = min(max(int(request.POST.get('rating', 5)), 1), 5)
    comment = request.POST.get('comment', '').strip()

    if not comment:
        messages.error(request, 'Please write a comment for your review.')
        return redirect('book_detail', pk=pk)

    Review.objects.create(book=book, user=request.user, rating=rating, comment=comment)
    book.refresh_rating()
    messages.success(request, 'Your review has been published! ⭐')
    return redirect('book_detail', pk=pk)


# ─── Cart ─────────────────────────────────────────────────────────────────────

def cart_view(request):
    cart  = get_or_create_cart(request)
    items = cart.items.select_related('book').all()
    return render(request, 'store/cart.html', {
        'cart':  cart,
        'items': items,
        'total': cart.get_total(),
    })


@require_POST
def add_to_cart(request, pk):
    book = get_object_or_404(Book, pk=pk)
    cart = get_or_create_cart(request)
    item, created = CartItem.objects.get_or_create(cart=cart, book=book)
    if not created:
        item.quantity += 1
        item.save()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': f'"{book.title}" added to cart!',
            'cart_count': cart.get_item_count(),
        })

    messages.success(request, f'"{book.title}" added to your cart! 🛒')
    return redirect(request.META.get('HTTP_REFERER', 'home'))


@require_POST
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id)
    item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart')


@require_POST
def update_cart_item(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id)
    qty  = int(request.POST.get('quantity', 1))
    if qty < 1:
        item.delete()
        messages.info(request, 'Item removed from cart.')
    else:
        item.quantity = qty
        item.save()
    return redirect('cart')


def cart_count_api(request):
    """Lightweight endpoint to refresh cart count badge."""
    count = 0
    if request.session.session_key:
        try:
            cart  = Cart.objects.get(session_key=request.session.session_key)
            count = cart.get_item_count()
        except Cart.DoesNotExist:
            pass
    return JsonResponse({'count': count})


def checkout(request):
    cart  = get_or_create_cart(request)
    items = cart.items.select_related('book').all()

    if not items.exists():
        messages.warning(request, 'Your cart is empty!')
        return redirect('cart')

    if request.method == 'POST':
        order = Order.objects.create(
            session_key  = request.session.session_key,
            full_name    = request.POST.get('full_name', '').strip(),
            email        = request.POST.get('email', '').strip(),
            address      = request.POST.get('address', '').strip(),
            city         = request.POST.get('city', '').strip(),
            pincode      = request.POST.get('pincode', '').strip(),
            total_amount = cart.get_total(),
            is_paid      = True,
            status       = 'processing',
        )
        # Snapshot each item
        for cart_item in items:
            OrderItem.objects.create(
                order       = order,
                book        = cart_item.book,
                book_title  = cart_item.book.title,
                book_author = cart_item.book.author,
                price       = cart_item.book.price,
                quantity    = cart_item.quantity,
            )
        cart.items.all().delete()
        messages.success(request, f'Order #{order.id} placed successfully! 🎉')
        return redirect('order_success', order_id=order.id)

    pre_fill = {}
    if request.user.is_authenticated:
        pre_fill = {
            'full_name': request.user.get_full_name(),
            'email':     request.user.email,
        }

    return render(request, 'store/checkout.html', {
        'items':    items,
        'total':    cart.get_total(),
        'pre_fill': pre_fill,
    })


def order_success(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    return render(request, 'store/order_success.html', {'order': order})


# ─── Wishlist ─────────────────────────────────────────────────────────────────

@login_required
def toggle_wishlist(request, pk):
    book = get_object_or_404(Book, pk=pk)
    obj, created = Wishlist.objects.get_or_create(user=request.user, book=book)
    if not created:
        obj.delete()
        messages.info(request, f'Removed "{book.title}" from wishlist.')
    else:
        messages.success(request, f'"{book.title}" added to wishlist! ❤️')
    return redirect(request.META.get('HTTP_REFERER', 'book_detail'))


# ─── Newsletter ───────────────────────────────────────────────────────────────

@require_POST
def subscribe(request):
    email = request.POST.get('email', '').strip().lower()
    if email:
        _, created = Subscriber.objects.get_or_create(email=email)
        if created:
            messages.success(request, 'Subscribed successfully! Welcome to the BookHaven family. 🎉')
        else:
            messages.info(request, 'You are already subscribed — thank you!')
    return redirect(request.META.get('HTTP_REFERER', 'home'))
