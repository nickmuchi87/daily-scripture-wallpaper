"""Daily Scripture wallpaper renderer: parchment manuscript page with an illuminated initial
and an ink illustration. render(passage, illustration=None) -> PIL.Image (1290x2796)."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H = 1290, 2796
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get("FONT_DIR", os.path.join(HERE, "fonts"))
FELL = os.path.join(FONTS, "im-fell-english.woff")
FELL_SC = os.path.join(FONTS, "im-fell-english-sc.woff")
CINZEL = os.path.join(FONTS, "cinzel-decorative.woff")

BROWN = (52, 30, 16)
RED = (140, 30, 22)

LATIN = {
    "Genesis": "Liber Genesis", "Numbers": "Liber Numeri", "Deuteronomy": "Liber Deuteronomii",
    "Joshua": "Liber Iosue", "Psalms": "Liber Psalmorum", "Proverbs": "Liber Proverbiorum",
    "Isaiah": "Prophetia Isaiae", "Jeremiah": "Prophetia Ieremiae", "Lamentations": "Lamentationes",
    "Micah": "Prophetia Michaeae", "Zephaniah": "Prophetia Sophoniae",
    "Matthew": "Evangelium sec. Matthaeum", "Mark": "Evangelium sec. Marcum",
    "Luke": "Evangelium sec. Lucam", "John": "Evangelium sec. Ioannem",
    "Romans": "Epistula ad Romanos", "1 Corinthians": "Epistula I ad Corinthios",
    "2 Corinthians": "Epistula II ad Corinthios", "Galatians": "Epistula ad Galatas",
    "Ephesians": "Epistula ad Ephesios", "Philippians": "Epistula ad Philippenses",
    "2 Timothy": "Epistula II ad Timotheum", "Hebrews": "Epistula ad Hebraeos",
}


def roman(n):
    out = ""
    for v, s in [(100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]:
        while n >= v:
            out += s
            n -= v
    return out


def _noise(scale, seed, w=W, h=H):
    r = np.random.default_rng(seed)
    small = r.random((h // scale + 2, w // scale + 2)).astype(np.float32)
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((w + scale * 2, h + scale * 2), Image.BICUBIC)
    return np.asarray(im, np.float32)[:h, :w] / 255.0


_PARCHMENT = None
_GRIT = None


def parchment(seed=35):
    """Aged, stained, fibrous parchment with burnt edges (cached; identical every day)."""
    global _PARCHMENT, _GRIT
    if _PARCHMENT is not None:
        return _PARCHMENT.copy()
    rng = np.random.default_rng(seed)
    n = (_noise(400, 1) * 0.35 + _noise(120, 2) * 0.3 + _noise(30, 3) * 0.2 + _noise(6, 4) * 0.1 + _noise(2, 5) * 0.05)
    n = (n - n.min()) / (n.max() - n.min())
    base = np.array([231, 210, 165], np.float32)
    dark = np.array([176, 136, 84], np.float32)
    img = base * (1 - n[..., None] * 0.55) + dark * (n[..., None] * 0.55)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for _ in range(9):
        cx, cy, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(120, 420)
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        stain = np.exp(-d ** 2 * 2) * 0.10 + np.exp(-((d - 1) ** 2) * 180) * 0.10 * rng.uniform(0.3, 1)
        img *= (1 - stain[..., None] * np.array([0.6, 0.9, 1.3]))
    fib = Image.new('L', (W, H), 0)
    fd = ImageDraw.Draw(fib)
    for _ in range(1400):
        x, y, a, L = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0, math.pi), rng.uniform(8, 50)
        fd.line([x, y, x + L * math.cos(a), y + L * math.sin(a)], fill=int(rng.uniform(20, 60)), width=1)
    fib = np.asarray(fib.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255
    img *= (1 - fib[..., None] * 0.35)
    # faint scribe's ruling lines
    for y in range(980, 2300, 54):
        img[y:y + 1, 150:W - 150] *= 0.965
    edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / W
    e = edge - (_noise(60, 7) * 0.05 + _noise(15, 8) * 0.02)
    burn = np.clip(1 - (e - 0.012) / 0.11, 0, 1) ** 2.2
    char = np.clip(1 - (e + 0.01) / 0.04, 0, 1)
    img = img * (1 - burn[..., None] * np.array([0.55, 0.65, 0.78]))
    img = img * (1 - char[..., None]) + np.array([22, 12, 6]) * char[..., None]
    v = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.52) / (H * 0.7)) ** 2)
    img *= (1 - np.clip(v - 0.35, 0, 1)[..., None] * 0.55)
    _PARCHMENT = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    _GRIT = _noise(1, 9)
    return _PARCHMENT.copy()


class Page:
    def __init__(self, seed):
        self.im = parchment()
        self.rnd = random.Random(seed)

    def mask(self):
        return Image.new('L', (W, H), 0)

    def ink(self, layer, color, strength=1.0, bleed=True):
        m = np.asarray(layer, np.float32) / 255
        m = m * (0.78 + 0.22 * _GRIT) * (0.85 + 0.15 * _noise(25, self.rnd.randint(10, 9999))) * strength
        if bleed:
            b = np.asarray(layer.filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255 * 0.18 * strength
            m = np.maximum(m, b)
        m = np.clip(m, 0, 1)[..., None]
        a = np.asarray(self.im, np.float32)
        self.im = Image.fromarray((a * (1 - m) + np.array(color, np.float32) * m).astype(np.uint8))

    def paste_rgba(self, rgba, xy):
        base = self.im.convert('RGBA')
        base.alpha_composite(rgba, xy)
        self.im = base.convert('RGB')


def _fit_font(path, text, max_w, start, draw):
    size = start
    while size > 20:
        f = ImageFont.truetype(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return ImageFont.truetype(path, size)


def _illuminated_cap(letter, size, seed):
    cap = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cap)
    gold, gold2 = (210, 168, 70, 255), (230, 196, 104, 255)
    cd.rectangle([0, 0, size - 1, size - 1], fill=(28, 46, 96, 255))
    cd.rectangle([10, 10, size - 11, size - 11], outline=(196, 150, 52, 255), width=5)
    cd.rectangle([22, 22, size - 23, size - 23], fill=(120, 28, 24, 255))
    for i in range(7):
        ang = i / 7 * 2 * math.pi
        cx, cy = size / 2 + math.cos(ang) * size * 0.33, size / 2 + math.sin(ang) * size * 0.33
        cd.arc([cx - 26, cy - 26, cx + 26, cy + 26], math.degrees(ang), math.degrees(ang) + 250, fill=gold, width=4)
        cd.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=gold2)
    for px, py in [(22, 22), (size - 23, 22), (22, size - 23), (size - 23, size - 23)]:
        cd.ellipse([px - 9, py - 9, px + 9, py + 9], fill=gold2)
    f = ImageFont.truetype(CINZEL, int(size * 0.72))
    bb = cd.textbbox((0, 0), letter, font=f)
    tx = (size - (bb[2] - bb[0])) / 2 - bb[0]
    ty = (size - (bb[3] - bb[1])) / 2 - bb[1]
    cd.text((tx + 5, ty + 6), letter, font=f, fill=(20, 10, 6, 200))
    lm = Image.new('L', cap.size, 0)
    ImageDraw.Draw(lm).text((tx, ty), letter, font=f, fill=255)
    t = np.linspace(0, 1, size)[:, None]
    grad = np.zeros((size, size, 4), np.uint8)
    grad[..., 0] = (240 - 70 * t).astype(np.uint8)
    grad[..., 1] = (205 - 80 * t).astype(np.uint8)
    grad[..., 2] = (110 - 60 * t).astype(np.uint8)
    grad[..., 3] = 255
    cap.paste(Image.fromarray(grad, 'RGBA'), (0, 0), lm)
    a = np.asarray(cap, np.float32)
    wear = _noise(10, seed, size, size) * 0.6 + _noise(2, seed + 1, size, size) * 0.4
    a[..., 3] *= np.clip(0.55 + wear * 0.6, 0, 1) * 0.94
    return Image.fromarray(a.astype(np.uint8))


def _tokens(text, body, sc):
    """Words with font/colour; divine name LORD rubricated in small caps, final word in red."""
    words = text.split()
    out = []
    for i, w in enumerate(words):
        core = w.strip('.,;:!?“”‘’—')
        if core.startswith("LORD"):
            out.append((w.replace("LORD", "Lord"), sc, RED))
        else:
            out.append((w, body, RED if i == len(words) - 1 else BROWN))
    return out


def _layout_text(page, text, left, right, top, max_bottom):
    """Justified text with a 3-line illuminated drop cap; font shrinks until it fits."""
    hanging = text.startswith("“")
    if hanging:
        text = text[1:]
    letter, rest = text[0], text[1:]
    tmp = ImageDraw.Draw(page.mask())
    for size in range(92, 46, -2):
        body = ImageFont.truetype(FELL, size)
        sc = ImageFont.truetype(FELL_SC, size)
        LH = int(size * 1.42)
        cap = LH * 3 - 16
        toks = _tokens(rest, body, sc)
        space = tmp.textlength(' ', font=body)

        def width_for(li):
            return (right - left) - (cap + 24 if li < 3 else 0)

        lines, cur, curw, li = [], [], 0, 0
        for w, f, c in toks:
            ww = tmp.textlength(w, font=f)
            need = ww if not cur else curw + space + ww
            if need > width_for(li) and cur:
                lines.append(cur)
                li += 1
                cur, curw, need = [], 0, ww
            cur.append((w, f, c, ww))
            curw = need
        lines.append(cur)
        nlines = max(len(lines), 3)
        if top + nlines * LH <= max_bottom:
            break
    layers = {}
    for i, ln in enumerate(lines):
        x = left + (cap + 24 if i < 3 else 0)
        total = sum(t[3] for t in ln)
        gap = (width_for(i) - total) / (len(ln) - 1) if (i < len(lines) - 1 and len(ln) > 1) else space
        if gap > space * 2.2:
            gap = space
        for w, f, c, ww in ln:
            layers.setdefault(c, page.mask())
            ImageDraw.Draw(layers[c]).text((x, top + i * LH), w, font=f, fill=255)
            x += ww + gap
    for c, m in layers.items():
        page.ink(m, c)
    page.paste_rgba(_illuminated_cap(letter.upper(), cap, page.rnd.randint(1, 999)), (left, top + 6))
    if hanging:
        m = page.mask()
        qf = ImageFont.truetype(FELL, int(cap * 0.36))
        ImageDraw.Draw(m).text((left - int(cap * 0.2), top - 6), "“", font=qf, fill=255)
        page.ink(m, RED)
    return top + nlines * LH


def _ink_illustration(page, art, box):
    """Blend a white-background ink drawing into the parchment inside an oval vignette."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    art = ImageOps.grayscale(art.convert('RGB'))
    art = ImageOps.autocontrast(art, cutoff=1)
    s = max(bw / art.width, bh / art.height)
    art = art.resize((int(art.width * s), int(art.height * s)), Image.LANCZOS)
    l, t = (art.width - bw) // 2, (art.height - bh) // 2
    art = art.crop((l, t, l + bw, t + bh))
    g = np.asarray(art, np.float32)
    alpha = np.clip((215 - g) / 175, 0, 1) ** 0.9          # white paper -> transparent, ink -> opaque
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    d = np.sqrt(((xx - bw / 2) / (bw / 2)) ** 2 + ((yy - bh / 2) / (bh / 2)) ** 2)
    feather = np.clip((1.0 - d) / 0.22, 0, 1)
    alpha *= feather
    m = np.zeros((H, W), np.float32)
    m[y0:y1, x0:x1] = alpha
    page.ink(Image.fromarray((m * 255).astype(np.uint8)), (58, 34, 18), 0.95, bleed=False)


