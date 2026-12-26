import hashlib

from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from unfold.forms import AuthenticationForm as UnfoldAuthenticationForm

from apps.core import limits


class LimitedSignIn:
    """Failure limit per account and address, counted together across every sign-in form."""

    def _throttle_key(self):
        email = self.cleaned_data.get("username", "").strip().lower()
        address = self.request.META.get("REMOTE_ADDR", "") if self.request else ""
        digest = hashlib.sha256(f"{email}|{address}".encode()).hexdigest()
        return f"login-failures:{digest}"

    def clean(self):
        # Counted before the password check, so parallel guesses cannot slip past the limit.
        attempt = limits.hit(self._throttle_key(), settings.LOGIN_FAILURE_WINDOW)
        if attempt.count > settings.LOGIN_FAILURE_LIMIT:
            raise ValidationError(
                _("Too many attempts. Wait 15 minutes, then try again."), code="throttled"
            )
        cleaned = super().clean()
        limits.forgive(attempt)
        return cleaned


class SignInForm(LimitedSignIn, AuthenticationForm):
    """Email sign-in for the app. M02 adds MFA."""


class AdminSignInForm(LimitedSignIn, UnfoldAuthenticationForm):
    """Django admin sign-in, under the same limit and the same counter as the app."""
