import os
import struct
import subprocess

ICON_DIR = "CloudLyric/Assets.xcassets/AppIcon.appiconset"
PNG_PATH = os.path.join(ICON_DIR, "AppIcon.png")
BMP_PATH = os.path.join(ICON_DIR, "AppIcon.bmp")


def write_bmp(path, width, height, pixel_rows_bottom_up):
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    stride = width * 3
    if stride % 4:
        stride += 4 - stride % 4
    image_size = stride * height
    header = b"BM" + struct.pack("<IHHI", 54 + image_size, 0, 0, 54)
    dib = struct.pack("<IiiHHIIiiII", 40, width, height, 1, 24, 0, image_size, 2835, 2835, 0, 0)
    with open(path, "wb") as handle:
        handle.write(header)
        handle.write(dib)
        for row in pixel_rows_bottom_up:
            handle.write(row)
            padding = stride - width * 3
            if padding:
                handle.write(b"\x00" * padding)


def build_rows(width, height):
    top = (16, 14, 24)
    bottom = (48, 38, 63)
    rows = []
    for y in range(height):
        t = y / (height - 1)
        rgb = bytes(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        rows.append(bytearray(rgb * width))

    bars = [(0.46, 0.20), (0.78, 0.36), (0.94, 0.52), (0.70, 0.68), (0.52, 0.84)]
    bar_width = 56
    accent = bytes((255, 138, 108))
    for fraction_height, fraction_x in bars:
        center_x = int(width * fraction_x)
        bar_height = int(height * fraction_height)
        start_y = (height - bar_height) // 2
        begin = (center_x - bar_width // 2) * 3
        finish = begin + bar_width * 3
        fill = accent * bar_width
        for y in range(start_y, start_y + bar_height):
            rows[y][begin:finish] = fill
    return rows


def main():
    if os.path.exists(PNG_PATH) and os.path.getsize(PNG_PATH) > 1000:
        print("icon present, keeping it")
        return

    width = height = 1024
    rows = build_rows(width, height)
    # BMP 像素按 BGR 存储且自下而上。
    bgr_rows = []
    for row in rows:
        swapped = bytearray(len(row))
        swapped[0::3] = row[2::3]
        swapped[1::3] = row[1::3]
        swapped[2::3] = row[0::3]
        bgr_rows.append(swapped)
    write_bmp(BMP_PATH, width, height, bgr_rows)

    subprocess.run(["sips", "-s", "format", "png", BMP_PATH, "--out", PNG_PATH], check=True, capture_output=True)
    os.remove(BMP_PATH)
    print("generated placeholder icon")


if __name__ == "__main__":
    main()
