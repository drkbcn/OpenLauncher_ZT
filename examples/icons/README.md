# Icons

Warning lamps and symbols for skins: 27 original drawings made for OpenLauncher (same terms as the rest of
this repository). Each is a 48 × 48 SVG made only of `path` elements, filled (even-odd) or stroked with round
caps, so it maps one-to-one onto the skin `path` element and can take any colour, also from an expression.

![](../../docs/skins/icons.png)

```sh
python3 tools/skin_icons.py abs 900 120 40 "abs ? '#ffab00' : '#000000'"   # prints a group to paste in skin.json
```

From a Python skin generator: `from skin_icons import icon` (with `tools/` on the path), then
`icon("abs", x, y, size, color, visible="abs")` returns that group.

Lit colours follow the usual ISO 2575 conventions (green on, blue high beam, amber warnings, red stop now).
A **dark cockpit** reads best: show a lamp only while it is on (`"visible": "abs"`), and light them all for a
moment when the skin appears (`"visible": "time < 1.3 || abs"`), as a real cluster's bulb check.

| Icon | Meaning | Lit colour |
| --- | --- | --- |
| turn_left | Left direction indicator | green |
| turn_right | Right direction indicator | green |
| high_beam | High beam on | blue |
| low_beam | Low beam on | green |
| fog | Front fog lamp on | green |
| abs | Antilock braking system warning | amber |
| engine | Engine malfunction indicator | amber |
| tcs | Traction control intervention or fault | amber |
| tcs_off | Traction control disabled | amber |
| service | Service due | amber |
| tpms | Tyre pressure warning | amber |
| warning | General warning | amber |
| fuel | Low fuel warning | amber |
| coolant | Coolant overheating warning | red |
| battery | Charging system warning | red |
| cruise | Cruise control active | green |
| grip_heat | Heated grips active | white |
| seat_heat | Heated seat active | white |
| camera | Video camera status | white |
| thermometer | Ambient temperature | white |
| odometer | Odometer | white |
| range | Estimated fuel range | white |
| flag | Lap timing | white |
| stopwatch | Stopwatch | white |
| eco | Economy riding indicator | green |
| mode | Riding mode selector | white |
| wifi_upload | Phone connection for skin upload | white |
