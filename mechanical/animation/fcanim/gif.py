"""Numbered PNG frames -> optimised, looping animated GIF (Pillow only, no FreeCAD).

    python3 -m fcanim.gif FRAMES_DIR OUT.gif [--width 800] [--frame-ms 80] ...

Frames are found by their number (frame_00012.png sorts after frame_00011.png whatever
the padding). The crop box is the union of the non-background area of all frames, so
it is the same for every frame. Frames are resized with Lanczos, a caption band is drawn
from meta.json (step description + measurements with units), one adaptive palette is
built from a sample of all frames and used for every frame (stable colours, no
flicker), and pauses become longer frame durations instead of repeated frames.
"""
import argparse
import json
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

FONT_CANDIDATES = ("DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                   "LiberationSans-Regular.ttf", "Arial.ttf")
BOLD_CANDIDATES = ("DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                   "LiberationSans-Bold.ttf", "Arial Bold.ttf")


def font(size, bold=False):
    for f in (BOLD_CANDIDATES if bold else FONT_CANDIDATES):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def discover(frames_dir, pattern=r"(\d+)\.png$"):
    """PNG files in frames_dir ordered by the number in their name."""
    rx = re.compile(pattern)
    found = []
    for p in Path(frames_dir).iterdir():
        m = rx.search(p.name)
        if m:
            found.append((int(m.group(1)), p))
    return [p for _, p in sorted(found)]


def content_box(paths, background=(255, 255, 255), pad=12, threshold=8):
    """Union of the non-background bounding boxes of all frames (+ padding)."""
    box = None
    size = None
    for p in paths:
        im = Image.open(p).convert("RGB")
        size = im.size
        diff = ImageChops.difference(im, Image.new("RGB", im.size, background)).convert("L")
        bb = diff.point(lambda v: 255 if v > threshold else 0).getbbox()
        if bb:
            box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]),
                                          max(box[2], bb[2]), max(box[3], bb[3]))
    if box is None:
        return (0, 0) + size
    return (max(0, box[0] - pad), max(0, box[1] - pad), min(size[0], box[2] + pad), min(size[1], box[3] + pad))


def caption_lines(frame, title=None):
    lines = []
    if title:
        lines.append(("title", title))
    lines.append(("step", frame.get("description", "")))
    ms = [m["text"] for m in frame.get("measures", []) if m.get("text")]
    if ms:
        lines.append(("measure", "   ".join(ms)))
    return lines


def draw_caption(im, lines, scale=1.0, colors=None):
    """New image: im with a white caption band below it."""
    colors = colors or {"title": (30, 30, 30), "step": (20, 70, 140), "measure": (70, 70, 70)}
    sizes = {"title": round(17 * scale), "step": round(17 * scale), "measure": round(14 * scale)}
    fonts = {k: font(v, bold=(k != "measure")) for k, v in sizes.items()}
    gap = round(7 * scale)
    band = gap * 2 + sum(sizes[k] + gap for k, _ in lines)
    out = Image.new("RGB", (im.width, im.height + band), (255, 255, 255))
    out.paste(im, (0, 0))
    d = ImageDraw.Draw(out)
    d.line([(gap, im.height + 1), (im.width - gap, im.height + 1)], fill=(205, 205, 205), width=1)
    y = im.height + gap + 2
    for k, s in lines:
        f = fonts[k]
        while d.textlength(s, font=f) > im.width - 2 * gap and len(s) > 4:
            s = s[:-2].rstrip() + "…" if not s.endswith("…") else s[:-3].rstrip() + "…"
        d.text((gap * 2, y), s, font=f, fill=colors[k])
        y += sizes[k] + gap
    return out


