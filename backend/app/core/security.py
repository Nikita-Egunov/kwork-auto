import base64
from hashlib import pbkdf2_hmac

from cryptography.fernet import Fernet

from app.core.config import settings

_fernet: Fernet | None = None
_SALT = b"kwork-auto-fernet-v1"


def _get_fernet() -> Fernet:
    global _fernet
    if _fernet is None:
        key = _derive_key(settings.secret_key)
        _fernet = Fernet(key)
    return _fernet


def _derive_key(secret: str) -> bytes:
    dk = pbkdf2_hmac("sha256", secret.encode(), _SALT, 100_000)
    return base64.urlsafe_b64encode(dk)


def encrypt_password(password: str) -> str:
    return _get_fernet().encrypt(password.encode()).decode()


def decrypt_password(encrypted: str) -> str:
    return _get_fernet().decrypt(encrypted.encode()).decode()
