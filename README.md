# 📚 BookHaven — Modern AI-Powered Online Book Store

BookHaven is a full-stack, production-ready Django application reimagined with a modern, glassmorphism-inspired UI, robust architecture, and AI-powered book summaries via Google Gemini.

## 🌟 Key Features
- **Modern UI/UX**: Built with Tailwind CSS, featuring glassmorphism cards, animated gradients, and dark/light mode support.
- **AI-Powered Summaries**: Instantly generate beautiful book summaries using Google Gemini 2.0.
- **AJAX Cart System**: Add to cart without page reloads.
- **Robust Authentication**: Custom user profiles, unified login/signup, and order history tracking.
- **Advanced Filtering**: Sort and filter by bestsellers, new arrivals, audiobooks, and categories.
- **Professional Admin Dashboard**: Customized Django admin with cover previews, inline editors, and color-coded status badges.
- **Wishlist & Reviews**: Save books for later and leave community reviews with an interactive 5-star rating system.

---

## 📂 Project Architecture

The project has been refactored from a flat structure into a scalable Django application:

```text
CN-Major-Project-3/
├── bookstore/             # Core project configuration
│   ├── settings.py        # Environment-aware settings
│   ├── urls.py            # Root URL routing
│   └── wsgi.py / asgi.py
│
├── store/                 # Main application logic
│   ├── models.py          # Highly relational schema
│   ├── views.py           # Clean, modular controllers
│   ├── urls.py            # App-level routing
│   ├── admin.py           # Enhanced admin configurations
│   ├── context_processors.py # Global template variables
│   └── services/          # External API integrations
│       └── ai_service.py  # Gemini API integration with retry logic
│
├── templates/             # UI Layer
│   ├── base.html          # Master layout with navbar & footer
│   └── store/
│       ├── components/    # Reusable UI fragments (e.g., book_card.html)
│       └── *.html         # Page templates
│
├── static/                # Assets
│   ├── css/main.css       # Custom scrollbars & animations
│   └── js/main.js         # AJAX logic & DOM interactions
│
└── media/                 # User-uploaded book covers
```

---

## 🚀 How to Run the Code

1. **Quick Start Setup**:
   You can run the provided PowerShell script to create the virtual environment and install dependencies:
   ```powershell
   .\build_env.ps1
   ```
   *(Alternatively, manually create the venv and run `pip install -r requirements.txt`)*

2. **Activate Virtual Environment**:
   ```powershell
   .\venv\Scripts\activate
   ```

3. **Start the Development Server**:
   ```powershell
   python manage.py runserver
   ```
   - **Storefront**: `http://127.0.0.1:8000`
   - **Admin Dashboard**: `http://127.0.0.1:8000/admin` (Credentials: `admin` / `admin123`)

*Note: The Gemini API key has already been integrated, and the database has been fully patched and synced.*

---

## 🛠️ Important Improvements Made

1. **Architecture Migration**: Transitioned from a single-folder mess to a structured Django project with decoupled `bookstore` config and `store` app.
2. **UI Complete Overhaul**: Dropped the outdated basic HTML for a stunning, responsive Tailwind CSS interface (SaaS/Vercel inspired).
3. **AI Stability**: The Gemini API call was moved to a dedicated service layer (`ai_service.py`) with retry logic, error handling, and a fallback for missing API keys.
4. **Performance**: 
   - Moved cart count queries to a global context processor.
   - Converted the "Add to Cart" function to an asynchronous AJAX call.
   - Applied `select_related` in views to optimize database queries.
5. **Admin Experience**: Rebuilt the Django admin with image previews, inline order/cart items, and custom status badges.

---

## 🔮 Future Upgrade Recommendations

- **Payment Gateway**: Integrate Stripe or Razorpay to replace the dummy checkout system.
- **Search Optimization**: Implement PostgreSQL Full-Text Search or Elasticsearch for complex querying.
- **Caching**: Use Redis to cache the AI summaries and homepage querysets to reduce database and API load.
- **Celery / Background Tasks**: Move newsletter dispatching and AI generation to background workers for faster response times.
