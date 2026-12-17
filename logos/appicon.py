#!/usr/bin/env python3
"""Build the Tiana app icon (calligraphic lowercase t) at every size Windows needs.

One drawing, compensated per pixel size: the same outlines are dilated and the
bar thickened as the target size shrinks, so the three parts of the t (angled
entry, rising bar, swash exit) stay distinct at 16 px without becoming a
different letter. The drawing itself never changes.
"""
import os
import struct
import subprocess
from io import BytesIO

from PIL import Image

BASE = '#101319'
INK = '#f6f3ea'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'appicon')
ASSETS = os.path.abspath(os.path.join(HERE, '..', 'app', 'assets'))

# Calligraphic t: broad nib, stem cut on the pen angle at the top, thin bar
# rising to the right, exit swash at the foot.
STEM = 'M102 64 L136 50 L136 176 Q160 178 172 158 L185 167 Q168 196 130 196 L102 190 Z'
BAR = 'M70 116 Q118 104 160 95 L162 104 Q120 113 72 124 Z'

# size -> (stem dilation, bar dilation, glyph scale)
VARIANTS = {
    16: (6.0, 22.0, 1.10),
    24: (5.0, 16.0, 1.08),
    32: (3.0, 10.0, 1.04),
    48: (1.5, 5.0, 1.00),
    64: (0.5, 2.0, 1.00),
    128: (0.0, 0.0, 1.00),
    256: (0.0, 0.0, 1.00),
}


def glyph(size):
    ds, db, sc = VARIANTS[size]
    stem = f'<path d="{STEM}" fill="{INK}" stroke="{INK}" stroke-width="{ds}" stroke-linejoin="round"/>'
    bar = f'<path d="{BAR}" fill="{INK}" stroke="{INK}" stroke-width="{db}" stroke-linejoin="round"/>'
    return f'''<g transform="translate(128,126) scale({sc}) translate(-128,-126)">
      {stem}
      {bar}
    </g>'''


def svg(px, key, bg=True):
    rect = f'<rect x="0" y="0" width="256" height="256" rx="56" fill="{BASE}"/>' if bg else ''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" viewBox="0 0 256 256">
      {rect}
      {glyph(key)}
    </svg>'''


def render(size, bg=True):
    """Render one size through librsvg, oversampled then reduced for clean edges."""
    os.makedirs(OUT, exist_ok=True)
    src = os.path.join(OUT, f'.src-{size}.svg')
    big = max(size * 4, 64)
    with open(src, 'w') as f:
        f.write(svg(big, size, bg))
    dst = os.path.join(OUT, f'tiana-{size}.png')
    subprocess.run(['magick', '-background', 'none', src, '-resize', f'{size}x{size}',
                    '-filter', 'Lanczos', dst], check=True)
    os.remove(src)
    return Image.open(dst).convert('RGBA')


def ico_container(frames):
    """frames: [(Image, use_png)] -> ICO bytes, each frame kept at its own size."""
    entries, blobs, offset = [], [], 6 + 16 * len(frames)
    for im, use_png in frames:
        w, h = im.size
        bio = BytesIO()
        if use_png:
            im.save(bio, 'PNG')
            data = bio.getvalue()
        else:
            im.save(bio, 'dib')
            data = bio.getvalue()
            data = data[:8] + struct.pack('<I', h * 2) + data[12:]
            row = ((w + 31) // 32) * 4
            data += b'\x00' * (row * h)  # AND mask: fully opaque, alpha does the work
        entries.append((w, h, len(data), offset))
        blobs.append(data)
        offset += len(data)
    out = BytesIO()
    out.write(struct.pack('<HHH', 0, 1, len(frames)))
    for (w, h, size, off) in entries:
        out.write(struct.pack('<BBBBHHII', w % 256, h % 256, 0, 0, 1, 32, size, off))
    for b in blobs:
        out.write(b)
    return out.getvalue()


def main():
    sizes = [16, 24, 32, 48, 64, 128, 256]
    imgs = {s: render(s) for s in sizes}

    ico = ico_container([(imgs[s], s >= 128) for s in sizes])
    os.makedirs(ASSETS, exist_ok=True)
    with open(os.path.join(ASSETS, 'icon.ico'), 'wb') as f:
        f.write(ico)

    imgs[256].save(os.path.join(ASSETS, 'icon.png'))
    imgs[64].save(os.path.join(ASSETS, 'icon-64.png'))
    imgs[32].save(os.path.join(ASSETS, 'tray.png'))

    for s in (16, 32, 256):
        imgs[s].save(os.path.join(OUT, f'logo-{s}.png'))

    print('ico bytes', len(ico), 'frames', len(sizes))
    for s in sizes:
        print(s, imgs[s].size)


if __name__ == '__main__':
    main()
