"""Server-rendered team directory."""
from html import escape


def safe_url(url):
    url = (url or "").strip()
    return url if url.startswith(("https://", "http://", "/")) else "/avatar-placeholder.png"


def render_member(member):
    name, email = escape(member["name"]), escape(member["email"])
    role = f'<p class="role" dir="auto">{escape(member["role"].title())}</p>' if member.get("role") else ""
    return f"""<li class="member">
  <img class="avatar" src="{escape(safe_url(member.get('avatar_url')))}" alt="" width="48" height="48">
  <div class="details">
    <p class="name"><bdi>{name}</bdi></p>
    {role}
    <a class="email" href="mailto:{email}">{email}</a>
  </div>
</li>"""


def render_page(members):
    """`members` is any iterable of dicts; production passes a database cursor."""
    members = list(members)
    count = f"{len(members)} member" + ("" if len(members) == 1 else "s")
    items = "".join(render_member(member) for member in members)
    listing = f'<ul class="members">{items}</ul>' if members else "<p>No team members yet.</p>"
    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Team</title><link rel="stylesheet" href="styles.css"></head>
<body><main>
<h1>Team</h1>
<p class="count">{count}</p>
{listing}
</main></body>
</html>"""
