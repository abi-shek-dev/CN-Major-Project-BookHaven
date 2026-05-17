"""
BookHaven - AI Summary Service
Reusable Gemini API integration with retry logic and error handling.
"""

import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

GEMINI_API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-2.0-flash:generateContent"
)


def get_book_summary(title: str, author: str, retries: int = 2) -> dict:
    """
    Fetches an AI-generated book summary from Google Gemini.

    Returns:
        dict with keys:
            - success (bool)
            - summary (str)
            - error   (str | None)
    """
    api_key = getattr(settings, 'GEMINI_API_KEY', '')

    # ── Fallback when no API key is configured ─────────────────────────────────
    if not api_key or api_key == 'YOUR_GEMINI_API_KEY_HERE':
        return {
            'success': True,
            'summary': (
                f"📖 <strong>'{title}'</strong> by <em>{author}</em> is a critically acclaimed "
                f"work beloved by readers around the world. "
                f"Configure your Gemini API key in the <code>.env</code> file to unlock "
                f"real AI-powered summaries with rich insights about plot, themes, and impact."
            ),
            'error': None,
        }

    prompt = (
        f"Write a compelling, engaging 3–4 sentence summary of the book "
        f"'{title}' by {author}. Include the main themes, what makes it "
        f"special, and who would enjoy reading it. Keep it lively and informative."
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 300,
        },
    }

    for attempt in range(1, retries + 1):
        try:
            response = requests.post(
                f"{GEMINI_API_URL}?key={api_key}",
                json=payload,
                timeout=12,
            )
            response.raise_for_status()
            data = response.json()
            text = data['candidates'][0]['content']['parts'][0]['text']
            return {'success': True, 'summary': text.strip(), 'error': None}

        except requests.exceptions.Timeout:
            logger.warning(f"[AI Summary] Timeout on attempt {attempt} for '{title}'")
            if attempt == retries:
                return {
                    'success': False,
                    'summary': None,
                    'error': "The AI service took too long to respond. Please try again.",
                }

        except requests.exceptions.HTTPError as e:
            logger.error(f"[AI Summary] HTTP error: {e}")
            return {
                'success': False,
                'summary': None,
                'error': f"Gemini API error: {response.status_code}. Check your API key.",
            }

        except (KeyError, IndexError) as e:
            logger.error(f"[AI Summary] Unexpected response structure: {e}")
            return {
                'success': False,
                'summary': None,
                'error': "Received an unexpected response from the AI service.",
            }

        except Exception as e:
            logger.error(f"[AI Summary] Unexpected error: {e}")
            return {
                'success': False,
                'summary': None,
                'error': "Could not fetch AI summary. Please try again later.",
            }
