# Crumpet's shared design

`design.tokens.json` is the one place where the colours, sizes and speeds of the Crumpet apps are kept. Each app has
a copy of what it uses, in a form it can read, written by `design.py`.

| App | Its copy |
|---|---|
| Crumpet Browser | `src/chrome/chrome.html`, `src/shared/colours.ts`, Android's `colors.xml` |
| Crumpet Remote | `page/remote.css`, `page/index.html`, `ui/Main.qml`, Android's `values.xml` |
| Crumpet Market, Crumpet Games | `ui/theme.slint` in Crumpet Kit, which both are built with |
| Crumpet OS | not yet: its values are in the file as they were on 2 January 2027 |
| Teacake | none: only its icon's colours are here |

Crumpet Kit gets the sizes of text, the corners and the speeds as well. For the other apps those are in the file to be
read by people. Kit's theme keeps the rest to itself, such as each source's
colour and the TV's own colours.

## Changing a colour

1. Change its `hex` in `design.tokens.json`. Add one to `version`, near the top.
2. `python3 brand/design.py tidy` works out the rest of its line and says whether every word can still be read.
3. `python3 brand/design.py write browser ../Crumpet-Browser`, and the same for each app, then open a pull request there.

An app never fetches anything from here. `python3 brand/design.py stale browser ../Crumpet-Browser` says whether its
copy is the newest. (The number in a copy's first mark is the version that last changed that copy.) An app's own test fails when somebody changed the copy by hand.

## How the file is made

- The format is the W3C community group's [design tokens, 2025.10](https://www.designtokens.org/tr/2025.10/format/).
- `{colour.flavour.browser.light}` in place of a colour means "the same as that one". Where an app has a colour of its
  own instead, it differs from the others: those are the places to look at when the apps should be more alike.
- `icons`, near the top, says what each app calls the same icon. The drawings stay with the apps.

## What always holds

- Words have 4.5 to 1 against what is behind them, and controls and the ring of focus 3 to 1. In high contrast it is 7
  to 1 for words and 4.5 to 1 for lines. `design.py` refuses less
  for the pairs it knows, which are in `pairs`. Add one there when an app lays a colour on a new ground.
- The accent is a flavour's `portal` with white words on light pages, and its `light` with dark words on dark ones.
  Crumpet OS lets the person choose an accent, and Crumpet Remote has the one that it starts with.
- Apricot is for the logo, never for a button, a status or words.
- Red is never the only sign that something is wrong or cannot be undone.
