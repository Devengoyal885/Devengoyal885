from PIL import Image, ImageDraw, ImageSequence, ImageFilter
import math

SRC = "photo.png"
OUT = "avatar-generate.gif"
SIZE = 300
FRAMES = 18
HOLD_FRAMES = 6
RING_R = SIZE // 2 - 8

def circle_mask(size):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    return m

def pixelate(img, factor):
    if factor <= 1:
        return img
    w, h = img.size
    small = img.resize((max(1, w // factor), max(1, h // factor)), Image.NEAREST)
    return small.resize((w, h), Image.NEAREST)

def ring(draw, progress, color=(34, 211, 238)):
    bbox = (8, 8, SIZE - 8, SIZE - 8)
    draw.arc(bbox, -90, -90 + 360 * progress, fill=color, width=5)

def main():
    src = Image.open(SRC).convert("RGBA").resize((SIZE, SIZE))
    mask = circle_mask(SIZE)
    src.putalpha(mask)

    frames = []
    # Phase 1: pixelated → sharp (8 frames)
    for i in range(8):
        factor = max(1, int(24 * (1 - i / 7)))
        img = pixelate(src, factor)
        d = ImageDraw.Draw(img)
        ring(d, (i + 1) / 8)
        frames.append(img)

    # Phase 2: scan line reveal (6 frames)
    sharp = src.copy()
    for i in range(6):
        y = int(SIZE * (i + 1) / 6)
        img = sharp.copy()
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, SIZE, y), fill=(0, 0, 0, 0))
        d.line((0, y, SIZE, y), fill=(34, 211, 238, 255), width=3)
        ring(d, 1.0)
        frames.append(img)

    # Phase 3: hold
    for _ in range(HOLD_FRAMES):
        frames.append(sharp.copy())

    frames[0].save(OUT, save_all=True, append_images=frames[1:],
                   duration=120, loop=0, disposal=2)

if __name__ == "__main__":
    main()
