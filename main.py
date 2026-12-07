"""Display a welcome message made of animated particles."""

import math
import os
import random
import time
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageTk


TITLE = "Welcome to Agent world"
GREETING_LINES = ("Hello, Welcome to", "Agent World!")
FRAME_MS = 24

#test_for git blame

@dataclass(slots=True)
class GlyphDot:
    item: int
    x: float
    y: float
    start_x: float
    start_y: float
    radius: float
    delay: float
    bend: float
    dx: float = 0.0
    dy: float = 0.0


@dataclass(slots=True)
class FloatingDot:
    item: int
    x: float
    y: float
    radius: float
    speed: float
    phase: float


def make_background(width, height):
    preview_width, preview_height = 200, 120
    colors = []
    for row in range(preview_height):
        y = row / preview_height
        for column in range(preview_width):
            x = column / preview_width
            teal = math.exp(-17 * (x - 0.24) ** 2 - 9 * (y - 0.43) ** 2)
            violet = math.exp(-12 * (x - 0.79) ** 2 - 12 * (y - 0.63) ** 2)
            colors.append((
                round(4 + 3 * teal + 17 * violet),
                round(7 + 18 * teal + 8 * violet),
                round(17 + 22 * teal + 27 * violet),
            ))
    background = Image.new("RGB", (preview_width, preview_height))
    background.putdata(colors)
    return background.resize((width, height), Image.Resampling.BICUBIC)


def make_text_mask(width, height, scale):
    mask = Image.new("L", (width, height))
    draw = ImageDraw.Draw(mask)
    font_path = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "segoeuib.ttf"
    line_metrics = []

    for message, font_size in zip(GREETING_LINES, (76, 119)):
        size = max(1, round(font_size * scale))
        font = (ImageFont.truetype(str(font_path), size) if font_path.is_file()
                else ImageFont.load_default(size=size))
        left, top, right, bottom = font.getbbox(message)
        line_metrics.append((message, font, left, top, right - left, bottom - top))

    gap = 25 * scale
    block_height = sum(line[-1] for line in line_metrics) + gap
    y = (height - block_height) / 2
    for message, font, left, top, line_width, line_height in line_metrics:
        draw.text((round((width - line_width) / 2 - left), round(y - top)),
                  message, font=font, fill=255)
        y += line_height + gap
    return mask


def particle_color(x_fraction, rng):
    blend = min(1.0, max(0.0, (x_fraction - 0.14) / 0.72))
    brightness = rng.uniform(0.64, 1.02)
    cyan, lavender = (140, 247, 255), (204, 174, 255)
    rgb = [min(255, round((left + (right - left) * blend) * brightness))
           for left, right in zip(cyan, lavender)]
    return "#{:02x}{:02x}{:02x}".format(*rgb)


