import os
import struct
import zlib

PATH = "CloudLyric/Assets.xcassets/AppIcon.appiconset/AppIcon.png"


def chunk(tag, data):
    return tag + struct.pack(">I", len(data)) + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def main():
    if os.path.exists(PATH) and os.path.getsize(PATH) > 1000:
        print("icon present, keeping it")
        return

    width = height = 1024
    top = (16, 14, 24)
    bottom = (48, 38, 63)
    rows = []
    for y in range(height):
        t = y / (height - 1)
        color = bytes(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        rows.append(bytearray(color * width))

    bars = [(0.46, 0.20), (0.78, 0.36), (0.94, 0.52), (0.70, 0.68), (0.52, 0.84)]
    bar_width = 56
    accent = bytes((255, 138, 108))
    for fraction_height, fraction_x in bars:
        center_x = int(width * fraction_x)
        bar_height = int(height * fraction_height)
        start_y = (height - bar_height) // 2
        fill = bytearray(accent * bar_width)
        for y in range(start_y, start_y + bar_height):
            rows[y][center_x - bar_width // 2 : center_x + bar_width // 2] = fill

    raw = b"".join(b"\x00" + bytes(row) for row in rows)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")

    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(PATH, "wb") as handle:
        handle.write(png)
    print("generated placeholder icon")


if __name__ == "__main__":
    main()
