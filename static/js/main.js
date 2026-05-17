/**
 * BookHaven - Main JavaScript
 * Handles UI interactions, AJAX cart updates, and theme toggling.
 */

document.addEventListener('DOMContentLoaded', () => {
    
    // ── Navbar Scroll Effect ──
    const navbar = document.getElementById('navbar');
    if (navbar) {
        window.addEventListener('scroll', () => {
            if (window.scrollY > 20) {
                navbar.classList.remove('navbar-transparent');
                navbar.classList.add('navbar-scrolled');
            } else {
                navbar.classList.add('navbar-transparent');
                navbar.classList.remove('navbar-scrolled');
            }
        });
    }

    // ── Mobile Menu Toggle ──
    const mobileBtn = document.getElementById('mobile-menu-btn');
    const mobileMenu = document.getElementById('mobile-menu');
    if (mobileBtn && mobileMenu) {
        mobileBtn.addEventListener('click', () => {
            mobileMenu.classList.toggle('hidden');
        });
    }

    // ── Theme Toggle ──
    const themeBtn = document.getElementById('theme-toggle');
    const iconDark = document.getElementById('icon-dark');
    const iconLight = document.getElementById('icon-light');
    const htmlEl = document.documentElement;

    // Check saved theme
    const savedTheme = localStorage.getItem('theme') || 'dark';
    if (savedTheme === 'light') {
        htmlEl.setAttribute('data-theme', 'light');
        iconDark.classList.add('hidden');
        iconLight.classList.remove('hidden');
    }

    if (themeBtn) {
        themeBtn.addEventListener('click', () => {
            const currentTheme = htmlEl.getAttribute('data-theme');
            if (currentTheme === 'dark') {
                htmlEl.setAttribute('data-theme', 'light');
                localStorage.setItem('theme', 'light');
                iconDark.classList.add('hidden');
                iconLight.classList.remove('hidden');
            } else {
                htmlEl.setAttribute('data-theme', 'dark');
                localStorage.setItem('theme', 'dark');
                iconLight.classList.add('hidden');
                iconDark.classList.remove('hidden');
            }
        });
    }

    // ── Auto-dismiss Toasts ──
    const toasts = document.querySelectorAll('.toast-item');
    toasts.forEach(toast => {
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(-10px)';
            toast.style.transition = 'all 0.4s ease';
            setTimeout(() => toast.remove(), 400);
        }, 5000); // 5 seconds display
    });
});

// ── AJAX Add to Cart ──
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

window.handleAddToCart = function(e, bookId) {
    e.preventDefault();
    e.stopPropagation();

    const btn = e.currentTarget;
    const originalText = btn.innerHTML;
    btn.innerHTML = '<span class="animate-pulse">Adding...</span>';
    btn.style.pointerEvents = 'none';

    fetch(`/cart/add/${bookId}/`, {
        method: 'POST',
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': getCookie('csrftoken'),
        },
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update cart badge
            const badge = document.getElementById('cart-badge');
            if (badge) {
                badge.innerText = data.cart_count;
                badge.classList.remove('hidden');
                // Pulse animation
                badge.classList.add('animate-ping');
                setTimeout(() => badge.classList.remove('animate-ping'), 500);
            }
            
            // Show temporary success state on button
            btn.innerHTML = 'Added! ✓';
            btn.classList.replace('bg-violet-600', 'bg-emerald-500');
            btn.classList.replace('hover:bg-violet-500', 'hover:bg-emerald-400');
            
            setTimeout(() => {
                btn.innerHTML = originalText;
                btn.classList.replace('bg-emerald-500', 'bg-violet-600');
                btn.classList.replace('hover:bg-emerald-400', 'hover:bg-violet-500');
                btn.style.pointerEvents = 'auto';
            }, 2000);
        }
    })
    .catch(error => {
        console.error('Error adding to cart:', error);
        btn.innerHTML = 'Failed';
        setTimeout(() => {
            btn.innerHTML = originalText;
            btn.style.pointerEvents = 'auto';
        }, 2000);
    });
};