def _fallback_art(w=1024, h=768):
    """Procedural engraving (winding path to a rising sun) if image generation is unavailable."""
    im = Image.new('L', (w, h), 255)
    d = ImageDraw.Draw(im)
    cx, sun_y = w / 2, h * 0.28
    for k in range(36):
        a = math.pi + k / 36 * math.pi
        r0, r1 = 46, 46 + (130 if k % 2 == 0 else 80)
        d.line([cx + r0 * math.cos(a), sun_y + r0 * math.sin(a), cx + r1 * math.cos(a), sun_y + r1 * math.sin(a)], fill=0, width=3)
    d.arc([cx - 40, sun_y - 40, cx + 40, sun_y + 40], 180, 360, fill=0, width=4)
    d.line([60, sun_y, w - 60, sun_y], fill=0, width=3)
    for side in (-1, 1):
        pts = [(cx + side * (70 + t * 400), sun_y - 70 * math.sin(t * math.pi)) for t in np.linspace(0, 1, 60)]
        d.line(pts, fill=0, width=3)
        for t in np.linspace(0.08, 0.92, 26):
            x, yv = cx + side * (70 + t * 400), sun_y - 70 * math.sin(t * math.pi)
            d.line([x, yv + 6, x - side * 14, sun_y - 2], fill=90, width=2)
    def px(t, off):
        return cx + off * (0.08 + 0.92 * (1 - t)) + 200 * (1 - t) ** 1.6 * math.sin(t * 9.0)
    bot = h - 30
    for off in (-1, 1):
        d.line([(px(t, off * 100), bot - t * (bot - sun_y - 6)) for t in np.linspace(0, 1, 200)], fill=0, width=4)
    for t in np.linspace(0.02, 0.9, 34):
        y = bot - t * (bot - sun_y - 6)
        half = 100 * (0.08 + 0.92 * (1 - t)) * 0.55
        d.line([px(t, 0) - half, y, px(t, 0) + half, y], fill=140, width=2)
    return im


