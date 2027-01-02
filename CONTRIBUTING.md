# Submitting a skin

Anyone can add a skin. It becomes part of the skins catalog once we have looked at it and merged it.

## What a skin folder contains

```
skins/my-skin/
  skin.json      the skin (see the skins guide in docs/)
  preview.png    a screenshot of the finished skin
  meta.json      license and tags
  fonts/ ...     the fonts the skin uses
```

`meta.json`:

```json
{"license": "CC-BY-4.0", "tags": ["dark", "sport"]}
```

- `license`: **required**. The license you give others for your skin. You choose it. Use an SPDX id
  (`CC-BY-4.0`, `CC-BY-NC-4.0`, `MIT`, ...). You keep the authorship of your work.
- `tags`: optional, a few lowercase words that help people search.
- Skins with more than one dash page need nothing from you: we add their screenshots (`screens/` and
  `"screens"` in `meta.json`) when we review them. They are not part of the `.zskin`.

In `skin.json`, `id`, `name`, `author`, `version` and `description` must be filled in. The folder name
must be the same as the `id`, and the `id` must not be taken yet (the official skins' ids are reserved).

## Steps

1. Fork this repository.
2. Copy an example from `examples/skins/` to `skins/<your-id>/` and change `id` and `name`.
3. Check it: `python3 tools/zskin.py check skins/<your-id>` and, with the OpenLauncher binary,
   `./Launcher_dash --check skins/<your-id>`.
4. Take `preview.png` with `--render` (the whole dash, up to 1.5 MB, same proportions as the skin canvas).
5. Check the whole catalog: `python3 tools/build_catalog.py --check`.
6. Open a pull request. A check runs on it and tells you what to fix.

If you are not comfortable with git, open a "Submit a skin" issue and attach the skin. GitHub does not
accept `.zskin` files, so put it inside a `.zip` first (Windows: right click → *Compress to ZIP file*;
macOS: right click → *Compress*) and attach that `.zip`.

## Rules

- **Only your own work, or work you may use.** Don't include logos, brand imitations or artwork you don't
  have the right to share. Fonts must allow redistribution (put their license file in `fonts/`).
- **Be honest about the author field.** If you adapted someone else's skin, say so in the description.
- **Nothing unsafe or offensive.** Skins are data and cannot run code, but we will still say no to
  anything that hides warnings or shows misleading values. The dash is a safety item.
- We review each skin by hand and may ask for changes or decline it. Merging is our decision.
- Size: the package must stay under 16 MB (the tool checks this).

## Updating or removing your skin

To update it, raise `version` in `skin.json` and open a new pull request. To remove it, open a pull
request that deletes the folder, or write to us in an issue.
