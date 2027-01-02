# OpenLauncher for Zontes

[![Latest release](https://img.shields.io/github/v/release/drkbcn/OpenLauncher_ZT?label=release&color=e8731a)](https://github.com/drkbcn/OpenLauncher_ZT/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/drkbcn/OpenLauncher_ZT/total?label=downloads&color=e8731a)](https://github.com/drkbcn/OpenLauncher_ZT/releases)
[![Skins in the catalog](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fdrkbcn.github.io%2FOpenLauncher_ZT%2Findex.json&query=%24.skins.length&label=skins&color=e8731a)](https://drkbcn.github.io/OpenLauncher_ZT/)
[![Stars](https://img.shields.io/github/stars/drkbcn/OpenLauncher_ZT?style=flat&color=555)](https://github.com/drkbcn/OpenLauncher_ZT/stargazers)
[![Issues](https://img.shields.io/github/issues/drkbcn/OpenLauncher_ZT?color=555)](https://github.com/drkbcn/OpenLauncher_ZT/issues)
[![Last commit](https://img.shields.io/github/last-commit/drkbcn/OpenLauncher_ZT?color=555)](https://github.com/drkbcn/OpenLauncher_ZT/commits/main)
[![Tools license: MIT](https://img.shields.io/badge/tools-MIT-555)](LICENSE-TOOLS)

An alternative instrument cluster interface for Zontes motorcycles with a TFT display, for testing
and closed-circuit use. It installs on top of the original system and can be removed whenever you like.

## [Browse the skins catalog →](https://drkbcn.github.io/OpenLauncher_ZT/)

[![Browse the skins catalog](https://img.shields.io/badge/SKINS_CATALOG-see_them_all_and_download-e8731a?style=for-the-badge)](https://drkbcn.github.io/OpenLauncher_ZT/)

![OpenLauncher on the dash](img/default.png)

This repository is where we publish the **binaries** of OpenLauncher. There is no source code here;
more on that under "What "Open" means" below.

## What it is

OpenLauncher is an alternative interface for the Zontes TFT cluster. It reads the same data the
factory program reads (speed, rpm, gear, temperatures, tyre pressure, lights, warnings) and draws it
its own way. It doesn't replace the bike's system and it doesn't touch the MCU: it is an application
that runs from the cluster's memory, and when the cluster restarts everything is back as it was.

It was made for two things:

- Letting everyone give their bike the look they prefer, without waiting for the manufacturer to change it.
- Being a base for things the original program doesn't do, like showing the rear camera differently,
  clearer warnings or integration with your phone.

## What's in it

- **Skins**: the whole look of the cluster is swappable. Several come built in, and you change them from
  the dash with the handlebar controls, or from your phone.
- **A skin editor** for Windows and Linux: draw your own cluster on screen and send it to the bike. See [Skin editor](#skin-editor).
- **Nine languages**, the same ones as the factory program, picked automatically from what the bike
  sends or set by hand in the settings.
- **Its own settings**: units, pressure, speed range and rev range.
- **Quick menu** with the joystick on the models that have one.
- **Rear camera** built into the screen, with an option to view it mirrored.
- **Bluetooth calls** shown on the display.
- **Start-up and shutdown animations.**

## Installation

OpenLauncher isn't installed by hand. You install it with one of these two apps, which already know
how to talk to the cluster:

- **[SmartZT](https://github.com/drkbcn/SmartZT)**
- **[MotoNaviAP](https://github.com/sashop2001/MotoNaviAP-ZT)**

Download the latest version from [Releases](../../releases) and follow the instructions of the app you
use. With either of them the process is the same as a normal cluster update.

To go back to the original program, just restart the cluster.

Before installing, please read [Intended use](#intended-use) and [Warranty and responsibility](#warranty-and-responsibility).

## Skins

A skin is a folder with a `skin.json` file plus its images and fonts. It contains no code: it only
describes what is drawn, where, with which data and in which style. If a skin is badly made, the worst
that can happen is that it looks wrong, and the cluster falls back to the default skin on its own.

![Skins menu](img/settings-carousel.png)

Skins are installed, switched and deleted from the dash (hold **back**, or use ▲ ▼ OK) or from your
phone, connected to the cluster's Wi-Fi, through a web manager.

### Skins catalog

Browse and download skins at **https://drkbcn.github.io/OpenLauncher_ZT/**. The catalog also has a
machine-readable list (`index.json`) that SmartZT and MotoNaviAP can use to offer the skins inside
the app.

Want your skin in the catalog? Read [CONTRIBUTING.md](CONTRIBUTING.md). Each author chooses the license
of their own skin.

### Making your own skin

What you need:

- A text editor for `skin.json`.
- An image editor (any one) for backgrounds, dials, needles and icons as PNG with transparency.
  The cluster is **1024 × 600** pixels; some models use 1280 × 720.
- The fonts you want to use. We can't assume the bike ships any, so each skin carries its own.
- Python 3, only if you want to pack the skin (`.zskin`) and send it to the cluster from your computer.
  The tool is in this repository: [`tools/zskin.py`](tools/zskin.py), standard library only.

Start from one of the [example skins](examples/skins) (copy the folder and change its `id`), and use the
[icon set](examples/icons) if you need warning lamps. Everything is explained step by step in the [skins guide (PDF)](docs/OpenLauncher_Skins_Guide.pdf).
If you make one you're proud of, tell us and we'll show it here.

### Skin editor

Making a skin by hand in a text file works, but there is an easier way: the **OpenLauncher Skin Editor**, a
program for **Windows** and **Linux** where you build the cluster by dragging lamps, gauges and values onto
the picture. It draws with the same code as the cluster, so what you see is what the bike will show.

![The skin editor](img/editor-main.png)

- **Start from a photo or a ready layout**, drag lamps, dials and values from the library, and right-click
  anything to change its size, colours and when it shows.
- **Layers, rulers, guides and snapping**, with a properties panel (no JSON needed) and undo / redo for everything.
- **Test values** (cold morning, motorway, every warning, the longest numbers), a demo ride and a live view
  from the cluster, so you can check the skin before it reaches the bike.
- **"Check the skin"** warns about hard-to-read texts, things drawn over each other, fixed rev limits that
  would be wrong on the 368 models, and unused files.
- **Sends the skin to the cluster** over its Wi-Fi, or saves a single `.zskin` file.
- **Ten languages**: English, Spanish, French, German, Italian, Portuguese, Turkish, Chinese, Thai and Bulgarian.
- Dark and light theme.

![Light theme and the library of lamps, gauges and values](img/editor-light.png)

![Start from a ready skin](img/editor-welcome.png)

**Download** it from [Releases](../../releases) (look for *Skin Editor*): a ZIP for Windows 10/11 (64-bit) or an
AppImage for Linux. Unzip the whole folder before running the `.exe`. Windows may say it protected your PC,
because the program isn't signed: *More info*, then *Run anyway*. On Linux, make the AppImage executable
(`chmod +x`) and run it. Both are marked as pre-releases while they are tested on more computers.

The editor keeps itself up to date: once a day it asks GitHub whether there is a new version, shows what is new and, if
you accept, installs it and opens your skin again. It sends no data about you, your PC or your skins (GitHub sees your
IP address, as any web page does), and you can switch the check off in the *Help* menu. On Windows, keep it in a folder
of your own rather than in *Program Files*, or it cannot replace itself.

#### Use it with an AI assistant

The editor can let an AI assistant (Claude, Cursor and others) make and change your skin while you watch.
It is **off by default**: switch it on in *Skin > Server for AIs*, and the editor shows the exact line to
paste into your assistant. It only listens on your own computer and asks for a key, you see every change
as it happens, and **Ctrl+Z takes it back**. Nothing is installed apart from the editor itself.

The editor hands the assistant everything it needs: the list of elements and data fields, the icons and
the skin schema, plus tools to check, preview and pack the skin.

## What "Open" means

Open does **not** mean open source. OpenLauncher is not free software or open source, and we don't
publish its source code.

"Open" refers to something else: two applications that had no relation to each other, SmartZT and
MotoNaviAP, opened up to working together to make this possible. Each one solves a part of the
problem, and together they got further than either would have alone.

## Who made it

OpenLauncher is the work of **Manel Alonso** (SmartZT) and **Aleksander Petrov** (MotoNaviAP). We built
it in our spare time, because we like bikes and we liked the idea of changing their face.

It is our Christmas gift to the Zontes community.

## What's in this repository

- `docs/`: the skins guide.
- `examples/skins/`: example skins to copy and modify, including Break My Wallet and a template for the 2026 368G.
- `examples/icons/`: warning lamps and symbols as SVG.
- `skins/`: skins made by the community, published automatically on the catalog website.
- `site/`: the catalog website (static, no server). `.github/`: templates and the checks that run on pull requests.
- `tools/`: `zskin.py` (pack, check and send skins), `build_catalog.py` (checks all skins and builds the catalog) and two icon helpers.
- [Releases](../../releases): the OpenLauncher binary (`Launcher`) and, separately marked as pre-releases, the skin editor (ZIP for Windows, AppImage for Linux).

The files in `tools/` and `examples/` are MIT licensed (see [LICENSE-TOOLS](LICENSE-TOOLS)): copy them,
change them and share the skins you make. The OpenLauncher binary is not covered by that license.

## Distribution

OpenLauncher must only be distributed together with **SmartZT** and **MotoNaviAP**. Please don't bundle
it with other applications, packages, download sites or third-party "packs", and don't redistribute it
on your own. If you want to share it, share the link to this repository. The same goes for the skin editor, except that it does not have to travel with SmartZT or MotoNaviAP.

## Suggestions and bug reports

We're open to anything: ideas, skins you miss, things that don't work on your model, translations that
could be better. Open an [issue](../../issues) and tell us which bike you have, which version of
OpenLauncher you use and what happened. A photo or a video of the screen helps a lot.

## Intended use

OpenLauncher is **software for testing and development on a closed circuit, a test
bench or a stationary bike. It is not intended for use on public roads.**

It has not passed any certification, type approval or homologation, and it has not been validated
against the requirements that apply to instrument clusters on road vehicles (accuracy of the
speedometer, mandatory telltales, legibility and so on). It does not replace the factory program in
any way that makes it fit for road use.

If you use it on a public road, you do it against its stated purpose, and all the consequences,
including legal ones, are yours alone.

## Warranty and responsibility

**OpenLauncher is provided "as is", with no warranty of any kind**, express or implied, including
any warranty that it will work on your bike, that it is fit for a particular purpose or that it is
free of errors.

**You install and use OpenLauncher entirely at your own risk and under your sole responsibility.**
The authors accept no liability whatsoever for any damage, loss, fault, accident, injury or any other
consequence, direct or indirect, arising from installing or using it.

You should also know that:

- It is independent, unofficial software. **It is not made, approved or endorsed by Zontes** or its
  manufacturer, and "Zontes" is a trademark of its owners.
- Modifying the cluster may affect your bike's warranty and, depending on the country, its type
  approval. Checking this is up to you.
- The cluster is a safety item. If anything looks wrong (speed, lights, warnings), don't rely on
  OpenLauncher: restart the cluster to go back to the original program and check the factory indicators.

## License

Copyright © 2026 Manel Alonso and Aleksander Petrov. All rights reserved for the OpenLauncher binary.
The skin editor has the same terms as the binary. The files in `tools/` and `examples/` are the exception and are MIT licensed ([LICENSE-TOOLS](LICENSE-TOOLS)).

Permission is granted to download and use OpenLauncher, free of charge, on a motorcycle you own and
with the applications named above. You may not modify it, decompile it (except where the law expressly
allows it) or redistribute it by any other route.

OpenLauncher uses Qt, which is distributed under the LGPLv3. You can get Qt and its license at
[qt.io](https://www.qt.io/). Names and trademarks mentioned belong to their owners.
