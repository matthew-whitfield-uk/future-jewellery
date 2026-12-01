#!/usr/bin/env python3
"""Lay studio stills out as contact sheets.

    python tools/studio/contact_sheet.py models/monolith/variants

Reads notes.json (name, one line, follows or departure) and each variant's
weight file, and writes into <folder>/studio/:

    contact-sheet[-round-N].jpg   every variant of a round, hero view
    contact-sheet[-round-N]-dark.jpg   the same on the dark studio, if shot
    on-hand[-round-N].jpg         every variant of a round worn on the mannequin hand
    <variant>-sheet.jpg           three views of one variant
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

INK, MUTED, PAPER = (32, 32, 34), (112, 112, 116), (241, 240, 237)
ACCENT = (176, 84, 40)


def still(folder, stem):
    """A studio still, as shot (PNG) or as kept in the repo (JPEG)."""
    for ext in ("png", "jpg"):
        path = folder / "studio" / f"{stem}.{ext}"
        if path.exists():
            return Image.open(path).convert("RGB")
    raise FileNotFoundError(f"no studio still for {stem}")


def font(px, bold=False):
    for name in (("DejaVuSans-Bold.ttf",) if bold else ()) + ("DejaVuSans.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            continue
    return ImageFont.load_default(size=px)


def wrap(draw, text, fnt, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line]


def sheet(folder, notes, weights, suffix, dark, keys=None, name="contact-sheet", view="hero"):
    cell, cols, label = 760, 3, 190
    keys = keys or list(notes)
    rows = -(-len(keys) // cols)
    paper, ink, muted = ((16, 17, 19), (236, 236, 238), (150, 150, 156)) if dark else (PAPER, INK, MUTED)
    img = Image.new("RGB", (cols * cell, rows * (cell + label)), paper)
    draw = ImageDraw.Draw(img)
    for i, key in enumerate(keys):
        x, y = (i % cols) * cell, (i // cols) * (cell + label)
        shot = still(folder, f"{key}-{view}{suffix}").resize((cell, cell), Image.LANCZOS)
        img.paste(shot, (x, y))
        n = notes[key]
        ty = y + cell + 14
        draw.text((x + 28, ty), f"{i + 1}  {n['name']}", fill=ink, font=font(40, True))
        tag = f"{weights[key]:.1f} g" + ("   DEPARTURE" if n["status"] == "departure" else "")
        draw.text((x + cell - 28 - draw.textlength(tag, font=font(26)), ty + 12), tag,
                  fill=ACCENT if n["status"] == "departure" else muted, font=font(26))
        for k, line in enumerate(wrap(draw, n["line"], font(25), cell - 56)[:3]):
            draw.text((x + 28, ty + 62 + k * 33), line, fill=muted, font=font(25))
    out = folder / "studio" / f"{name}{suffix}.jpg"
    img.save(out, quality=90)
    return out


def strip(folder, key, note, weight, views=("hero", "front", "top")):
    cell, head = 700, 96
    img = Image.new("RGB", (3 * cell, cell + head), PAPER)
    draw = ImageDraw.Draw(img)
    draw.text((28, 24), note["name"], fill=INK, font=font(44, True))
    draw.text((28 + draw.textlength(note["name"], font=font(44, True)) + 24, 38),
              f"{weight:.1f} g in 925   ·   {note['line']}", fill=MUTED, font=font(24))
    for i, view in enumerate(views):
        shot = still(folder, f"{key}-{view}").resize((cell, cell), Image.LANCZOS)
        img.paste(shot, (i * cell, head))
    out = folder / "studio" / f"{key}-sheet.jpg"
    img.save(out, quality=88)
    return out


def main():
    folder = Path(sys.argv[1])
    notes = json.loads((folder / "notes.json").read_text())
    weights = {k: json.loads((folder / f"{k}.weight.json").read_text())["weight_g"] for k in notes}
    rounds = sorted({n.get("round", 1) for n in notes.values()})
    for r in rounds:
        keys = [k for k, n in notes.items() if n.get("round", 1) == r]
        tag = "" if r == 1 else f"-round-{r}"
        print(sheet(folder, notes, weights, "", False, keys, f"contact-sheet{tag}"))
        if list((folder / "studio").glob(f"{keys[0]}-hero-dark.*")):
            print(sheet(folder, notes, weights, "-dark", True, keys, f"contact-sheet{tag}"))
        if list((folder / "studio").glob(f"{keys[0]}-wornclose.*")):
            print(sheet(folder, notes, weights, "", False, keys, f"on-hand{tag}", "wornclose"))
        worn = bool(list((folder / "studio").glob(f"{keys[0]}-worn.*")))
        for key in keys:
            views = ("hero", "wornclose", "worn") if worn else ("hero", "front", "top")
            print(strip(folder, key, notes[key], weights[key], views))


if __name__ == "__main__":
    main()
