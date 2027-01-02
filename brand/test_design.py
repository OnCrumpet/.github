"""python3 brand/test_design.py: what design.py refuses, and what it leaves alone."""

import copy
import hashlib
import json
import os
import re
import tempfile
import unittest

import design

with open(design.MASTER, encoding="utf-8") as f:
    TEXT = f.read()
MASTER = json.loads(TEXT)


def faults(change):
    """What is said of the master after a change to it."""
    master = copy.deepcopy(MASTER)
    change(master)
    text = design.laid_out(master)
    return design.faults(design.Design(json.loads(text)), text)


class TheMaster(unittest.TestCase):
    def test_is_in_order(self):
        self.assertEqual(design.faults(design.Design(MASTER), TEXT), [])

    def test_words_that_cannot_be_read_are_refused(self):
        def pale(master):
            master["colour"]["app"]["browser"]["text-2"]["$value"]["hex"] = "#4d5869"

        self.assertTrue(any("browser.text-2 on colour.app.browser.bg" in f for f in faults(pale)))

    def test_words_that_cannot_be_read_are_refused_in_every_app_and_every_look(self):
        for group, grounds in (("browser", ("bg", "surface", "raised")), ("remote", ("ground", "surface", "pressed"))):
            for ground in grounds:

                def same(master):
                    app = master["colour"]["app"][group]
                    app[ground]["$value"] = f"{{colour.app.{group}.text}}"

                self.assertTrue(any(f"{group}.text on colour.app.{group}.{ground} is 1.00" in f for f in faults(same)), (group, ground))
        for look in MASTER["colour"]["look"]:
            if look.startswith("$"):
                continue

            def same(master):
                master["colour"]["look"][look]["bg"]["$value"] = f"{{colour.look.{look}.text}}"

            self.assertTrue(any(f"look.{look}.text on colour.look.{look}.bg is 1.00" in f for f in faults(same)), look)

    def test_every_colour_that_an_app_gets_is_held_against_another(self):
        # What is laid on nothing that has to be told from it: lines that only divide, and what is left of a progress bar.
        only_drawn = {"colour.app.browser.line", "colour.app.browser.track"}
        only_drawn |= {f"colour.look.{look}.stroke" for look in ("light", "dark", "games-light", "games-dark")}
        held = {name for pair in design.pairs(design.Design(MASTER)) for name in pair[:2]}
        given = {design.BROWSER + n for n in design.BROWSER_ALL} | {design.REMOTE + n for n in design.REMOTE_ALL} | set(design.KIT.values())
        self.assertEqual(given - held, only_drawn)

    def test_an_outline_that_cannot_be_seen_is_refused(self):
        def faint(master):
            master["colour"]["look"]["dark"]["edge"]["$value"]["hex"] = "#39415a"

        found = faults(faint)
        for ground in ("app.remote.ground", "app.remote.surface", "app.remote.field"):
            self.assertTrue(any(f"app.remote.edge on colour.{ground} is" in f for f in found), ground)
        self.assertTrue(any("look.dark.edge on colour.look.dark.bg is" in f for f in found))

    def test_high_contrast_has_to_be_high(self):
        for role, hex_ in (("text-dim", "#909090"), ("stroke", "#707070"), ("edge", "#707070")):

            def low(master):
                master["colour"]["look"]["contrast-dark"][role]["$value"]["hex"] = hex_

            self.assertTrue(any(f"contrast-dark.{role} on" in f for f in faults(low)), role)

    def test_a_value_of_no_kind_or_of_another_is_refused(self):
        def no_kind(master):
            del master["gap"]["$type"]

        def other_kind(master):
            master["gap"]["$type"] = "color"

        self.assertTrue(any("gap.8 has no $type" in f for f in faults(no_kind)))
        self.assertTrue(any("gap.8 is not a color" in f for f in faults(other_kind)))

    def test_a_flavour_reaches_what_points_to_it(self):
        def pale(master):
            master["colour"]["flavour"]["browser"]["tile"]["$value"]["hex"] = "#1ba896"

        self.assertIn("colour.brand.white on colour.app.browser.switch-on is 2.96 to 1, and has to be 3", faults(pale))

    def test_a_name_that_is_not_there_is_refused(self):
        def lost(master):
            del master["colour"]["flavour"]["browser"]["light"]

        self.assertTrue(any("colour.app.browser.accent points to it" in f for f in faults(lost)))

    def test_two_that_point_to_each_other_are_refused(self):
        def round_(master):
            master["colour"]["app"]["browser"]["bg"]["$value"] = "{colour.app.browser.focus-ink}"

        self.assertTrue(any("points back to itself" in f for f in faults(round_)))

    def test_a_colour_written_another_way_is_refused(self):
        for hex_ in ("#FFF", "#FFFFFF", "white", 7):
            # Both before the file is laid out and when that is asked for.
            master = copy.deepcopy(MASTER)
            master["colour"]["brand"]["white"]["$value"]["hex"] = hex_
            self.assertIn("is written as #rrggbb", design.faults(design.Design(master), "")[0])
            with self.assertRaises(design.Wrong):
                design.laid_out(master)
        master = copy.deepcopy(MASTER)
        del master["colour"]["brand"]["white"]["$value"]["hex"]
        self.assertIn("has neither", design.faults(design.Design(master), "")[0])

    def test_a_hex_changed_without_its_numbers_is_noticed(self):
        text = TEXT.replace('"hex": "#f3f4f8"', '"hex": "#f3f4f9"')
        self.assertNotEqual(text, TEXT)
        self.assertIn("tidy", design.faults(design.Design(json.loads(text)), text)[0])


