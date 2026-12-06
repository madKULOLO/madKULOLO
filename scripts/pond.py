from pathlib import Path
from random import Random
from sys import argv

from PIL import Image, ImageDraw, ImageSequence


LETTERS = {
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
}
WIDTH, HEIGHT = 320, 186


def make_pond():
    canvas = Image.new("RGBA", (WIDTH, HEIGHT), "#091321")
    draw = ImageDraw.Draw(canvas)
    rng = Random(21)
    draw.rounded_rectangle((1, 1, 318, 184), radius=9, fill="#0d1b2b", outline="#263e4d")
    draw.ellipse((6, 43, 313, 184), fill="#102b3c")
    draw.ellipse((19, 51, 300, 175), fill="#15394a")
    draw.ellipse((44, 58, 275, 168), fill="#194050")
    draw.ellipse((75, 65, 244, 159), fill="#1b4554")
    for _ in range(67):
        x, y = rng.randrange(26, 294), rng.randrange(55, 175)
        if ((x - 160) / 136) ** 2 + ((y - 112) / 62) ** 2 < 1:
            draw.line((x, y, x + rng.randrange(3, 12), y), fill=rng.choice(("#244c58", "#28535e", "#173e50")))
    for x, y, direction in ((23, 143, 1), (290, 129, -1), (39, 163, 1), (276, 153, -1)):
        for distance, height in ((0, 15), (3, 21), (7, 11)):
            base = x + direction * distance
            tip = base + direction * 3
            draw.line((base, y, base, y - 6, tip, y - height), fill="#315456", width=1)
            draw.rectangle((tip, y - height, tip + 1, y - height + 3), fill="#64725e")
    for x, y in ((51, 88), (259, 75), (235, 146), (71, 151)):
        draw.pieslice((x, y, x + 17, y + 9), 18, 328, fill="#34605b")
        draw.line((x + 3, y + 7, x + 12, y + 7), fill="#264e4c")
    draw.rounded_rectangle((94, 13, 226, 43), radius=4, fill="#172331", outline="#69483a")
    draw.line((99, 44, 221, 44), fill="#312e37")
    for index, letter in enumerate("madKULOLO"):
        for y, row in enumerate(LETTERS[letter]):
            for x, on in enumerate(row):
                if on == "1":
                    left, top = 107 + 12 * index + 2 * x, 20 + 2 * y
                    draw.rectangle((left, top, left + 1, top + 1), fill="#ffd28c")
    for x, y in ((76, 26), (242, 25)):
        draw.line((x - 2, y, x + 2, y), fill="#d79256")
        draw.line((x, y - 2, x, y + 2), fill="#d79256")
    return canvas


def render(source, destination):
    pond = make_pond()
    frames, durations = [], []
    with Image.open(source) as koi:
        if koi.format != "GIF" or not 1 < koi.n_frames <= 240 or max(koi.size) > 1024:
            raise ValueError("Unexpected koi animation")
        for index, frame in enumerate(ImageSequence.Iterator(koi)):
            scene = pond.copy()
            fish = frame.convert("RGBA")
            fish.thumbnail((185, 162), Image.Resampling.NEAREST)
            left = (WIDTH - fish.width) // 2
            top = 38 + (148 - fish.height) // 2
            bounds = fish.getchannel("A").getbbox()
            if bounds:
                x = left + bounds[0]
                y = top + (bounds[1] + bounds[3]) // 2
                draw = ImageDraw.Draw(scene)
                for offset in (0, 5, 10):
                    travel = (index + offset) % 15
                    reach = 4 + travel
                    spread = 2 + travel // 3
                    shade = (43 - travel, 89 - travel * 2, 98 - travel * 2)
                    draw.line(
                        [(x - reach - 3, y - spread), (x - reach, y - 1),
                         (x - reach, y + 1), (x - reach - 3, y + spread)],
                        fill=shade,
                    )
            scene.alpha_composite(fish, (left, top))
            frames.append(scene.resize((WIDTH * 2, HEIGHT * 2), Image.Resampling.NEAREST).convert("RGB"))
            durations.append(frame.info.get("duration") or 70)
    Path(destination).parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(destination, save_all=True, append_images=frames[1:], duration=durations, loop=0, disposal=1, optimize=True)


if __name__ == "__main__":
    render(*argv[1:])
