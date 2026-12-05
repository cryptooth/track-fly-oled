# Track Fly OLED desk case

A desk case for the Track Fly OLED: the 3.12" SSD1322 display tilted 20° back in a cream shell with a
wooden U-shaped side shell, four MX keys on top, and an 18650 cell inside. A small single-sided adapter
board plugs into the display's 2×8 socket and carries the ESP32-C3 SuperMini.

![Front](images/img_front.png)

**License: [CC BY-NC 4.0](LICENSE)**: build it, change it, share it, but not for sale. The firmware
(`../trackfly_oled`) is MIT.

## What you need

| Part | Notes |
|---|---|
| 3.12" 256×64 OLED, SSD1322 | 4-wire SPI (R19 + R21 fitted) |
| ESP32-C3 SuperMini | on 2×8 pin strips |
| Adapter board (see `board/`) | home-etched, single-sided, 26 × 45 mm |
| 2×8 male header | pins 11, 12, 13 cut off |
| 2 × 100 kΩ resistors | battery divider |
| 7-pin JST-XH | keys, battery, power |
| 4 × MX key switches | 14 mm plate holes (`test_*` prints help find the fit) |
| 18650 cell + Battery Shield V3 | fixed with M3 screws into heat-set inserts (4 × M3, 5 mm) |
| KCD5 round rocker switch | power, rear cover |
| Panel-mount USB-C socket | charging, rear cover |
| Magnets | 8 × 8×3 mm (front panel, rear cover), 2 × 12×1.5 mm (key plate) |

Size: 134 × 84 × 60 mm (63 mm with keys).

## Print files (`stl/`)

| File | Part |
|---|---|
| `kutu10_govde.stl` | main body (cream) |
| `kutu10_ahsap_alt.stl` | wooden U shell: both sides and the bottom in one piece (wood filament) |
| `kutu10_on_panel.stl` | front panel with the display window |
| `kutu10_arka_kapak.stl` | rear cover (magnetic; switch and USB-C) |
| `kutu10_arka_tabla.stl` | battery tray, comes out with the rear cover |
| `kutu10_tus_plakasi.stl` | key plate |
| `kutu10_tus_kapaklari.stl` | keycaps |
| `kutu10_tus_simgeleri.stl` | keycap icons (second colour) |
| `anahtar_delik_testi.stl` | test: MX switch holes 14.2 / 14.4 / 14.6 mm |
| `panel_test_plakasi.stl` | test: rocker switch and USB-C holes |

The parts are already turned to their print orientation. `cad/oled_kutu_v10.py` builds them
(Python, `manifold3d`, `trimesh`, `numpy`); comments in the scripts are in Turkish.

## Wiring (J2, 7-pin JST-XH on the adapter board)

| Pin | Signal | ESP32-C3 |
|---|---|---|
| 1 | BAT+ | 100k/100k divider → GPIO0 |
| 2–5 | keys: previous, play/pause, next, info | GPIO1, 2, 3, 4 (to GND) |
| 6 | 5V | 5V (from the battery shield, through the rocker switch) |
| 7 | GND | GND |

The firmware's default wiring (0.5.1+) is this board. See the [user manual](TrackFly_OLED_User_Manual.pdf)
for the parts list and the exploded drawing.

## Adapter board (`board/`)

`v02_copper_print.pdf` is ready for toner transfer (already mirrored, print at 100 %, check the 50 mm bar).
`v02_parts.png` shows the component side, `v02_copper_side.png` the copper side.
`single_sided_v2.py` draws it and checks clearances. The header and the SuperMini both go on the
component side, which faces the display; the header is soldered the usual way.

![Exploded view](images/img_exploded.png)
