"""Generate the app icons: a shopping-list card (two ticked rows, one open, and a
barcode) on an orange gradient. Full-bleed so it works as a maskable icon; all
artwork stays inside the central safe zone. Drawn at 2048px and downsampled.

Run from the project folder:  python gen_icons.py
"""
from PIL import Image, ImageDraw, ImageFilter
import os

SS = 2048
NAVY = (11, 18, 32)
GREEN = (34, 197, 94)
WHITE = (255, 255, 255)
ORANGE_TOP = (251, 146, 60)
ORANGE_BOTTOM = (234, 88, 12)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(c1, c2):
    g = Image.new('RGBA', (SS, SS))
    d = ImageDraw.Draw(g)
    for y in range(SS):
        d.line([(0, y), (SS, y)], fill=lerp(c1, c2, y / SS) + (255,))
    return g


def drop_shadow(img, box, radius, offset, blur, alpha):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box, radius=radius, fill=alpha)
    m = m.filter(ImageFilter.GaussianBlur(blur))
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    sh.putalpha(m)
    img.alpha_composite(sh, (0, offset))


def barcode(d, x0, x1, y0, y1, color):
    widths = [3, 1, 2, 1, 1, 3, 1, 2, 2, 1, 3, 1, 1, 2, 1, 3]
    gaps = [1, 1, 1, 2, 1, 1, 2, 1, 1, 1, 1, 2, 1, 1, 1]
    u = (x1 - x0) / (sum(widths) + sum(gaps))
    x = x0
    for i, w in enumerate(widths):
        d.rectangle([x, y0, x + w * u, y1], fill=color)
        x += w * u + (gaps[i] if i < len(gaps) else 0) * u


def render():
    img = gradient(ORANGE_TOP, ORANGE_BOTTOM)
    card = [SS * 0.25, SS * 0.20, SS * 0.75, SS * 0.80]
    drop_shadow(img, card, SS * 0.05, int(SS * 0.02), SS * 0.03, 90)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(card, radius=SS * 0.05, fill=WHITE)

    # List rows: tick box + text line (two done, one still to buy)
    for i, done in enumerate((True, True, False)):
        cy = SS * (0.31 + i * 0.105)
        bs = SS * 0.055
        bx = SS * 0.31
        if done:
            d.rounded_rectangle([bx, cy - bs / 2, bx + bs, cy + bs / 2], radius=SS * 0.012, fill=GREEN)
            d.line([(bx + bs * 0.22, cy), (bx + bs * 0.43, cy + bs * 0.22), (bx + bs * 0.80, cy - bs * 0.24)],
                   fill=WHITE, width=int(SS * 0.013), joint='curve')
        else:
            d.rounded_rectangle([bx, cy - bs / 2, bx + bs, cy + bs / 2], radius=SS * 0.012,
                                outline=(148, 163, 184), width=int(SS * 0.008))
        line_color = (203, 213, 225) if done else (100, 116, 139)
        x_end = SS * (0.60 if i == 1 else 0.66)
        d.rounded_rectangle([SS * 0.40, cy - SS * 0.013, x_end, cy + SS * 0.013], radius=SS * 0.013, fill=line_color)

    barcode(d, SS * 0.31, SS * 0.69, SS * 0.62, SS * 0.73, NAVY)
    return img.convert('RGB')


def main():
    os.makedirs('icons', exist_ok=True)
    master = render()
    for size, path in ((512, 'icons/icon-512.png'), (192, 'icons/icon-192.png'), (180, 'icons/apple-touch-icon.png')):
        master.resize((size, size), Image.LANCZOS).save(path, optimize=True)
        print('saved', path)


if __name__ == '__main__':
    main()
