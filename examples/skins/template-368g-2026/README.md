# Template: Zontes 368G (2026)

A starting skin for the 2026 368G cluster. Copy the folder, change `id` and `name` in `skin.json`, then draw.

| | |
|---|---|
| Canvas | **1280 × 720**, the panel's own size: nothing is stretched, round dials stay round |
| Camera | `[360, 84, 560, 315]`, 16:9. One `camera` element per skin; `source` follows `ok_presses` (hold **left** to switch) |
| **Reserved strip** | `[290, 592, 700, 104]` at the bottom centre: the Launcher draws the MCU's quick bar there (TCS, grips, seat F, seat R, MENU). **Keep it empty.** Set `visible` of the `bar-zone` element to `true` to see it while designing |
| Top strip | clock, turn signals, lamps (ABS, ENG, HIGH, TCS OFF, SERV), air temperature |
| Dials | speed 0–180 on the left, revs 0–10 (x1000) on the right, red from 8500 rpm |
| Info | ODO / TRIP / AVG / USE, tyre pressures with temperatures (red on alarm), fuel (8 bars), coolant |
| Heaters | the dash's own heated-grip, rider-seat and passenger-seat icons, white, 66 px wide, one to three arrows (`grip_heat`, `seat_heat`, `seat_r_heat`); made by `tools/skin_heat_icons.py` |

Fonts: Saira SemiCondensed (SIL OFL, `fonts/OFL.txt`) is bundled, so the bike draws the same as your PC.

```sh
./Launcher_dash --check examples/skins/template-368g-2026
./Launcher_dash --render out.png --skin examples/skins/template-368g-2026 --demo --size 1280x720
python3 tools/zskin.py pack examples/skins/template-368g-2026
```

Buttons on this bike (same for every skin): left held = camera, ▲ held = next skin, ▼ held = factory Launcher, OK short = quick bar, OK held = menu.
The full model profile: [`docs/models/zontes-368g-2026-profile.md`](../../../docs/models/zontes-368g-2026-profile.md). Model facts: [`docs/models/zontes-368g-2026.md`](../../../docs/models/zontes-368g-2026.md).