class ACopy(unittest.TestCase):
    AROUND = {"/* ": "a { }\n", "// ": "import a\n", "<!-- ": "<a>\n"}

    def folder(self, app):
        """An app's repository, with its files and nothing between their marks."""
        self.place = tempfile.TemporaryDirectory()
        self.addCleanup(self.place.cleanup)
        for path, (opens, closes), _ in design.COPIES[app]:
            whole = os.path.join(self.place.name, path)
            os.makedirs(os.path.dirname(whole), exist_ok=True)
            with open(whole, "w") as f:
                f.write(f"{self.AROUND[opens]}  {opens}crumpet-design:begin{closes}\n  {opens}crumpet-design:end{closes}\nlast, without a line end")
        return self.place.name

    def read(self, folder, path):
        with open(os.path.join(folder, path)) as f:
            return f.read()

    def test_is_written_once_and_is_then_the_newest(self):
        for app, files in design.COPIES.items():
            folder = self.folder(app)
            self.assertEqual(design.main(["stale", app, folder]), 1)
            self.assertEqual(design.main(["write", app, folder]), 0)
            self.assertEqual(design.main(["stale", app, folder]), 0)
            before = [self.read(folder, path) for path, *_ in files]
            self.assertEqual(design.main(["write", app, folder]), 0)
            self.assertEqual([self.read(folder, path) for path, *_ in files], before)

    def test_leaves_what_stands_around_it_and_has_the_checksum_of_what_is_in_it(self):
        for app, files in design.COPIES.items():
            folder = self.folder(app)
            design.main(["write", app, folder])
            for path, (opens, _), _ in files:
                text = self.read(folder, path)
                self.assertTrue(text.startswith(self.AROUND[opens]), path)
                self.assertTrue(text.endswith("\nlast, without a line end"), path)
                # As the apps' own tests read it.
                sum_, body = re.search(r"begin \d+ ([0-9a-f]{16})[^\n]*\n[^\n]*\n(.*?)^[^\n]*crumpet-design:end", text, re.S | re.M).groups()
                self.assertTrue(body.strip(), path)
                self.assertEqual(hashlib.sha256(body.encode()).hexdigest()[:16], sum_, path)

    def test_gives_each_name_its_own_colour(self):
        """A copy with a wrong name in it has a good checksum, so nobody else would notice."""
        other_names = {"ink": "text", "onLight": "on-light", "background": "bg", "icon": None, "tile": None}
        patterns = {
            "css": r"--([\w-]+): (#\w{6});",
            "html": r"--([\w-]+): (#\w{6});",
            "ts": r"(\w+): '(#\w{6})'",
            "qml": r'color (\w+): "(#\w{6})"',
            "xml": r'name="(\w+)">(#\w{6})<',
        }
        d = design.Design(MASTER)
        for app, files in design.COPIES.items():
            for path, _, lines in files:
                text = "\n".join(lines(d))
                if path == "page/index.html":
                    self.assertEqual(text, f'<meta name="theme-color" content="{d.value("colour.app.remote.ground")}">')
                    continue
                if app == "kit":
                    self.every_line_of_kits(d, text)
                    continue
                found = re.findall(patterns[path.rsplit(".")[-1]], text)
                self.assertGreater(len(found), 2, path)
                for name, hex_ in found:
                    name = other_names.get(name, name)
                    if name is None:
                        own = {"browser": "colour.flavour.browser.tile", "remote": "colour.flavour.os.tile"}[app]
                    else:
                        plain = re.sub(r"([A-Z])", lambda m: "-" + m[1].lower(), name) if path.endswith(".ts") else name
                        own = f"colour.app.{app}.{re.sub(r'(?<=[a-z])(?=[0-9])', '-', plain)}"
                    self.assertEqual(hex_, d.value(own), (path, name))

    def every_line_of_kits(self, d, text):
        found = re.findall(r"(?m)^out property <(\w+)> ([\w-]+): (#\w{6}|\d+px|\d+ms);$", text)
        self.assertEqual(len(found), len(text.splitlines()))
        looks = sorted((look for look in MASTER["colour"]["look"] if not look.startswith("$")), key=len, reverse=True)
        for kind, name, value in found:
            look = next((look for look in looks if name.startswith(look + "-")), None)
            if look:
                self.assertEqual((kind, value), ("color", d.value(f"colour.look.{look}.{name[len(look) + 1:]}")), name)
            else:
                unit = {"length": "px", "duration": "ms"}[kind]
                self.assertEqual(value, f"{d.value(name.replace('-', '.', 1))}{unit}", name)

    def test_a_change_to_another_app_leaves_a_copy_as_it_is(self):
        folder = self.folder("kit")
        design.main(["write", "kit", folder])
        newer = copy.deepcopy(MASTER)
        newer["$extensions"][design.OURS]["version"] += 1
        self.assertEqual(list(design.changed("kit", folder, design.Design(newer))), [])
        newer["colour"]["look"]["dark"]["bg"]["$value"]["hex"] = "#000000"
        ((_, text),) = design.changed("kit", folder, design.Design(newer))
        self.assertIn(f"crumpet-design:begin {newer['$extensions'][design.OURS]['version']} ", text)

    def test_a_copy_changed_by_hand_is_not_the_newest(self):
        folder = self.folder("remote")
        design.main(["write", "remote", folder])
        css = os.path.join(folder, "page/remote.css")
        text = self.read(folder, "page/remote.css")
        with open(css, "w") as f:
            f.write(text.replace("--accent: #f0a070", "--accent: #f0a071"))
        self.assertEqual(design.main(["stale", "remote", folder]), 1)

    def test_with_a_file_without_its_marks_nothing_is_written(self):
        folder = self.folder("remote")
        last = design.COPIES["remote"][-1][0]
        with open(os.path.join(folder, last), "w") as f:
            f.write("<resources/>\n")
        first = design.COPIES["remote"][0][0]
        before = self.read(folder, first)
        with self.assertRaises(design.Wrong):
            design.main(["write", "remote", folder])
        self.assertEqual(self.read(folder, first), before)


if __name__ == "__main__":
    unittest.main()
