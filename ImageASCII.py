"""
IMAGE TO ASCII ART CONVERTER
=============================
Uses ONLY: builtins, subprocess (to call a system tool like 'ls' or 'cat').
All pixel math, parsing, and mapping is done manually with:
    - for loops
    - if / else
    - lists
    - tuples
    - integer arithmetic
"""

import subprocess  

result = subprocess.run(
    ['convert',
     'williams.jpeg',
     '-resize', '130x80!',
     'PPM:-'],
    capture_output=True
)

ppm_data = result.stdout

lines_found = 0
i = 0
header_values = []
current_token = []

while lines_found < 3:
    byte = ppm_data[i]
    i += 1

    if byte in (ord('\n'), ord(' '), ord('\r')):
        if current_token:
            header_values.append(bytes(current_token).decode())
            current_token = []
        if byte == ord('\n'):
            lines_found += 1
    else:
        current_token.append(byte)

width = int(header_values[1])
height = int(header_values[2])

raw_pixels = ppm_data[i:]

pixels = []

for row in range(height):
    pixel_row = []
    for col in range(width):
        base = (row * width + col) * 3
        r = raw_pixels[base]
        g = raw_pixels[base + 1]
        b = raw_pixels[base + 2]
        pixel_row.append((r, g, b))
    pixels.append(pixel_row)

gray = []

for row in pixels:
    gray_row = []
    for (r, g, b) in row:
        brightness = (299 * r + 587 * g + 114 * b) // 1000
        gray_row.append(brightness)
    gray.append(gray_row)

min_val = 255
max_val = 0

for row in gray:
    for val in row:
        if val < min_val:
            min_val = val
        if val > max_val:
            max_val = val

val_range = max_val - min_val
if val_range == 0:
    val_range = 1

ascii_ramp = ('@', '#', 'S', '%', '?', '*', '+', ';', ':', ',', '.', ' ')
num_levels = len(ascii_ramp)

ascii_rows = []

for gray_row in gray:
    line = []
    for val in gray_row:
        stretched = ((val - min_val) * 255) // val_range
        index = (stretched * num_levels) // 256
        if index >= num_levels:
            index = num_levels - 1
        if index < 0:
            index = 0
        line.append(ascii_ramp[index])
    ascii_rows.append(''.join(line))

output = '\n'.join(ascii_rows)
print(output)

with open('ascii_art1.txt', 'w') as f:
    f.write(output)

print(f"\n[Size: {width}x{height} | Contrast range: {min_val}-{max_val}]")
