# auth/services/google.py
import secrets
from typing import Mapping, Any

import requests
from django.conf import settings
from django.core.cache import cache

from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from urllib.parse import urlencode

from modules.auths.exceptions import OAuthStateValidationError


class GoogleOAuthService:
    def __init__(self):
        self.base_url = settings.GOOGLE_AUTH_URL
        self.token_url = settings.GOOGLE_TOKEN_URL


    def get_auth_url(self):
        state = secrets.token_urlsafe(16)
        cache.set(f"{settings.OAUTH_STATE_CACHE_KEY_PREFIX}{state}", True, timeout=settings.OAUTH_STATE_TTL_SECONDS)
        params = {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
        }
        return f"{self.base_url}?{urlencode(params)}"


    def exchange_code_for_tokens(self, code: str) -> dict:
        data = {
            "code": code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        }

        response = requests.post(self.token_url, data=data)
        response.raise_for_status()

        return response.json()

    @staticmethod
    def verify_id_token(id_token_str: str) -> Mapping[str, Any]:
        return id_token.verify_oauth2_token(
            id_token_str,
            google_requests.Request(),
            settings.GOOGLE_CLIENT_ID
        )

    @staticmethod
    def check_state(state: str | None):
        if not state:
            raise OAuthStateValidationError("Не предоставлен state")

        state_cache_key = f"{settings.OAUTH_STATE_CACHE_KEY_PREFIX}{state}"
        if not cache.get(state_cache_key):
            raise OAuthStateValidationError("Не валидный state")
        cache.delete(state_cache_key)
