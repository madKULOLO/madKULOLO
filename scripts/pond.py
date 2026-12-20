from pathlib import Path
from sys import argv

from PIL import Image, ImageDraw, ImageSequence

WIDTH, HEIGHT = 320, 164
SCALE = 2


def make_pond():
    pond = Image.new("RGBA", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(pond)
    draw.ellipse((6, 8, 313, 155), fill="#102b3c")
    draw.ellipse((15, 13, 303, 150), fill="#133345")
    draw.ellipse((26, 19, 292, 144), fill="#15394a")
    draw.ellipse((46, 26, 272, 137), fill="#194050")
    draw.ellipse((76, 35, 245, 128), fill="#1b4554")

    for x, y, direction in ((24, 117, 1), (292, 104, -1), (39, 133, 1), (277, 129, -1)):
        for distance, height in ((0, 15), (3, 21), (7, 11)):
            base = x + direction * distance
            tip = base + direction * 3
            draw.line((base, y, base, y - 6, tip, y - height), fill="#365958")
            draw.rectangle((tip, y - height, tip + 1, y - height + 3), fill="#786f55")

    for x, y in ((51, 56), (260, 43), (233, 124), (72, 124)):
        draw.pieslice((x + 1, y + 2, x + 19, y + 11), 18, 328, fill="#173844")
        draw.pieslice((x, y, x + 17, y + 9), 18, 328, fill="#3c665e")
        draw.line((x + 4, y + 6, x + 11, y + 6), fill="#2a524e")
    return pond


def gif_frame(scene):
    frame = scene.convert("RGB").quantize(colors=255)
    transparent = scene.getchannel("A").point(lambda alpha: 255 if alpha == 0 else 0)
    frame.paste(255, mask=transparent)
    return frame


def render(source, destination, still=None):
    pond = make_pond()
    frames, durations = [], []
    with Image.open(source) as koi:
        if koi.format != "GIF" or not 1 < koi.n_frames <= 240 or max(koi.size) > 1024:
            raise ValueError("Unexpected koi animation")
        for frame in ImageSequence.Iterator(koi):
            fish = frame.convert("RGBA")
            fish.thumbnail((185, 140), Image.Resampling.NEAREST)
            scene = pond.copy()
            scene.alpha_composite(fish, ((WIDTH - fish.width) // 2, (HEIGHT - fish.height) // 2))
            scene = scene.resize((WIDTH * SCALE, HEIGHT * SCALE), Image.Resampling.NEAREST)
            if still is not None and not frames:
                scene.save(still)
            frames.append(gif_frame(scene))
            durations.append(frame.info.get("duration") or 70)
    Path(destination).parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        destination, save_all=True, append_images=frames[1:], duration=durations,
        loop=0, disposal=2, transparency=255, background=255, optimize=False,
    )


if __name__ == "__main__":
    render(*argv[1:])