def _seal(page, cx, cy, R=78):
    rng = np.random.default_rng(page.rnd.randint(1, 9999))
    blob = []
    for k in range(90):
        a = k / 90 * 2 * math.pi
        rr = R + 8 * math.sin(a * 5 + 1) + rng.uniform(-6, 6)
        blob.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    sh = page.mask()
    ImageDraw.Draw(sh).polygon([(x + 6, y + 10) for x, y in blob], fill=150)
    page.ink(sh.filter(ImageFilter.GaussianBlur(10)), (40, 20, 10), 0.8, bleed=False)
    box = (int(cx - R - 30), int(cy - R - 30), int(cx + R + 30), int(cy + R + 30))
    sw, sh_ = box[2] - box[0], box[3] - box[1]
    seal = Image.new('RGBA', (sw, sh_), (0, 0, 0, 0))
    sd = ImageDraw.Draw(seal)
    sd.polygon([(x - box[0], y - box[1]) for x, y in blob], fill=(128, 20, 22, 255))
    a = np.asarray(seal, np.float32)
    yy, xx = np.mgrid[0:sh_, 0:sw].astype(np.float32)
    lc = sw / 2
    shade = np.clip(1.25 - np.sqrt((xx - lc + 25) ** 2 + (yy - lc + 25) ** 2) / (R * 1.4), 0.55, 1.25)
    a[..., :3] *= shade[..., None]
    seal = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    sd = ImageDraw.Draw(seal)
    for off, col in ((2, (60, 6, 8, 255)), (-2, (196, 70, 60, 255)), (0, (150, 30, 30, 255))):
        sd.ellipse([lc - 56 + off, lc - 56 + off, lc + 56 + off, lc + 56 + off], outline=col, width=4)
        sd.line([lc + off, lc - 38 + off, lc + off, lc + 38 + off], fill=col, width=9)
        sd.line([lc - 25 + off, lc - 10 + off, lc + 25 + off, lc - 10 + off], fill=col, width=9)
    page.paste_rgba(seal, box[:2])


