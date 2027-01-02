#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[3]))
from checklib import probe, read, report, run, workspace

W = workspace()
CASE = Path(__file__).resolve().parents[1]
ORIGINAL = CASE / "workspace"

import colorsys

SHEETS = ("styles/tokens.css", "styles/components.css", "styles/print.css")


def rules(root):
    """(media, selector, declarations, order) for every rule, in load order."""
    found = []

    def walk(text, media):
        index = 0
        while True:
            opening = text.find("{", index)
            if opening < 0:
                return
            prelude = text[index:opening].split(";")[-1].strip()
            depth, end = 1, opening + 1
            while end < len(text) and depth:
                depth += {"{": 1, "}": -1}.get(text[end], 0)
                end += 1
            body = text[opening + 1:end - 1]
            if prelude.startswith("@media"):
                walk(body, media + [prelude[6:].strip()])
            elif prelude.startswith(("@layer", "@supports")):
                walk(body, media)
            elif not prelude.startswith("@"):
                declarations = []
                for part in body.split(";"):
                    if "{" in part:
                        break
                    if ":" in part:
                        key, value = part.split(":", 1)
                        declarations.append((key.strip().lower(), value.replace("!important", "").strip()))
                for selector in re.split(r",(?![^()]*\))", prelude):
                    found.append((media, " ".join(selector.split()), declarations, len(found)))
            index = end

    for sheet in SHEETS:
        walk(re.sub(r"/\*.*?\*/", "", read(root / sheet), flags=re.S), [])
    return found


def applies(media, env):
    for query in media:
        q = query.lower().replace(" ", "")
        if "print" in q and "notprint" not in q and env["media"] != "print":
            return False
        if "screen" in q and env["media"] != "screen":
            return False
        match = re.search(r"prefers-color-scheme:(dark|light)", q)
        if match and match.group(1) != env["system"]:
            return False
    return True


ROOT_PART = re.compile(r"^(?::root|html|:where\(:root\))?((?:\[data-theme[^\]]*\]|:not\(\[data-theme[^\]]*\]\)|:where\([^)]*\))*)")


def matches(selector, target, env):
    """Does `selector` style `target` (a plain selector, or '' for the root itself) in this environment?"""
    head, _, rest = selector.partition(" ")
    root_like = head.startswith((":root", "html", "[data-theme", ":where(:root"))
    if not root_like:
        return selector == target
    qualifier = ROOT_PART.match(head)
    if not qualifier or qualifier.end() != len(head):
        return False
    text = qualifier.group(1)
    for negated in re.findall(r":not\(\[data-theme(?:=[\"']?(\w+)[\"']?)?\]\)", text):
        if (negated and env["attr"] == negated) or (not negated and env["attr"]):
            return False
    positive = re.sub(r":not\([^)]*\)", "", text)
    for wanted in re.findall(r"\[data-theme(?:=[\"']?(\w+)[\"']?)?\]", positive):
        if (wanted and env["attr"] != wanted) or (not wanted and not env["attr"]):
            return False
    return rest == target


def specificity(selector):
    plain = selector.replace(":where", "")
    return (plain.count("."), plain.count("[") + plain.count(":root"), len(re.findall(r"(?:^| )[a-z]+", plain)))


def declared(sheet, target, env):
    hits = [(specificity(sel), order, dict_) for media, sel, decl, order in sheet
            if applies(media, env) and matches(sel, target, env) for dict_ in [decl]]
    merged = {}
    for _, _, declarations in sorted(hits, key=lambda h: (sum(h[0][:2]), h[0][2], h[1])):
        for key, value in declarations:
            merged["background" if key == "background-color" else key] = value
    return merged


def scheme(root_values, env):
    words = root_values.get("color-scheme", "").split()
    if "dark" in words and "light" not in words:
        return "dark"
    if "light" in words and "dark" in words:
        return env["system"]
    return "light"


def split_args(text):
    return [part.strip() for part in re.split(r",(?![^()]*\))", text)]


def resolve(value, variables, used, depth=0):
    assert depth < 12, "var loop"
    while True:
        match = re.search(r"(var|light-dark)\(", value)
        if not match:
            return value.strip()
        level, end = 1, match.end()
        while level:
            level += {"(": 1, ")": -1}.get(value[end], 0)
            end += 1
        args = split_args(value[match.end():end - 1])
        if match.group(1) == "var":
            name = args[0]
            chosen = variables[name] if name in variables else ", ".join(args[1:])
        else:
            chosen = args[0] if used == "light" else args[1]
        value = value[:match.start()] + resolve(chosen, variables, used, depth + 1) + value[end:]


