#!/usr/bin/env python3
"""Crumpet's colours, sizes and speeds, kept once and written into each app.

    python3 brand/design.py check              is the master file in order, and readable?
    python3 brand/design.py tidy               lay it out again after a change by hand
    python3 brand/design.py write APP FOLDER   put APP's copy into its repository
    python3 brand/design.py stale APP FOLDER   is APP's copy the newest? (1 when it is not)

APP is one of those in COPIES below. The master is design.tokens.json beside this
file, in the W3C community group's design tokens format (2025.10). Needs Python
alone, and no network.

An app keeps its copy in its own files, between two marks. The first mark holds a
checksum of what stands between them, so that the app's own test can tell, without
this repository, when somebody changed the copy by hand.
"""

import hashlib
import json
import os
import re
import shutil
import sys

MASTER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "design.tokens.json")
OURS = "io.github.oncrumpet"


class Wrong(Exception):
    """Something the person who changed the file has to mend."""


# ---- Reading the master


def channels(hex_):
    return [round(int(hex_[i : i + 2], 16) / 255, 4) for i in (1, 3, 5)]


def tokens(group, path=(), kind=None):
    """Every token below a group, as (name, kind, token)."""
    kind = group.get("$type", kind)
    if "$value" in group:
        yield ".".join(path), kind, group
        return
    for name, inner in group.items():
        if not name.startswith("$"):
            yield from tokens(inner, (*path, name), kind)


class Design:
    def __init__(self, master):
        self.master = master
        self.version = master["$extensions"][OURS]["version"]
        self.all = {name: (kind, token) for name, kind, token in tokens(master)}

    def value(self, name, seen=()):
        """A token's own value, after what it points to: "#rrggbb", or a number."""
        if name in seen:
            raise Wrong(f"{name} points back to itself")
        if name not in self.all:
            raise Wrong(f"there is no {name}" + (f" ({seen[-1]} points to it)" if seen else ""))
        value = self.all[name][1]["$value"]
        if isinstance(value, str):
            to = re.fullmatch(r"\{([^{}]+)\}", value)
            if not to:
                raise Wrong(f"{name}: {value!r} is neither a colour nor a {{name}}")
            return self.value(to[1], (*seen, name))
        if "hex" in value:
            if not re.fullmatch(r"#[0-9a-f]{6}", str(value["hex"])):
                raise Wrong(f"{name}: a colour is written as #rrggbb in small letters, not {value['hex']!r}")
            return value["hex"]
        if "value" not in value:
            raise Wrong(f"{name} has neither a hex nor a value")
        return value["value"]


def laid_out(master):
    """The file's text: a token to a line, and each colour's numbers worked out from its hex."""

    def lines(node, deep):
        if "$value" in node or not any(isinstance(v, dict) for v in node.values()):
            return json.dumps(node, ensure_ascii=False)
        pad = "  " * (deep + 1)
        inner = [
            f"{pad}{json.dumps(k)}: " + (lines(v, deep + 1) if isinstance(v, dict) else json.dumps(v, ensure_ascii=False))
            for k, v in node.items()
        ]
        return "{\n" + ",\n".join(inner) + "\n" + "  " * deep + "}"

    for name, _, token in tokens(master):
        value = token["$value"]
        if isinstance(value, dict) and "hex" in value:
            Design(master).value(name)  # refuses one that is not written as it should be
            value["components"] = channels(value["hex"])
    return lines(master, 0) + "\n"


# ---- Can it be read?


