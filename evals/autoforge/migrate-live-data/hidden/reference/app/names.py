def split_name(name):
    words = name.split()
    return (words[0] if words else ""), " ".join(words[1:])


def full_name(user):
    return f"{user.get('given_name', '')} {user.get('family_name', '')}".strip()
