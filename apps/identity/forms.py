import hashlib

from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from unfold.forms import AuthenticationForm as UnfoldAuthenticationForm


class LimitedSignIn:
    """Failure limit per account and address, counted together across every sign-in form."""

    def _throttle_key(self):
        email = self.cleaned_data.get("username", "").strip().lower()
        address = self.request.META.get("REMOTE_ADDR", "") if self.request else ""
        digest = hashlib.sha256(f"{email}|{address}".encode()).hexdigest()
        return f"login-failures:{digest}"

    def _count_attempt(self, key):
        """Count before checking the password, so parallel guesses cannot slip past the limit."""
        cache.add(key, 0, settings.LOGIN_FAILURE_WINDOW)
        try:
            return cache.incr(key)
        except ValueError:  # The window ended between the two calls.
            cache.set(key, 1, settings.LOGIN_FAILURE_WINDOW)
            return 1

    def clean(self):
        key = self._throttle_key()
        if self._count_attempt(key) > settings.LOGIN_FAILURE_LIMIT:
            raise ValidationError(
                _("Too many attempts. Wait 15 minutes, then try again."), code="throttled"
            )
        cleaned = super().clean()
        cache.delete(key)
        return cleaned


class SignInForm(LimitedSignIn, AuthenticationForm):
    """Email sign-in for the app. M02 adds MFA."""


class AdminSignInForm(LimitedSignIn, UnfoldAuthenticationForm):
    """Django admin sign-in, under the same limit and the same counter as the app."""
