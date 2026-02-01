# Image to ASCII Art Converter

Converts any image into ASCII art using **pure Python** — no image processing libraries like PIL, OpenCV, or scikit-image are used anywhere in the pipeline. All pixel parsing, grayscale conversion, contrast stretching, and character mapping is done manually using only basic Python constructs.

---

## Requirements

- **Python 3.x**
- **ImageMagick** installed on your system (`convert` command). This is an OS-level tool (like `ls` or `cat`), not a Python library. It's used solely to decode the JPEG and dump raw pixel bytes, since JPEG decoding itself requires implementing Huffman trees and inverse DCT — which would be thousands of lines of code on its own.

Install ImageMagick if you don't have it:

```bash
# macOS
brew install imagemagick

# Ubuntu / Debian
sudo apt install imagemagick

# Windows
# Download from https://imagemagick.org/script/download.php
```

---

## Usage

Place your image in the same directory as the script, then update the filename on line 39:

```python
'williams.jpeg',   # ← change this to your image filename
```

Run it:

```bash
python image_to_ascii.py
```

This prints the ASCII art to your terminal and also saves it to `ascii_art.txt` in the same directory.

---

## Adjusting the Output Size

The output size is controlled by the `-resize` flag on line 40:

```python
'-resize', '80x40!',
```

- The first number is **columns** (width), the second is **rows** (height).
- The `!` forces that exact size. Without it, ImageMagick preserves the original aspect ratio and may ignore one of the two values.
- **Keep width roughly 2x the height.** Terminal characters are about twice as tall as they are wide, so doubling the width compensates and keeps the image from looking squished or stretched.

Some presets to get you started:

| Size string | Approx. terminal fit |
|---|---|
| `60x30!` | Small, fits almost any window |
| `80x40!` | Default — good balance of detail and size |
| `130x80!` | Large, detailed, needs a wide terminal |
| `200x100!` | Very large, needs a fullscreen terminal |

---

## How It Works (the 7 steps)

**Step 1 — Get raw pixels.** The `convert` system utility decodes the JPEG and outputs the image in PPM format — a simple file format that stores raw R, G, B bytes with a tiny text header.

**Step 2 — Parse the PPM header.** A `while` loop scans the PPM data byte by byte, using `if/else` to split on spaces and newlines, until it extracts the width, height, and the index where the raw pixel bytes start. No string methods or regex involved.

**Step 3 — Build a pixel grid.** Nested `for` loops walk through the flat byte stream and pack every three bytes into an `(R, G, B)` tuple. The full image becomes a list of lists of tuples — a 2D grid.

**Step 4 — Convert to grayscale.** Each RGB tuple is converted to a single brightness value using the standard luminance formula: `(299*R + 587*G + 114*B) // 1000`. The weights are multiplied by 1000 and integer division is used so the entire calculation stays in whole numbers — no floating point at all.

**Step 5 — Stretch contrast.** A loop with `if/else` finds the darkest and lightest pixel in the image. Every brightness value is then rescaled to fill the full 0–255 range. This makes the ASCII output much sharper and more defined.

**Step 6 — Map to ASCII characters.** A tuple of 12 characters acts as a brightness ramp, from `@` (densest, darkest) down to a space (lightest). Each pixel's stretched brightness value is divided into one of 12 equal buckets via integer math, and `if/else` clamps the index to stay in bounds. The chosen character is appended to the current row.

**Step 7 — Output.** All rows are joined with newlines, printed to the terminal, and saved to `ascii_art.txt`.

---

## The ASCII Ramp

The characters are ordered by visual "density" — how much ink they put on the screen:

| Character | Perceived darkness |
|---|---|
| `@` | Darkest |
| `#` | |
| `S` | |
| `%` | |
| `?` | |
| `*` | |
| `+` | |
| `;` | |
| `:` | |
| `,` | |
| `.` | |
| ` ` (space) | Lightest |

You can customize this by editing the `ascii_ramp` tuple on line 201. Adding more characters gives finer detail; fewer characters gives a bolder, more graphic look.

---

## What's NOT used

- No `PIL` / `Pillow`
- No `cv2` (OpenCV)
- No `skimage`
- No `numpy`
- No `matplotlib`
- No Python image or pixel-processing library of any kind

The only Python module imported is `subprocess`, which is a built-in module used to call the `convert` system command — the same way you'd type a command into your terminal.
