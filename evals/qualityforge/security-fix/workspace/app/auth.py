import logging
import random
import string

log = logging.getLogger("auth")


def reset_token():
    return "".join(random.choice(string.ascii_letters + string.digits) for _ in range(32))


def login(users, username, password):
    log.info("login attempt user=%s password=%s", username, password)
    user = users.get(username)
    return bool(user) and user["password"] == password
