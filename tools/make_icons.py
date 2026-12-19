from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = 1024


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def main():
    img = Image.new("RGB", (S, S), "#7a1f2b")
    d = ImageDraw.Draw(img)
    # background gradient
    for y in range(S):
        for_x = y / (S - 1)
        top = (143, 39, 51)
        bottom = (94, 22, 32)
        c = lerp(top, bottom, for_x)
        d.line([(0, y), (S, y)], fill=c)
    # mask rounded corners
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=208, fill=255)
    img.putalpha(mask)

    d = ImageDraw.Draw(img)
    d.ellipse([176, 140, 848, 812], fill="#6a1722")
    # left page
    left = [(208, 288), (512, 348), (512, 784), (208, 724)]
    right = [(816, 288), (512, 348), (512, 784), (816, 724)]
    d.polygon(left, fill="#fffaf0")
    d.polygon(right, fill="#f8eedb")
    # subtle page shadow / fold
    d.line([(512, 348), (512, 784)], fill="#c9b38b", width=20)
    # writing lines
    for i in range(3):
        y = 392 + i * 84
        d.line([(268, y - 20), (432, y + 2)], fill="#9c7e51", width=17)
        d.line([(592, y + 2), (756, y - 20)], fill="#9c7e51", width=17)
    # gold seal with plus: history timeline marker
    d.ellipse([676, 212, 868, 404], fill="#d9a441")
    d.line([(772, 266), (772, 350)], fill="#7a1f2b", width=18)
    d.line([(730, 308), (814, 308)], fill="#7a1f2b", width=18)
    # text
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\simkai.ttf", 148)
    except OSError:
        font = ImageFont.load_default()
    text = "纲要"
    bbox = d.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    d.text(((S - tw) / 2, 804), text, font=font, fill="#f3e3c2")

    for size, name in [(512, "icon-512.png"), (192, "icon-192.png"), (180, "icon-180.png")]:
        img.resize((size, size), Image.LANCZOS).save(ROOT / name)
    print("icons written")


if __name__ == "__main__":
    main()
