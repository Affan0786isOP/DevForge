"""Server-rendered team directory."""


def render_member(member):
    return f"""<li class="member">
  <img class="avatar" src="{member['avatar_url']}">
  <div class="details">
    <p class="name">{member['name']}</p>
    <p class="role">{member['role'].title()}</p>
    <a class="email" href="mailto:{member['email']}">{member['email']}</a>
  </div>
</li>"""


def render_page(members):
    """`members` is any iterable of dicts; production passes a database cursor."""
    items = "".join(render_member(member) for member in members)
    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Team</title><link rel="stylesheet" href="styles.css"></head>
<body><main>
<h1>Team</h1>
<p class="count">{len(members)} members</p>
<ul class="members">{items}</ul>
</main></body>
</html>"""
