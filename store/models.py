"""
BookHaven - Data Models
Clean, well-documented models for the entire store platform.
"""

from django.db import models
from django.contrib.auth.models import User
from django.db.models import Avg


class Category(models.Model):
    """Book categories for filtering and navigation."""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=10, default='📚', help_text='Emoji icon for this category')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_book_count(self):
        return self.books.count()


class Book(models.Model):
    """Core book model with all store-related metadata."""
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150)
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name='books'
    )
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    cover_image = models.ImageField(
        upload_to='book_covers/', blank=True, null=True
    )
    cover_url = models.URLField(
        blank=True, null=True,
        help_text="External cover image URL (e.g. Open Library)"
    )
    isbn = models.CharField(max_length=20, unique=True, blank=True)
    stock = models.IntegerField(default=0)
    is_best_seller = models.BooleanField(default=False)
    is_new_arrival = models.BooleanField(default=False)
    is_audiobook = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    rating = models.FloatField(default=0.0)
    pages = models.IntegerField(null=True, blank=True)
    language = models.CharField(max_length=50, default='English')
    published_year = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def get_cover(self):
        """Returns the best available cover URL (uploaded > external > None)."""
        if self.cover_image:
            return self.cover_image.url
        if self.cover_url:
            return self.cover_url
        return None

    def is_in_stock(self):
        return self.stock > 0

    def get_star_range(self):
        """Returns a range for template star rendering (1–5)."""
        return range(1, 6)

    def refresh_rating(self):
        """Recalculate rating from all reviews."""
        avg = self.reviews.aggregate(Avg('rating'))['rating__avg']
        self.rating = round(avg, 1) if avg else 0.0
        self.save(update_fields=['rating'])

    def __str__(self):
        return f"{self.title} by {self.author}"


class Subscriber(models.Model):
    """Newsletter subscription model."""
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-subscribed_at']

    def __str__(self):
        return self.email


class Cart(models.Model):
    """Session-based shopping cart."""
    session_key = models.CharField(max_length=40, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart [{self.session_key[:8]}...]"

    def get_total(self):
        return sum(item.get_subtotal() for item in self.items.all())

    def get_item_count(self):
        return sum(item.quantity for item in self.items.all())


class CartItem(models.Model):
    """Individual line item inside a cart."""
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'book')

    def __str__(self):
        return f"{self.quantity}× {self.book.title}"

    def get_subtotal(self):
        return self.book.price * self.quantity


class Order(models.Model):
    """Placed order (dummy checkout — no real payment)."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    session_key = models.CharField(max_length=40)
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    address = models.TextField()
    city = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='processing')
    is_paid = models.BooleanField(default=False)
    ordered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-ordered_at']

    def __str__(self):
        return f"Order #{self.id} — {self.full_name}"


class OrderItem(models.Model):
    """Snapshot of each book in an order."""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    book = models.ForeignKey(Book, on_delete=models.SET_NULL, null=True)
    book_title = models.CharField(max_length=200)  # snapshot
    book_author = models.CharField(max_length=150)  # snapshot
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def get_subtotal(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.quantity}× {self.book_title}"


class UserProfile(models.Model):
    """Extended user profile linked 1:1 to Django auth User."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    avatar_url = models.URLField(blank=True)
    bio = models.TextField(blank=True, max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Profile — {self.user.username}"

    def get_display_name(self):
        return self.user.get_full_name() or self.user.username


class Wishlist(models.Model):
    """User's saved books for later."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist')
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'book')
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user.username} ♥ {self.book.title}"


class Review(models.Model):
    """User review on a book — one per user per book."""
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(default=5)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('book', 'user')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} → {self.book.title} ({self.rating}★)"