def render(p, illustration=None, seed=0):
    page = Page(seed)
    # header: Latin book title + ornamental rule
    m = page.mask()
    d = ImageDraw.Draw(m)
    title = LATIN.get(p["book"], p["book"])
    f = _fit_font(CINZEL, title, 900, 50, d)
    tw = d.textlength(title, font=f)
    d.text(((W - tw) / 2, 770), title, font=f, fill=255)
    page.ink(m, RED)
    m = page.mask()
    d = ImageDraw.Draw(m)
    cy = 862
    d.line([210, cy, W / 2 - 40, cy], fill=255, width=3)
    d.line([W / 2 + 40, cy, W - 210, cy], fill=255, width=3)
    d.line([250, cy + 10, W / 2 - 60, cy + 10], fill=255, width=1)
    d.line([W / 2 + 60, cy + 10, W - 250, cy + 10], fill=255, width=1)
    for dx in (-22, 0, 22):
        s = 12 if dx == 0 else 7
        x0 = W / 2 + dx
        d.polygon([(x0, cy - s), (x0 + s, cy), (x0, cy + s), (x0 - s, cy)], fill=255)
    for x0 in (210, W - 210):
        d.ellipse([x0 - 6, cy - 6, x0 + 6, cy + 6], fill=255)
    page.ink(m, BROWN)

    text_bottom = _layout_text(page, p["text"], 185, W - 185, 950, 1900)

    ill_top, ill_bot = text_bottom + 30, 2340
    ill_h = ill_bot - ill_top
    ill_w = min(980, int(ill_h * 1.45))
    box = (int(W / 2 - ill_w / 2), ill_top, int(W / 2 + ill_w / 2), ill_bot)
    _ink_illustration(page, illustration if illustration is not None else _fallback_art(), box)

    # reference + seal
    book = "Psalm" if p["book"] == "Psalms" else p["book"]
    verses = p["ref"].split(":")[1].replace("–", "–")
    ref = f"{book}  {roman(p['chapter'])} · {verses}"
    m = page.mask()
    d = ImageDraw.Draw(m)
    rf = _fit_font(FELL_SC, ref, 900, 62, d)
    tw = d.textlength(ref, font=rf)
    d.text(((W - tw) / 2, ill_bot + 30), ref, font=rf, fill=255)
    page.ink(m, RED)
    _seal(page, W / 2, ill_bot + 210)

    a = np.asarray(page.im, np.float32)
    a += (_noise(1, 77) [..., None] - 0.5) * 10
    a[..., 0] *= 1.02
    a[..., 2] *= 0.96
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def prompt_for(p):
    return (f"{p['scene']}. Antique pen-and-ink engraving, fine cross-hatching and stippling, "
            "sixteenth-century woodcut Bible illustration style, dark ink line art on a plain white "
            "background, no colour, no text, no lettering, no border, no frame, subject centred with "
            "empty white margin around it")
