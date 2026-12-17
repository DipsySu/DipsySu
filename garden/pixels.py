"""Small integer-grid SVG primitives. Keep type and sprites font-independent."""

from itertools import groupby


class Canvas:
    def __init__(self):
        self.items = []

    def box(self, x, y, width, height, color):
        if width > 0 and height > 0:
            self.items.append(
                f'<path fill="#{color}" d="M{x} {y}h{width}v{height}h-{width}Z"/>'
            )

    def disk(self, x, y, r, color):
        rows = []
        for j in range(-r, r + 1):
            n = round(((r + 0.15) ** 2 - j * j) ** 0.5)
            rows.append(f"M{x - n} {y + j}h{2 * n + 1}v1H{x - n}Z")
        self.items.append(f'<path fill="#{color}" d="{"".join(rows)}"/>')

    def sprite(self, x, y, rows, colors, scale=1):
        # Horizontal runs of the same color share one SVG path.
        strokes = {}
        for j, row in enumerate(rows):
            i = 0
            for ch, run in groupby(row):
                w = len(list(run)) * scale
                if ch in colors:
                    strokes.setdefault(colors[ch], []).append(
                        f"M{x + i} {y + j * scale}h{w}v{scale}h-{w}Z"
                    )
                i += w
        for color, paths in strokes.items():
            self.items.append(f'<path fill="#{color}" d="{"".join(paths)}"/>')

    def label(self, x, y, text, color, scale=1):
        rows = ["" for _ in range(7)]
        for char in text:
            for i, mask in enumerate(FONT[char]):
                rows[i] += f"{mask:05b}0"
        self.sprite(x, y, rows, {"1": color}, scale)

    def __str__(self):
        return "\n".join(self.items)


# One 5-bit mask per row.
FONT = {
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 2, 4, 8, 31),
    "3": (30, 1, 1, 14, 1, 1, 30),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 16, 30, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 2, 12),
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (15, 16, 16, 16, 16, 16, 15),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (15, 16, 16, 23, 17, 17, 15),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 25, 21, 19, 19, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 21, 10),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    " ": (0,) * 7,
    ",": (0, 0, 0, 0, 0, 4, 8),
    "-": (0, 0, 0, 31, 0, 0, 0),
}
