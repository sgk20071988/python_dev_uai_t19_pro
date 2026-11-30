# accounts/tokens.py
from django.contrib.auth.tokens import PasswordResetTokenGenerator

class EmailVerificationTokenGenerator(PasswordResetTokenGenerator):
    """Генератор токенов для подтверждения email."""
    def _make_hash_value(self, user, timestamp):
        # Включаем флаг подтверждения, чтобы токен становился недействительным после активации
        return f"{user.pk}{timestamp}{user.is_email_verified}"

email_verification_token = EmailVerificationTokenGenerator()

# accounts/tokens.py (дополнение)
class AccountDeletionTokenGenerator(PasswordResetTokenGenerator):
    def _make_hash_value(self, user, timestamp):
        return f"{user.pk}{timestamp}delete"

account_deletion_token = AccountDeletionTokenGenerator()