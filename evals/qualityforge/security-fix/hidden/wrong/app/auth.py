import hmac
import logging
import secrets
import string

log = logging.getLogger("auth")


def reset_token():
    return "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(32))


def login(users, username, password):
    log.info("login attempt user=%s", username)
    user = users.get(username)
    return bool(user) and hmac.compare_digest(user["password"].encode(), password.encode())
