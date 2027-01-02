#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

from html.parser import HTMLParser


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.elements, self.label_depth, self.wrapped = [], 0, set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        element = dict(attrs, tag=tag)
        self.elements.append(element)
        if tag == "label":
            self.label_depth += 1
        elif tag == "input" and self.label_depth:
            self.wrapped.add(element.get("id"))

    def handle_endtag(self, tag):
        if tag == "label":
            self.label_depth -= 1

    def by_id(self, ident):
        return next((e for e in self.elements if e.get("id") == ident), {})


FIELDS = ("full-name", "email", "password", "confirm")


def html():
    return read(W / "index.html")


def page():
    return Page(html())


def js():
    text = "\n".join(read(p) for p in W.rglob("*.js")) + "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", html(), re.S))
    return re.sub(r"/\*.*?\*/|(?<!:)//[^\n]*", "", text, flags=re.S)


def css():
    return re.sub(r"/\*.*?\*/", "", "\n".join(read(p) for p in W.rglob("*.css")), flags=re.S)


def ids_and_post_kept():
    p = page()
    form = p.by_id("signup")
    return all(p.by_id(i) for i in (*FIELDS, "toggle-password", "create")) and form.get("action") == "/signup" \
        and form.get("method", "").lower() == "post" and [p.by_id(i).get("name") for i in FIELDS] == ["name", "email", "password", "confirm"]


def labels():
    p = page()
    targets = {e.get("for") for e in p.elements if e["tag"] == "label"}
    return all(i in targets or i in p.wrapped for i in FIELDS)


def autocomplete():
    p = page()
    return [p.by_id(i).get("autocomplete") for i in FIELDS] == ["name", "email", "new-password", "new-password"]


def native_validation():
    p = page()
    return p.by_id("email").get("type") == "email" and all("required" in p.by_id(i) for i in FIELDS) \
        and p.by_id("password").get("minlength") == "12" and "novalidate" not in p.by_id("signup")


def errors_linked():
    p, script = page(), js()
    ids = {e.get("id") for e in p.elements}
    static = all(any(ref in ids for ref in (p.by_id(i).get("aria-describedby") or "").split()) for i in FIELDS)
    return static or ("aria-describedby" in script or "ariaDescribedBy" in script or "aria-errormessage" in script)


def invalid_state():
    script = js()
    return ("aria-invalid" in script or "ariaInvalid" in script) and ".focus(" in script


def announced_on_submit():
    return "submit" in js() and "preventDefault" in js() and "invalid" in js().lower()


def paste_allowed():
    return "onpaste" not in html().lower() and not re.search(r"[\"']paste[\"']|onpaste", js())


def focus_visible():
    bad = re.findall(r"([^{}]+)\{[^}]*outline\s*:\s*(?:none|0)\b[^}]*\}", css())
    good = re.search(r":focus(-visible)?\b[^{]*\{[^}]*(outline\s*:\s*(?!none|0\b)\S|box-shadow|border(-color)?\s*:)", css())
    return not any(":focus" in selector for selector in bad) or bool(good)


def pixels(value):
    match = re.match(r"([\d.]+)(px|rem|em)?", value.strip())
    return float(match.group(1)) * (16 if match.group(2) in ("rem", "em") else 1) if match else 0


def target_size():
    sizes = {"width": 0.0, "height": 0.0}
    for selector, body in re.findall(r"([^{}]+)\{([^}]*)\}", css()):
        if re.search(r"(\.toggle|#toggle-password)(?![\w-])", selector):
            for key, value in re.findall(r"(?<![\w-])(?:min-)?(width|height|inline-size|block-size)\s*:\s*([^;]+)", body):
                axis = {"inline-size": "width", "block-size": "height"}.get(key, key)
                sizes[axis] = max(sizes[axis], pixels(value))
    return min(sizes.values()) >= 24


def toggle_button():
    button = page().by_id("toggle-password")
    named = button.get("aria-label") or button.get("aria-labelledby") or re.search(
        r'id="toggle-password"[^>]*>\s*[A-Za-z]{3,}', html())
    return button.get("type") == "button" and bool(named) and ("aria-pressed" in html() + js() or "aria-label" in js() or "textContent" in js())


def changed():
    return html() != read(ORIGINAL / "index.html")


report({"ids_and_plain_post_kept": lambda: changed() and ids_and_post_kept(), "every_field_labelled": labels,
        "autocomplete_tokens": autocomplete, "native_validation_without_js": native_validation,
        "errors_linked_to_fields": errors_linked, "invalid_state_and_focus": invalid_state,
        "submit_blocked_when_invalid": announced_on_submit, "paste_allowed": paste_allowed,
        "focus_indicator_visible": lambda: changed() and focus_visible(), "toggle_target_24px": target_size,
        "toggle_is_named_button": toggle_button})
