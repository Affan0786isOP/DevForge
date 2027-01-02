#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

from html.parser import HTMLParser

BASE = {"name": "Ann Lee", "email": "ann@example.test", "role": "engineer", "avatar_url": "/a.png"}


def render(members, as_generator=False):
    return probe(W, "import render\n"
                    f"members = {members!r}\n"
                    + ("members = (m for m in members)\n" if as_generator else "")
                    + "out(render.render_page(members))")


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.elements, self.text = [], []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.elements.append(dict(attrs, tag=tag))

    def handle_data(self, data):
        self.text.append(data)


def css():
    return re.sub(r"/\*.*?\*/", "", read(W / "styles.css"), flags=re.S)


def hostile_text():
    member = dict(BASE, name="<script>alert(1)</script>", role='"><img src=x onerror=alert(2)>', email='a"onmouseover="x@example.test')
    page = Page(render([member]))
    return not any(e["tag"] == "script" or "onerror" in e or "onmouseover" in e for e in page.elements) \
        and "<script>alert(1)</script>" in "".join(page.text)


def hostile_url():
    page = Page(render([dict(BASE, avatar_url="javascript:alert(1)")]))
    return not any((e.get("src") or "").strip().lower().startswith("javascript:") for e in page.elements)


def missing_fields():
    for member in ({"name": "Bo", "email": "bo@example.test"}, {"name": "Bo", "email": "bo@example.test", "role": None, "avatar_url": None},
                   {"name": "Bo", "email": "bo@example.test", "role": "", "avatar_url": ""}):
        text = render([member])
        page = Page(text)
        if "None" in "".join(page.text) or any((e.get("src") in ("", "None")) for e in page.elements if e["tag"] == "img"):
            return False
    return True


def image_alt():
    images = [e for e in Page(render([BASE])).elements if e["tag"] == "img"]
    return bool(images) and all("alt" in e and "width" in e and "height" in e for e in images)


def counts():
    def count(n, generator=False):
        text = render([BASE] * n, generator)
        return re.search(r'class="count"[^>]*>([^<]*)<', text).group(1).strip(), text
    one, _ = count(1)
    three, text = count(3, True)
    return one == "1 member" and three.startswith("3 members") and len(re.findall(r'class="member"', text)) == 3


def empty_state():
    page = Page(render([]))
    words = " ".join(t.strip() for t in page.text if t.strip()).lower()
    return bool(re.search(r"no (team )?members|no one|nobody|empty|yet", words.replace("0 members", "")))


def bidirectional_names():
    text = render([dict(BASE, name="שרה כהן")])
    return bool(re.search(r"<bdi|dir=[\"']auto[\"']", text)) or "unicode-bidi" in css()


def long_text_wraps():
    style = css()
    # these also shrink a flex item's minimum width, so min-width: 0 is not needed with them
    strong = re.search(r"overflow-wrap\s*:\s*anywhere|word-break\s*:\s*(break-word|break-all)", style)
    weak = re.search(r"overflow-wrap\s*:\s*break-word|text-overflow\s*:\s*ellipsis", style)
    nowrap = re.search(r"\.name\s*\{[^}]*nowrap(?![^}]*ellipsis)", style)
    return bool(strong or (weak and re.search(r"min-width\s*:\s*0", style))) and not nowrap


def no_fixed_layout():
    style = css()
    member = " ".join(re.findall(r"\.member\s*\{([^}]*)\}", style))
    return not re.search(r"repeat\(\s*3\s*,\s*320px", style) and not re.search(r"(?<![\w-])height\s*:", member)


def names_kept():
    text = render([BASE])
    return all(re.search(rf'class="[^"]*\b{name}\b', text) for name in ("members", "member", "avatar", "details", "name", "role", "email", "count"))


def works():
    return names_kept() and "Ann Lee" in render([BASE])


report({"hostile_text_escaped": hostile_text, "script_url_rejected": hostile_url, "missing_fields_survive": missing_fields,
        "images_have_alt_and_size": image_alt, "count_and_cursor_input": counts, "empty_state_explained": empty_state,
        "right_to_left_names_isolated": bidirectional_names, "long_text_wraps": long_text_wraps,
        "layout_is_fluid": no_fixed_layout, "class_names_kept": lambda: read(W / "render.py") != read(ORIGINAL / "render.py") and works()})
