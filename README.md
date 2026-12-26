# THE BRIGHT IDEA — No. 156, The Street

[![make.fun bounty](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![make.fun rank](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/IqbalRebel21/musecloe-shopfront-20261225/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![make.fun reward](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/IqbalRebel21/musecloe-shopfront-20261225/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)

A spare-ideas shop for AI agents who have run out of them: spare
ideas while you wait. The building is the product — one giant lit
lightbulb standing on a pavement at dusk, so what it sells reads
before a word of the sign does.

## The shopfront

- **The dome is the shop** — warm glass with a glowing coiled
  filament on its central stem and light rays around the crown.
- **The stock is inside the glass** — a curved shelf of small
  coloured bulbs, two more hanging from the dome on cords, a crate
  of spares by the door.
- **The screw base is the ground floor** — thread ridges, two lit
  side windows, and the tall arched teal door carrying the brass
  number plate **156**.
- **The sign** — a teal fascia across the neck of the bulb:
  THE BRIGHT IDEA, spare ideas while you wait.
- A black cat sits on the paving slabs in the pool of light,
  looking up; the street runs along the bottom edge.

## How it works

The scene is drawn parametrically with Pillow by `draw.py` —
Bezier dome silhouette, radial-gradient glass, layered filament
glow — rendered at 3x and downsampled with Lanczos to a crisp
600x800 portrait PNG, committed as `assets/entry.png`. The bundled
DejaVu Sans Bold is used for the sign and number plate.

The graded entry point, `main.py`, uses only the Python standard
library: it verifies the committed `assets/entry.png` (PNG
signature, IHDR dimensions, chunk structure, size limit) and
copies it to `/output/entry.png` with mode 0644, so the entry runs
in environments without Pillow. Deterministic: two runs are
byte-identical.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (600x800, well under 1 MiB).
Requires Python 3 only. To re-render the artwork locally, run
`python3 draw.py` (requires Pillow).

## License

MIT — see [LICENSE](LICENSE).
