"""Generate PWA icons (flag on green) using only the Python stdlib."""
import struct, zlib


def write_png(path, size, pixel_fn):
    raw = b""
    for y in range(size):
        row = bytearray(b"\x00")
        for x in range(size):
            row += bytes(pixel_fn(x, y))
        raw += row

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data)))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


GREEN = (46, 125, 50, 255)
DARK = (27, 94, 32, 255)
WHITE = (250, 250, 250, 255)
RED = (211, 47, 47, 255)


def make_icon(size):
    s = float(size)
    pole_x0, pole_x1 = 0.44 * s, 0.485 * s
    pole_y0, pole_y1 = 0.16 * s, 0.80 * s
    flag_y0, flag_y1 = 0.16 * s, 0.42 * s
    flag_x1 = 0.78 * s
    hole_cx, hole_cy = 0.4625 * s, 0.82 * s
    hole_rx, hole_ry = 0.16 * s, 0.05 * s

    def px(x, y):
        # hole (ellipse) under the pole
        dx, dy = (x - hole_cx) / hole_rx, (y - hole_cy) / hole_ry
        if dx * dx + dy * dy <= 1.0:
            return DARK
        # pole
        if pole_x0 <= x <= pole_x1 and pole_y0 <= y <= pole_y1:
            return WHITE
        # triangular flag pointing right
        if flag_y0 <= y <= flag_y1 and x >= pole_x1:
            t = (y - flag_y0) / (flag_y1 - flag_y0)
            edge = pole_x1 + (flag_x1 - pole_x1) * (1 - abs(2 * t - 1))
            if x <= edge:
                return RED
        return GREEN

    return px


for size, name in [(180, "icon-180.png"), (512, "icon-512.png")]:
    write_png(name, size, make_icon(size))
    print("wrote", name)
