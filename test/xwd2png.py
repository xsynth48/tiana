#!/usr/bin/env python3
"""Convert an XWD dump (xwd -root) to PNG with the standard library only."""
import struct, sys, zlib

def main(src, dst):
    data = open(src, 'rb').read()
    hdr = struct.unpack('>25I', data[:100])
    header_size, version = hdr[0], hdr[1]
    depth, width, height = hdr[3], hdr[4], hdr[5]
    byte_order, bpp = hdr[7], hdr[11]
    bytes_per_line = hdr[12]
    red_mask, green_mask, blue_mask = hdr[14], hdr[15], hdr[16]
    ncolors = hdr[19]
    off = header_size
    pix = data[off:off + bytes_per_line * height]
    order = 'little' if byte_order == 0 else 'big'
    step = bpp // 8

    def shift(mask):
        if not mask:
            return 0, 0
        s = 0
        while not (mask >> s) & 1:
            s += 1
        v = mask >> s
        n = 0
        while (v >> n) & 1:
            n += 1
        return s, n

    rs, rn = shift(red_mask); gs, gn = shift(green_mask); bs, bn = shift(blue_mask)
    rows = []
    for y in range(height):
        line = pix[y * bytes_per_line:(y + 1) * bytes_per_line]
        row = bytearray(b'\x00')
        for x in range(width):
            chunk = line[x * step:(x + 1) * step]
            v = int.from_bytes(chunk, order)
            r = ((v & red_mask) >> rs) * 255 // ((1 << rn) - 1) if rn else 0
            g = ((v & green_mask) >> gs) * 255 // ((1 << gn) - 1) if gn else 0
            b = ((v & blue_mask) >> bs) * 255 // ((1 << bn) - 1) if bn else 0
            row += bytes((r, g, b))
        rows.append(bytes(row))
    raw = b''.join(rows)

    def chunk(tag, payload):
        return (struct.pack('>I', len(payload)) + tag + payload +
                struct.pack('>I', zlib.crc32(tag + payload) & 0xffffffff))

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 6))
    png += chunk(b'IEND', b'')
    open(dst, 'wb').write(png)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