def make_gif(frames_dir, out, width=800, frame_ms=80, captions=True, title=None, crossfade=0,
             colors=256, sample_every=6, background=(255, 255, 255), pad=14, meta=None):
    frames_dir = Path(frames_dir)
    paths = discover(frames_dir)
    if not paths:
        raise FileNotFoundError(f"no numbered PNG frames in {frames_dir}")
    if meta is None and (frames_dir / "meta.json").exists():
        meta = json.loads((frames_dir / "meta.json").read_text())
    fmeta = {f["file"]: f for f in (meta or {}).get("frames", [])}
    box = content_box(paths, background, pad)
    cw, ch = box[2] - box[0], box[3] - box[1]
    height = round(ch * width / cw)
    scale = width / 800

    def prep(p):
        im = Image.open(p).convert("RGB").crop(box)
        if im.width != width:
            im = im.resize((width, height), Image.LANCZOS)
        fm = fmeta.get(p.name, {"description": ""})
        if captions:
            im = draw_caption(im, caption_lines(fm, title), scale)
        return im, fm

    images, durations = [], []
    for p in paths:
        im, fm = prep(p)
        images.append(im)
        durations.append(frame_ms * (1 + int(fm.get("hold", 0))))
    # smooth wrap: blend the last image into the first
    if crossfade and len(images) > 2:
        a, b = images[-1], images[0]
        for i in range(1, crossfade + 1):
            images.append(Image.blend(a, b, i / (crossfade + 1)))
            durations.append(frame_ms)
    # one adaptive palette for the whole animation (sample of frames, incl. first/last/keys)
    keys = {i for i, p in enumerate(paths) if fmeta.get(p.name, {}).get("key")}
    pick = sorted(set(range(0, len(images), sample_every)) | {0, len(images) - 1} | keys)
    tile_w = max(1, min(len(pick), 8))
    rows = (len(pick) + tile_w - 1) // tile_w
    thumbs = [images[i].resize((images[i].width // 2, images[i].height // 2), Image.LANCZOS) for i in pick]
    tw, th = thumbs[0].size
    sheet = Image.new("RGB", (tw * tile_w, th * rows), background)
    for n, t in enumerate(thumbs):
        sheet.paste(t, ((n % tile_w) * tw, (n // tile_w) * th))
    pal = sheet.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in images]
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    q[0].save(out, save_all=True, append_images=q[1:], duration=durations, loop=0,
              optimize=True, disposal=1)
    return {"file": str(out), "frames": len(q), "size": q[0].size, "bytes": out.stat().st_size,
            "seconds": sum(durations) / 1000.0, "crop": box}


def make_sequence(chapters, out, width=800, frame_ms=80, max_height=900, blend=6, colors=256,
                  sample_every=8, background=(255, 255, 255), pad=14):
    """Several rendered animations as chapters of one looping GIF.

    chapters: [{"dir": frames dir, "title": caption title, "skip": description prefixes to
    leave out (e.g. a chapter's own way back to its start)}]. Each chapter keeps its own
    crop box and is fitted, centred, onto one canvas (width x up to max_height); `blend`
    frames cross-fade from one chapter into the next and from the last back to the first.
    One palette for the whole GIF."""
    parts = []
    for c in chapters:
        d = Path(c["dir"])
        meta = json.loads((d / "meta.json").read_text())
        fmeta = {f["file"]: f for f in meta["frames"]}
        paths = [p for p in discover(d)
                 if not any(fmeta.get(p.name, {}).get("description", "").startswith(s) for s in c.get("skip", ()))]
        box = content_box(paths, background, pad)
        parts.append((c, paths, fmeta, box))
    # one image area for all chapters: as tall as the tallest needs at this width, capped
    need = [round((b[3] - b[1]) * width / (b[2] - b[0])) for _, _, _, b in parts]
    area_h = min(max(need), max_height)
    scale = width / 800

    def prep(p, box, fm, title):
        im = Image.open(p).convert("RGB").crop(box)
        k = min(width / im.width, area_h / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        canvas = Image.new("RGB", (width, area_h), background)
        canvas.paste(im, ((width - im.width) // 2, (area_h - im.height) // 2))
        return draw_caption(canvas, caption_lines(fm, title), scale)

    chunks = []
    for n, (c, paths, fmeta, box) in enumerate(parts):
        title = f"{n + 1}/{len(parts)}  {c['title']}"
        frames = []
        for p in paths:
            fm = fmeta.get(p.name, {"description": ""})
            frames.append((prep(p, box, fm, title), frame_ms * (1 + int(fm.get("hold", 0))), fm.get("key")))
        chunks.append(frames)
    # caption bands differ (a chapter may have a measurement line): pad all to one height
    full_h = max(im.height for frames in chunks for im, _, _ in frames)
    for frames in chunks:
        for i, (im, ms, key) in enumerate(frames):
            if im.height < full_h:
                padded = Image.new("RGB", (width, full_h), background)
                padded.paste(im, (0, 0))
                frames[i] = (padded, ms, key)
    images, durations, keys = [], [], set()
    for n, frames in enumerate(chunks):
        for im, ms, key in frames:
            if key:
                keys.add(len(images))
            images.append(im)
            durations.append(ms)
        a, b = frames[-1][0], chunks[(n + 1) % len(chunks)][0][0]
        for i in range(1, blend + 1):
            images.append(Image.blend(a, b, i / (blend + 1)))
            durations.append(frame_ms)
    pick = sorted(set(range(0, len(images), sample_every)) | {0, len(images) - 1} | keys)
    tile_w = max(1, min(len(pick), 8))
    rows = (len(pick) + tile_w - 1) // tile_w
    thumbs = [images[i].resize((images[i].width // 2, images[i].height // 2), Image.LANCZOS) for i in pick]
    tw, th = thumbs[0].size
    sheet = Image.new("RGB", (tw * tile_w, th * rows), background)
    for n, t in enumerate(thumbs):
        sheet.paste(t, ((n % tile_w) * tw, (n // tile_w) * th))
    pal = sheet.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in images]
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    q[0].save(out, save_all=True, append_images=q[1:], duration=durations, loop=0, optimize=True, disposal=1)
    return {"file": str(out), "frames": len(q), "size": q[0].size, "bytes": out.stat().st_size,
            "seconds": sum(durations) / 1000.0}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("frames_dir")
    ap.add_argument("out")
    ap.add_argument("--width", type=int, default=800)
    ap.add_argument("--frame-ms", type=int, default=80)
    ap.add_argument("--no-captions", action="store_true")
    ap.add_argument("--title")
    ap.add_argument("--crossfade", type=int, default=0)
    ap.add_argument("--colors", type=int, default=256)
    a = ap.parse_args(argv)
    r = make_gif(a.frames_dir, a.out, a.width, a.frame_ms, not a.no_captions, a.title, a.crossfade, a.colors)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