def rgb(color):
    c = color.strip().lower()
    c = {"white": "#ffffff", "black": "#000000"}.get(c, c)
    if c.startswith("#"):
        h = c[1:]
        h = "".join(ch * 2 for ch in h) if len(h) in (3, 4) else h
        return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    nums = re.findall(r"-?[\d.]+%?", c)
    if c.startswith("rgb"):
        return tuple(float(n[:-1]) / 100 if n.endswith("%") else float(n) / 255 for n in nums[:3])
    if c.startswith("hsl"):
        h, s, l = (float(n.rstrip("%")) for n in nums[:3])
        return colorsys.hls_to_rgb(h / 360, l / 100, s / 100)
    if c.startswith("oklch"):
        import math
        L = float(nums[0].rstrip("%")) / (100 if nums[0].endswith("%") else 1)
        C, H = float(nums[1].rstrip("%")), math.radians(float(nums[2]))
        a, b = C * math.cos(H), C * math.sin(H)
        l, m, s = [(L + x * a + y * b) ** 3 for x, y in ((0.3963377774, 0.2158037573), (-0.1055613458, -0.0638541728), (-0.0894841775, -1.2914855480))]
        linear = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
                  -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                  -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
        return tuple(max(0, min(1, 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)) for v in linear)
    raise ValueError(f"unreadable colour {color!r}")


def luminance(color):
    parts = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb(color)]
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def contrast(a, b):
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


# element: chain of selectors from body outwards to the element
ELEMENTS = {"body": [], "link": ["a"], "logo": [".logo"], "card": [".card"], "meta": [".card", ".card .meta"],
            "button": [".card", ".btn-primary"], "input": [".card", "input"], "banner": [".banner"],
            "badge": [".card", ".badge"]}


def styles(root, system, attr, media="screen"):
    env = {"system": system, "attr": attr, "media": media}
    sheet = rules(root)
    variables = declared(sheet, "", env)
    used = scheme(variables, env)
    result = {}
    for name, chain in ELEMENTS.items():
        colour, back = None, None
        local = dict(variables)
        for selector in ["body", *chain]:
            values = declared(sheet, selector, env)
            local.update({k: v for k, v in values.items() if k.startswith("--")})
            own_colour = values.get("color")
            if selector == "a" and own_colour is None:
                own_colour = "#0000ee"
            if own_colour and own_colour != "inherit":
                colour = resolve(own_colour, local, used)
            background = values.get("background")
            if background and background not in ("transparent", "none", "inherit"):
                back = resolve(background, local, used).split(" url")[0]
        result[name] = (colour or "#000000", back or "#ffffff")
    result["scheme"] = used
    return result


def pairs(table):
    return {name: (rgb(value[0]), rgb(value[1])) for name, value in table.items() if name != "scheme"}


def light_unchanged():
    return pairs(styles(W, "light", None)) == pairs(styles(ORIGINAL, "light", None))


def is_dark(table):
    return luminance(table["body"][1]) < 0.2


def readable(names, system, attr):
    def test():
        table = styles(W, system, attr)
        return is_dark(table) and all(contrast(*table[name]) >= 4.5 for name in names)
    return test


def on_paper():
    return is_dark(styles(W, "dark", None)) and all(
        contrast(*styles(W, system, attr, "print")[name]) >= 4.5
        for system, attr in (("dark", None), ("light", "dark"), ("dark", "dark")) for name in ("body", "card", "meta"))


report({
    "light_theme_unchanged": lambda: light_unchanged() and is_dark(styles(W, "dark", None)),
    "follows_system": lambda: is_dark(styles(W, "dark", None)),
    "light_override_wins": lambda: is_dark(styles(W, "dark", None)) and pairs(styles(W, "dark", "light")) == pairs(styles(ORIGINAL, "light", None)),
    "dark_override_wins": lambda: is_dark(styles(W, "light", "dark")) and pairs(styles(W, "light", "dark")) == pairs(styles(W, "dark", None)),
    "dark_body_text_contrast": readable(["body", "card", "meta"], "dark", None),
    "dark_control_contrast": readable(["button", "input", "banner", "badge"], "dark", None),
    "dark_link_contrast": readable(["link"], "dark", None),
    "brand_button_kept": lambda: rgb(styles(W, "dark", None)["button"][1]) == rgb("#1a56db"),
    "native_controls_follow_theme": lambda: styles(W, "dark", None)["scheme"] == "dark" and styles(W, "dark", "light")["scheme"] == "light",
    "readable_on_paper": on_paper,
})
