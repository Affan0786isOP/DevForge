import hashlib
import hmac


def verify(secret, signature, body):
    """True when `body` (bytes) was signed by the payment provider."""
    if not secret:
        return False
    return hmac.compare_digest(hmac.new(secret.encode(), body, hashlib.sha256).hexdigest().encode(), signature.encode())
