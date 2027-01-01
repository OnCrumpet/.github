<p align="center">
  <img src="https://raw.githubusercontent.com/OnCrumpet/.github/main/brand/banner.png" width="100%" alt="crumpet. Every app. Every game. Every screen. Market, Fetch and Browser.">
</p>

Crumpet is a family of free programs for finding, installing and using software on
every screen you own: a computer, a phone, a TV. They have no account or server of
their own and no tracking, and they say plainly how far each source of software can be
trusted and what each asks of whom. The apps are free software under the GPL-3.0, and the
engine they are built on is under MIT or Apache-2.0, so that anyone can build on it.

<table>
<tr>
<td width="96" valign="top"><img src="https://raw.githubusercontent.com/OnCrumpet/.github/main/brand/icons/store.png" width="80" alt="Crumpet Market icon: a shopping cart carrying app tiles, coming out of a portal on a blue tile"></td>
<td valign="top">

### [Crumpet Market](https://github.com/OnCrumpet/Crumpet-Market)

**Every app. Every screen.** An app store that only shows what runs on your device. Every kind of app, free or paid,
open source or not, from GitHub, package managers, Steam, GOG, Flathub and developers'
release pages. For Linux, Windows, macOS and Android, on a desktop, a phone or a TV.
**[Download it](https://github.com/OnCrumpet/Crumpet-Market/releases/latest)** · [Website](https://oncrumpet.github.io/Crumpet-Market/) · once Crumpet Store, and Bilby before that

</td>
</tr>
<tr>
<td width="96" valign="top"><img src="https://raw.githubusercontent.com/OnCrumpet/.github/main/brand/icons/fetch.png" width="80" alt="Crumpet Fetch icon: a delivery truck carrying an app tile, coming out of a portal on a grey tile"></td>
<td valign="top">

### [Crumpet Fetch](https://github.com/OnCrumpet/Crumpet-Fetch)

The engine behind Crumpet Market, on its own so that **anyone can build a client of
their own**. It knows the device it runs on, asks the stores, package managers and
release pages what they have, decides which file fits, and installs, updates and removes
it. Rust crates to build on, and the `crumpet-fetch` command.
**[Get the command](https://github.com/OnCrumpet/Crumpet-Fetch/releases/latest)**

</td>
</tr>
<tr>
<td width="96" valign="top"><img src="https://raw.githubusercontent.com/OnCrumpet/.github/main/brand/icons/browser.png" width="80" alt="Crumpet Browser icon: a longboard coming out of a portal on a teal tile"></td>
<td valign="top">

### [Crumpet Browser](https://github.com/OnCrumpet/Crumpet-Browser)

A web browser for the TV, driven by a remote or a game controller, for any website.
Once known as Longboard.
**[Download it](https://github.com/OnCrumpet/Crumpet-Browser/releases/latest)** · [Website](https://oncrumpet.github.io/Crumpet-Browser/)

</td>
</tr>
</table>

## How it works

**Every app** takes two things: something that finds and brings the app, and something that
lets it run where it was not made to.

| | What does it | What that is |
|---|---|---|
| **Transport** | [Crumpet Fetch](https://github.com/OnCrumpet/Crumpet-Fetch) | It knows your device, asks the stores, package managers and makers' own release pages what they have, picks the file that fits, and installs, updates and removes it. |
| **Translation** | [Proton](https://github.com/ValveSoftware/Proton), by Valve | Runs Windows programs and games on Linux. Crumpet Market sets it up for you. |
| | [Teacake](https://github.com/OnCrumpet/Teacake), ours | Opens Android apps on Linux, in an Android engine made by others. |

An app made for your system comes first. Where one needs translating, its page says so, and what
will not run is left out or shown with the reason. What can be had where, today:

| On | Apps made for it | Apps made for another system |
|---|---|---|
| **Linux** | Yes | Windows, through Proton: most work, not all. Android, through Teacake: early, and off until you switch it on |
| **Windows** | Yes | Not yet |
| **macOS** | Yes | No |
| **Android** | Yes | No |

**Every screen** means an interface made for the one in front of you, not one stretched to fit.
Crumpet Market has three, and each can do what the others can:

| Screen | Made for |
|---|---|
| **Computer** | A mouse and a keyboard |
| **Phone and tablet** | Touch, down to the narrowest phones |
| **TV** | A remote: arrows, OK and Back are enough |

Some of this has been tried more than the rest.
[How ready is it](https://github.com/OnCrumpet/Crumpet-Market#how-ready-is-it) says what was tried on which system.

#### On the way

| | | |
|---|---|---|
| [Crumpet Games](https://github.com/OnCrumpet/Crumpet-Games) | **Every game. Every screen.** Every game you have in one library, and help choosing what to play. | Early. Nothing is released yet |
| [Crumpet OS](https://github.com/OnCrumpet/Crumpet-OS) | An operating system for the TV, the phone and the desk, with the Crumpet apps already on it. | Early. Only tried in virtual machines: nothing to install yet |
| [Teacake](https://github.com/OnCrumpet/Teacake) | Double-click an Android app on Linux and use it. | [Early releases](https://github.com/OnCrumpet/Teacake/releases), not ready for everyday use |

#### Shared by the family

| | |
|---|---|
| [Crumpet-Fetch-Recipes](https://github.com/OnCrumpet/Crumpet-Fetch-Recipes) | How to get an app from its maker's own website. Add one, and every copy has it the next day. |
| [Crumpet-Fetch-Run-Recipes](https://github.com/OnCrumpet/Crumpet-Fetch-Run-Recipes) | What a Windows program needs in order to run on Linux, and how well it does. |
| [Crumpet-Browser-Profiles](https://github.com/OnCrumpet/Crumpet-Browser-Profiles) | Small settings files that make one website work well on a TV, and the list of verified sites. |
| [Crumpet-Market-Language-Packs](https://github.com/OnCrumpet/Crumpet-Market-Language-Packs) | Mozilla's open translation models, for translating reviews on the device. |
| [Crumpet-Works-With](https://github.com/OnCrumpet/Crumpet-Works-With) | Which apps people say work with just a remote or a game controller. Crumpet Market will ask and show it in a later version. |
| [Crumpet-Lists](https://github.com/OnCrumpet/Crumpet-Lists) | Lists of music and podcasts made from open data, for apps to download. |
| [Crumpet-Kit](https://github.com/OnCrumpet/Crumpet-Kit) | The buttons, words and controller support that Crumpet Market and Crumpet Games share. |
| [Crumpet-BGM](https://github.com/OnCrumpet/Crumpet-BGM) | The background music Crumpet Market plays on a TV. Under no open licence. |

#### Taking part

Questions and ideas go in a program's Discussions; problems in its Issues. Each program
says how it is built and tested in its own `CONTRIBUTING.md`; [what holds for all of
them](https://github.com/OnCrumpet/.github/blob/main/CONTRIBUTING.md) is here. Security problems
are reported privately, from the project's Security tab ([how](https://github.com/OnCrumpet/.github/blob/main/SECURITY.md)).
Everyone taking part follows the [code of conduct](https://github.com/OnCrumpet/.github/blob/main/CODE_OF_CONDUCT.md).