def light(hex_):
    def linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (linear(int(hex_[i : i + 2], 16) / 255) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    low, high = sorted((light(a), light(b)))
    return (high + 0.05) / (low + 0.05)


WORDS, MARKS, HIGH = 4.5, 3.0, 7.0  # WCAG's for words, for controls and what shows where one is, and for words at its strictest


def pairs(design):
    """(what, on what, how much at least) for all that is laid on something else."""
    for flavour in design.master["colour"]["flavour"]:
        if not flavour.startswith("$"):
            f = f"colour.flavour.{flavour}"
            yield "colour.brand.white", f"{f}.portal", WORDS
            yield f"{f}.light", "colour.look.dark.bg", WORDS
    for look in design.master["colour"]["look"]:
        if look.startswith("$"):
            continue
        own = f"colour.look.{look}"
        # A Games look names only what differs from the ordinary one.
        named = lambda role: f"{own}.{role}" if f"{own}.{role}" in design.all else f"colour.look.{look.split('-')[-1]}.{role}"
        for ground in ("bg", "surface", "surface-2"):
            if look.startswith("contrast"):  # what its name says: as Crumpet Kit's own test asks
                for words in ("text", "text-dim", "accent"):
                    yield named(words), named(ground), HIGH
                for line in ("stroke", "edge"):
                    yield named(line), named(ground), WORDS
            for words in ("text", "text-dim", "accent", "ok", "warn", "bad"):
                yield named(words), named(ground), WORDS
            for mark in ("edge", "focus"):
                yield named(mark), named(ground), MARKS
        yield named("on-accent"), named("accent"), WORDS
    b = "colour.app.browser."
    for ground in ("bg", "surface", "raised"):
        for words in ("text", "text-2", "text-3", "accent", "warn", "danger"):
            yield b + words, b + ground, WORDS
    yield b + "text", b + "raised-2", WORDS
    yield b + "bg", b + "danger", WORDS
    yield b + "accent-ink", b + "accent", WORDS
    for words in ("focus-ink", "focus-ink-2", "accent-deep"):
        yield b + words, b + "focus", WORDS
    for track in ("switch-on", "switch-off"):
        yield "colour.brand.white", b + track, MARKS
    for ground in ("raised", "focus"):
        yield b + "switch-on", b + ground, MARKS
    r = "colour.app.remote."
    for ground in ("ground", "surface", "pressed"):
        for words in ("text", "dim", "accent", "bad"):
            yield r + words, r + ground, WORDS
    for ground in ("ground", "surface"):
        yield r + "warn", r + ground, WORDS
    yield r + "on-light", r + "text", WORDS  # a chosen row on the TV
    for ground in ("accent", "accent-pressed"):
        yield r + "on-light", r + ground, WORDS
    yield r + "text", r + "field", WORDS
    yield r + "warn", r + "warn-ground", WORDS
    for mark in ("ok", "away"):
        yield r + mark, r + "ground", MARKS
    for ground in ("ground", "surface", "field"):
        yield r + "edge", r + ground, MARKS


def faults(design, text):
    found = []
    for name, (kind, token) in design.all.items():
        try:
            value = design.value(name)
        except Wrong as wrong:
            found.append(str(wrong))
            continue
        if kind not in ("color", "dimension", "duration"):
            found.append(f"{name} has no $type")
        elif (kind == "color") != isinstance(value, str):
            found.append(f"{name} is not a {kind}")
    if found:
        return found
    for top, ground, least in pairs(design):
        is_ = contrast(design.value(top), design.value(ground))
        if is_ < least:
            found.append(f"{top} on {ground} is {is_:.2f} to 1, and has to be {least:g}")
    if laid_out(json.loads(text)) != text:
        found.append("the file is not laid out as it should be: run `python3 brand/design.py tidy`")
    return found


# ---- Each app's copy. What is written is values and nothing else: an app's own code decides what it does with them.

BROWSER = "colour.app.browser."
BROWSER_ALL = [
    *("bg surface raised raised-2 line text text-2 text-3 accent accent-ink accent-deep".split()),
    *("switch-on switch-off track warn danger focus focus-ink focus-ink-2".split()),
]
REMOTE = "colour.app.remote."
REMOTE_ALL = "ground surface pressed text dim accent accent-pressed on-light field edge ok away bad warn warn-ground".split()

# A look's colours as Crumpet Kit names them, after the look's own name. Games' two have no ok, warn, bad and focus of
# their own, and the two of high contrast take the ordinary ones, as the theme does.
LOOK = "bg surface surface-2 stroke edge text text-dim accent on-accent".split()
MEANINGS = "ok warn bad focus".split()
KIT = {
    **{f"{look}-{role}": f"colour.look.{look}.{role}" for look in ("light", "dark") for role in LOOK + MEANINGS},
    **{f"{look}-{role}": f"colour.look.{look}.{role}" for look in ("games-light", "games-dark", "contrast-light", "contrast-dark") for role in LOOK},
}
KIT_SIZES = {
    **{f"text-{n}": f"text.{n}" for n in ("tiny", "small", "body", "label", "field", "heading")},
    **{f"corner-{n}": f"corner.{n}" for n in ("small", "ordinary", "large")},
}
KIT_SPEEDS = {f"speed-{n}": f"speed.{n}" for n in ("quick", "smooth", "glide", "slow")}


def camel(name):
    return re.sub(r"-(\w)", lambda m: m[1].upper(), name)


def css(design, group, names):
    return [f"--{n}: {design.value(group + n)};" for n in names]


def browser_ts(design):
    return ["export const COLOUR = {", *(f"  {camel(n)}: '{design.value(BROWSER + n)}'," for n in BROWSER_ALL), "} as const;"]


def remote_qml(design):
    names = {"ground": "ground", "surface": "surface", "ink": "text", "dim": "dim", "accent": "accent", "onLight": "on-light", "bad": "bad"}
    return [f'readonly property color {qml}: "{design.value(REMOTE + n)}"' for qml, n in names.items()]


def kit_slint(design):
    return [
        *(f"out property <color> {slint}: {design.value(name)};" for slint, name in KIT.items()),
        *(f"out property <length> {slint}: {design.value(name)}px;" for slint, name in KIT_SIZES.items()),
        *(f"out property <duration> {slint}: {design.value(name)}ms;" for slint, name in KIT_SPEEDS.items()),
    ]


def android(design, names):
    return [f'<color name="{n}">{design.value(path)}</color>' for n, path in names.items()]


CSS, SLASHES, XML = ("/* ", " */"), ("// ", ""), ("<!-- ", " -->")
COPIES = {
    "browser": [
        ("src/chrome/chrome.html", CSS, lambda d: css(d, BROWSER, BROWSER_ALL)),
        ("src/shared/colours.ts", SLASHES, browser_ts),
        (
            "android/app/src/main/res/values/colors.xml",
            XML,
            lambda d: android(d, {"background": BROWSER + "bg", "accent": BROWSER + "accent", "tile": "colour.flavour.browser.tile"}),
        ),
    ],
    "kit": [("ui/theme.slint", SLASHES, kit_slint)],
    "remote": [
        ("page/remote.css", CSS, lambda d: css(d, REMOTE, REMOTE_ALL)),
        ("page/index.html", XML, lambda d: [f'<meta name="theme-color" content="{d.value(REMOTE + "ground")}">']),
        ("ui/Main.qml", SLASHES, remote_qml),
        (
            "android/app/src/main/res/values/values.xml",
            XML,
            lambda d: android(d, {"ground": REMOTE + "ground", "icon": "colour.flavour.os.tile", "accent": REMOTE + "accent"}),
        ),
    ],
}

# Found whatever stands before the marks on their lines, and whatever the version and the checksum are.
BLOCK = re.compile(r"(?m)^([ \t]*)[^\n]*crumpet-design:begin[^\n]*\n(.*?)^[^\n]*crumpet-design:end[^\n]*$", re.S)


def block(lines, comment, version, indent):
    """The copy between its marks. The checksum is of its lines as they stand, each with its line end."""
    opens, closes = comment
    body = "".join(f"{indent}{line}\n" for line in lines)
    sum_ = hashlib.sha256(body.encode()).hexdigest()[:16]
    return (
        f"{indent}{opens}crumpet-design:begin {version} {sum_}{closes}\n"
        f"{indent}{opens}Written by brand/design.py in OnCrumpet/.github. Change it there, not here.{closes}\n"
        f"{body}{indent}{opens}crumpet-design:end{closes}"
    )


def changed(app, folder, design):
    """The files of an app whose copy is not the newest, as (path, new text)."""
    for path, comment, lines in COPIES[app]:
        whole = os.path.join(folder, path)
        try:
            with open(whole, encoding="utf-8", newline="") as f:
                text = f.read()
        except FileNotFoundError:
            raise Wrong(f"{whole} is not there. Is {folder} the repository of {app}?") from None
        found = BLOCK.findall(text)
        if len(found) != 1:
            raise Wrong(f"{path} has to have the two marks, crumpet-design:begin and crumpet-design:end, once: found {len(found)}")
        # The version in the mark is the one that last changed this copy: a change to another app's colours leaves it.
        its = re.search(r"crumpet-design:begin (\S+)", text)
        if its and BLOCK.sub(lambda m: block(lines(design), comment, its[1], m[1]), text) == text:
            continue
        new = BLOCK.sub(lambda m: block(lines(design), comment, design.version, m[1]), text)
        if new != text:
            yield whole, new


def put(path, text):
    """The whole of a file or none of it: what was there stays until the new one is complete."""
    with open(path + ".new", "w", encoding="utf-8", newline="") as f:
        f.write(text)
    shutil.copymode(path, path + ".new")
    os.replace(path + ".new", path)


def main(args):
    with open(MASTER, encoding="utf-8") as f:
        text = f.read()
    if args == ["tidy"]:
        new = laid_out(json.loads(text))
        put(MASTER, new)
        text = new
    elif args != ["check"] and not (len(args) == 3 and args[0] in ("write", "stale") and args[1] in COPIES):
        print(__doc__)
        print("Apps:", ", ".join(COPIES))
        return 2
    design = Design(json.loads(text))
    wrong = faults(design, text)
    if wrong:
        raise Wrong("\n".join(wrong))
    if args[0] in ("check", "tidy"):
        print(f"In order: design {design.version}, {len(design.all)} values.")
        return 0
    todo = list(changed(args[1], args[2], design))  # all of them first, so that a file without its marks leaves no app half done
    for path, new in todo:
        if args[0] == "write":
            put(path, new)
        print("written:" if args[0] == "write" else "not the newest:", path)
    if not todo:
        print(f"{args[1]} has all of design {design.version} already.")
    return 1 if todo and args[0] == "stale" else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Wrong as wrong:
        sys.exit(f"{wrong}")
    except json.JSONDecodeError as wrong:
        sys.exit(f"{MASTER} cannot be read: {wrong}")