class WelcomeWindow:
    def __init__(self, root):
        self.root = root
        root.title(TITLE)
        root.minsize(480, 300)
        width = min(1080, round(root.winfo_screenwidth() * 0.88))
        height = min(640, round(root.winfo_screenheight() * 0.82))
        x = (root.winfo_screenwidth() - width) // 2
        y = (root.winfo_screenheight() - height) // 2
        root.geometry(f"{width}x{height}+{x}+{y}")

        self.canvas = tk.Canvas(root, bg="#040711", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.background = None
        self.glyph_dots = []
        self.floating_dots = []
        self.pointer = None
        self.resize_job = None
        self.started_at = None
        self.width = width
        self.height = height
        self.scale = 1

        self.canvas.bind("<Configure>", self.on_resize)
        self.canvas.bind("<Motion>", self.on_motion)
        self.canvas.bind("<Leave>", self.on_leave)
        root.bind("<space>", self.replay)
        root.bind("<Escape>", self.close)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.frame_job = root.after(0, self.animate)

    def on_resize(self, _event):
        if self.resize_job is not None:
            self.root.after_cancel(self.resize_job)
        self.resize_job = self.root.after(90, self.build_scene)

    def on_motion(self, event):
        self.pointer = (event.x, event.y)

    def on_leave(self, _event):
        self.pointer = None

    def replay(self, _event=None):
        self.started_at = time.perf_counter()

    def close(self, _event=None):
        self.root.after_cancel(self.frame_job)
        if self.resize_job is not None:
            self.root.after_cancel(self.resize_job)
        self.root.destroy()

    def build_scene(self):
        self.resize_job = None
        self.width = self.canvas.winfo_width()
        self.height = self.canvas.winfo_height()
        self.scale = min(self.width / 1080, self.height / 640)
        self.canvas.delete("all")
        self.background = ImageTk.PhotoImage(make_background(self.width, self.height))
        self.canvas.create_image(0, 0, image=self.background, anchor="nw")

        rng = random.Random(2026)
        self.floating_dots.clear()
        for _ in range(120):
            color = rng.choice(("#2b4966", "#284253", "#494064", "#405873"))
            item = self.canvas.create_oval(0, 0, 0, 0, fill=color, outline="")
            self.floating_dots.append(FloatingDot(
                item, rng.uniform(0, self.width), rng.uniform(0, self.height),
                rng.uniform(0.55, 1.4), rng.uniform(3, 13), rng.uniform(0, math.tau),
            ))

        mask = make_text_mask(self.width, self.height, self.scale)
        left, top, right, bottom = mask.getbbox()
        pixels = mask.load()
        spacing = max(2, round(3.3 * self.scale))
        self.glyph_dots.clear()
        for row, y in enumerate(range(top, bottom, spacing)):
            for x in range(left + row % 2 * (spacing // 2), right, spacing):
                if pixels[x, y] < 150:
                    continue
                angle = rng.uniform(0, math.tau)
                distance = rng.uniform(0.24, 0.73)
                start_x = self.width * (0.5 + distance * math.cos(angle))
                start_y = self.height * (0.5 + distance * math.sin(angle))
                color = particle_color(x / self.width, rng)
                item = self.canvas.create_oval(0, 0, 0, 0, fill=color, outline="")
                self.glyph_dots.append(GlyphDot(
                    item, x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5),
                    start_x, start_y, spacing * rng.uniform(0.28, 0.41),
                    rng.uniform(0, 0.70), self.height * rng.uniform(-0.25, 0.25),
                ))

        if self.started_at is None:
            self.replay()

    def place_dot(self, item, x, y, radius):
        self.canvas.coords(item, x - radius, y - radius, x + radius, y + radius)

    def animate(self):
        if self.started_at is not None:
            self.draw_frame(time.perf_counter() - self.started_at)
        self.frame_job = self.root.after(FRAME_MS, self.animate)

    def draw_frame(self, elapsed):
        for dot in self.floating_dots:
            x = dot.x + 10 * math.sin(elapsed * 0.3 + dot.phase)
            y = (dot.y - elapsed * dot.speed) % self.height
            self.place_dot(dot.item, x, y, dot.radius)

        reach = max(48, 90 * self.scale)
        for dot in self.glyph_dots:
            progress = min(1.0, max(0.0, (elapsed - dot.delay) / 2.0))
            remaining = (1 - progress) ** 3
            x = dot.x + (dot.start_x - dot.x) * remaining
            y = dot.y + (dot.start_y - dot.y) * remaining
            if progress < 1:
                y += dot.bend * math.sin(math.pi * progress) * (1 - progress)

            push_x = push_y = 0.0
            if self.pointer is not None:
                dx, dy = x - self.pointer[0], y - self.pointer[1]
                distance_squared = dx * dx + dy * dy
                if 0 < distance_squared < reach * reach:
                    distance = math.sqrt(distance_squared)
                    strength = 0.45 * (1 - distance / reach) ** 2 * reach / distance
                    push_x, push_y = dx * strength, dy * strength

            dot.dx += (push_x - dot.dx) * 0.2
            dot.dy += (push_y - dot.dy) * 0.2
            self.place_dot(dot.item, x + dot.dx, y + dot.dy,
                           dot.radius * (0.65 + 0.35 * (1 - remaining)))


def main():
    root = tk.Tk()
    WelcomeWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
