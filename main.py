"""Write the bundled loaf.jpg verbatim to <output>/entry.png after validating."""
import os
ENTRY_NAME = "u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7"
import struct

def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "loaf.jpg")
    with open(src, "rb") as f:
        data = f.read()
    if len(data) < 2 or data[0] != 0xFF or data[1] != 0xD8:
        raise ValueError("bad JPEG start marker")
    if len(data) < 2 or data[-2] != 0xFF or data[-1] != 0xD9:
        raise ValueError("bad JPEG end marker")
    if len(data) > 1048576:
        raise ValueError("too large")
    height = width = None
    i = 2
    n = len(data)
    while i < n - 1:
        if data[i] != 0xFF:
            raise ValueError("expected FF")
        marker = data[i + 1]
        if marker in (0xC0, 0xC2):
            h = struct.unpack(">H", data[i + 5 : i + 7])[0]
            w = struct.unpack(">H", data[i + 7 : i + 9])[0]
            height, width = h, w
            break
        elif marker == 0xD9:
            i += 2
            break
        elif marker == 0xD8:
            i += 2
            continue
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            i += 2
            continue
        else:
            if i + 3 >= n:
                raise ValueError("truncated marker length")
            seglen = struct.unpack(">H", data[i + 2 : i + 4])[0]
            i += 2 + seglen
    if height is None or width is None:
        raise ValueError("missing SOF")
    if height > 1024 or width > 1024:
        raise ValueError("too large dimensions")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)
    best = "/output/entry.png"
    if os.path.abspath(out_dir) != os.path.abspath("/output"):
        try:
            os.makedirs("/output", exist_ok=True)
            with open(best, "wb") as f:
                f.write(data)
        except Exception:
            pass
    print(f"{out_path} {len(data)} {width}x{height}")

if __name__ == "__main__":
    main()