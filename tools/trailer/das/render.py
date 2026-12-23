"""DIRT AND SMOKE トレーラー v2 ── PV(works/pv_final)の作り方で、60分版の絵と台詞を使う。

    python render.py WORK [--portrait] [--preview]
WORK: audio2.wav(mix.py)・img/・font/
PV と同じ表現: 黒が基本・一文字ずつ出る字・降る灰・一瞬のカット・鏡の差し替え・笑いで埋まる画面・化ける字。
作品のルール: 「私」の色(青=姉 赤=妹)・名前はインクの染み・白い閃光は使わない・最後の一言は「おやすみ。」
"""
import random, subprocess, sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops

if len(sys.argv) < 2 or sys.argv[1].startswith("--"): sys.exit(__doc__)
D = os.path.abspath(sys.argv[1]); args = sys.argv[2:]
IMG = os.path.join(D, "img")
FONT_JP = os.path.join(D, "font/package/400Regular/NotoSerifJP_400Regular.ttf")
FONT_EN = os.path.join(D, "font/cinzel/600SemiBold/Cinzel_600SemiBold.ttf")
PREVIEW, PORT = "--preview" in args, "--portrait" in args
W, H = (1080, 1920) if PORT else (1920, 1080)
SC = 1 / 3 if PREVIEW else 1
W, H = int(W * SC), int(H * SC)
FPS = 15 if PREVIEW else 30
OUT = os.path.join(D, ("preview2" if PREVIEW else "das_trailer2") + ("_9x16" if PORT else "_16x9") + ".mp4")
U = min(W, H) / 1080
END = 86.0

C = dict(n=(200, 194, 186), w=(0xD8, 0xD1, 0xC5), r=(0xAD, 0x55, 0x58), b=(0x78, 0x99, 0xB8))

# ================= 台本 =================
BG = []      # (t, img, filt, fade, snap)  img=None は黒
def bg(t, img, filt="dark", fade=1.6, snap=False, kb=True): BG.append(dict(t=t, img=img, filt=filt, fade=fade, snap=snap, kb=kb))
TXT = []     # 行の束
def txt(t0, t1, lines, pos="low", out=.6, size=1.0): TXT.append(dict(t0=t0, t1=t1, lines=lines, pos=pos, out=out, size=size))
def L(s, mode="n", at=0, sp=.075, fast=False, ghost=None, small=False, mark=None, reveal=None, ruby=None):
    return dict(s=s, mode=mode, at=at, sp=sp, fast=fast, ghost=ghost, small=small, mark=mark or {}, reveal=reveal, ruby=ruby)
CUT = []
def burst(t, lst):
    for img, d in lst: CUT.append((t, d, img)); t += d
    return t
ASH = [(0, 38.2), (65.0, 80.0)]          # イタイの黒の中では止める
FLOOD = (47.0, 50.2, 700)    # 笑いが画面を埋め尽くす(音は無い)

# ---- A:姉妹の記憶(子守唄) ----
bg(0, None, snap=True)
txt(1.0, 5.8, [L("妹は、眠ったまま、目を覚ましませんでした。", "n", 0, .07)], pos="center")
bg(6.2, "veil_door", "dark", 2.6)
txt(8.4, 12.2, [L("「……おはよう、■■」", "n", 0, .1)])
bg(12.6, "comb", "dark", 2.0)
txt(14.0, 18.4, [L("ひとつ、ふたつ、みっつ……", "n", 0, .14)])
bg(18.8, "mirrorY_base", "cold", 1.4)
bg(21.4, "mirrorY_smile", "cold", snap=True)       # 鏡の中だけ、先に微笑む
bg(23.2, "mirrorY_base", "cold", snap=True)
bg(24.4, "veil_chair_night", "dark", 1.8)
txt(25.6, 30.0, [L("「……ひゃくにじゅう」", "n", 0, .1), L("「……ひゃくにじゅういち」", "n", 2.0, .1)])
bg(30.2, "insert_empty_chair", "dark", 1.4)
txt(30.8, 33.8, [L("「……ずっと、一緒にいようね」", "n", 0, .1)])
# ---- B:イタイ(第五章・総監督の台詞) ----
bg(34.0, "insert_gloves_off", "dark", 1.2)
bg(38.2, None, fade=.4)
txt(38.6, 42.2, [L("お姉ちゃんも…痛いよね？", "r", 0, .095), L("ね？", "r", 2.2, .08)], pos="center")
txt(42.4, 44.2, [L("痛いよね？", "r", 0, 0, fast=True), L("痛いよね？", "b", .7, 0, fast=True), L("痛いよね？", "r", 1.32, 0, fast=True)], pos="center", out=0)
txt(44.2, 46.4, [L("イタイ" * 7, "mr", 0, 0, fast=True, reveal=[0, .26, .498, .714, .908, 1.08, 1.23])], pos="center", out=0)
bg(46.4, None, snap=True)                           # 絵も音も、一瞬で消える
txt(51.4, 54.9, [L("居たい？", "b", 0, .15), L("未だ居たい？", "r", 1.2, .15), L("ね？", "mr", 2.8, .08)], pos="center", out=0)
txt(55.1, 58.4, [L("イタイ？", "mr", 0, 0, fast=True), L("イタイ？", "mr", 1.0, 0, fast=True, ghost=(56.5, 56.57, "遺体？")),
                 L("イタイ？", "mr", 2.0, 0, fast=True, ghost=(57.5, 57.57, "異体？"))], pos="center", out=0)
txt(58.8, 62.0, [L("ずーと…一緒…", "w", 0, .21)], pos="center")
txt(62.4, 65.0, [L("汚れた私が", "w", 0, 0, ruby=("私", "ワタシタチ")), L("（ワタシタチ…）", "n", 1.4, .09, small=True)], pos="center", out=0)
# ---- C:主題歌の最後のサビ ----
e = burst(65.0, [("mouth", .2), ("nm_smoke", .18), ("insert_needle", .18), ("eyes_red", .16), ("cloth_after", .15),
                 ("prev2", .13), ("nm_lying", .12), ("eyes", .1), ("prev5", .08), ("eyes_red", .08)])
bg(e, "mirrorY_base", "cold", .5)
bg(68.6, "mirrorY_reach", "cold", snap=True)       # 内側から、鏡に触れる
CUT.append((70.2, .08, "prev3"))
bg(70.6, "empty_mirror", "cold", 1.0)               # 誰も映っていない
bg(73.6, "keyvisual_poster", "dark", 1.4, kb=False)
txt(74.2, 79.4, [L("DIRT AND SMOKE", "w", 0, 0), L("60分のビジュアルノベル　制作中", "n", 1.0, 0, small=True)], pos="credit", out=1.4)
bg(79.6, None, fade=1.4)
txt(81.2, 85.4, [L("おやすみ。", "n", 0, .2)], pos="center", out=1.2)
BG.sort(key=lambda b: b["t"])

# ================= 絵 =================
FIT_ALWAYS = {"keyvisual_poster", "eyes_red", "prev2", "prev3", "prev5", "nm_lying", "nm_smoke", "cloth_after"}
FOCUS = {"veil_chair_night": .3, "mirrorY_base": .66, "mirrorY_smile": .66, "mirrorY_reach": .66, "comb": .5}
black = Image.new("RGB", (W, H), (3, 3, 5))

def cover(im, w, h):
    r = max(w / im.width, h / im.height)
    return im.resize((max(w, int(im.width * r) + 1), max(h, int(im.height * r) + 1)), Image.LANCZOS)

def filt(im, f):
    im = ImageEnhance.Color(im).enhance(.5 if f == "cold" else .58)
    if f == "cold":
        r, g, b = im.split(); b = b.point(lambda v: min(255, int(v * 1.08 + 4))); r = r.point(lambda v: int(v * .94)); im = Image.merge("RGB", (r, g, b))
    im = ImageEnhance.Brightness(im).enhance(.52 if f == "dark" else .6)    # 闇に沈める
    return ImageEnhance.Contrast(im).enhance(1.12)

cache = {}
def base(name, f):
    k = (name, f)
    if k in cache: return cache[k]
    im = filt(Image.open(os.path.join(IMG, name + ".jpg")).convert("RGB"), f)
    if name in FIT_ALWAYS or (PORT and im.width > im.height):
        bgi = cover(im, W, H); bx, by = (bgi.width - W) // 2, (bgi.height - H) // 2
        bgi = bgi.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(int(40 * SC)))
        bgi = Image.blend(bgi, black, .7)
        if PORT and name not in FIT_ALWAYS:
            fh = int(H * .56); fw = int(im.width * fh / im.height); big = im.resize((fw, fh), Image.LANCZOS)
            x0 = int(min(max(0, FOCUS.get(name, .5) * fw - W / 2), fw - W))
            bgi.paste(big.crop((x0, 0, x0 + W, fh)), (0, (H - fh) // 2))
        else:
            r = min(W * .9 / im.width, H * .9 / im.height); fw, fh = int(im.width * r), int(im.height * r)
            bgi.paste(im.resize((fw, fh), Image.LANCZOS), ((W - fw) // 2, (H - fh) // 2))
        out = bgi
    else:
        big = cover(im, W, H); bx = int(min(max(0, FOCUS.get(name, .5) * big.width - W / 2), big.width - W)); by = (big.height - H) // 2
        out = big.crop((bx, by, bx + W, by + H))
    cache[k] = out
    return out

def kb_frame(img, t, t0, kb):
    if not kb: return img
    z = 1 + .045 * min(1, (t - t0) / 8)          # ゆっくり、わずかに寄る
    w2, h2 = int(W / z), int(H / z)
    return img.crop(((W - w2) // 2, (H - h2) // 2, (W - w2) // 2 + w2, (H - h2) // 2 + h2)).resize((W, H), Image.BILINEAR)

def layer_at(b, t):
    return black if b["img"] is None else kb_frame(base(b["img"], b["filt"]), t, b["t"], b["kb"])

def picture(t):
    cur = None; prev = None
    for b in BG:
        if b["t"] <= t: prev, cur = cur, b
    if cur is None: return black
    im = layer_at(cur, t)
    if prev is not None and not cur["snap"] and t < cur["t"] + cur["fade"]:
        im = Image.blend(layer_at(prev, t), im, (t - cur["t"]) / cur["fade"])
    for c0, d, img in CUT:
        if c0 <= t < c0 + d: im = base(img, "dark")
    return im

# 周辺減光(中心だけ、かすかに明るい)
vig = Image.new("L", (W, H), 0); vd = ImageDraw.Draw(vig)
for k in range(40):
    r = k / 40
    vd.ellipse((-W * .25 + W * .3 * r, -H * .25 + H * .3 * r, W * 1.25 - W * .3 * r, H * 1.25 - H * .3 * r), fill=int(215 * (1 - r) ** 1.6))
vig = vig.filter(ImageFilter.GaussianBlur(int(max(W, H) / 9)))

# 灰
rnd = random.Random(470)
ash = [(rnd.random(), rnd.random(), rnd.uniform(.4, 1.4), rnd.uniform(.012, .04), rnd.uniform(-.01, .01)) for _ in range(55)]
def draw_ash(fr, t):
    d = ImageDraw.Draw(fr, "RGBA")
    for x, y, s, v, drift in ash:
        yy = (y + v * t) % 1.0; xx = (x + drift * t + .006 * math.sin(t * .7 + x * 9)) % 1.0
        r = max(1, s * 1.6 * U); a = int(28 + 34 * s)
        d.ellipse((xx * W - r, yy * H - r, xx * W + r, yy * H + r), fill=(140, 136, 132, a))

grains = []
for k in range(6):
    g = Image.effect_noise((max(1, W // 2), max(1, H // 2)), 46).resize((W, H), Image.BILINEAR); grains.append(Image.merge("RGB", (g, g, g)))

# ================= 文字 =================
fcache = {}
def font(size, en=False):
    k = (size, en)
    if k not in fcache: fcache[k] = ImageFont.truetype(FONT_EN if en else FONT_JP, size)
    return fcache[k]

def col(mode, i, seed):
    if mode in ("mr",): return (C["r"], C["b"], C["w"])[(i * 7 + seed) % 3 if (i + seed) % 4 == 0 else (i + seed) % 2]
    return C.get(mode, C["n"])

def draw_line(fr, line, x_center, y, t, block):
    big = block["pos"] == "credit" and not line["small"] and line["s"].isascii()
    size = int((26 if line["small"] else (86 if big else 44)) * U * block["size"] * (1.1 if PORT else 1))
    f = font(size, en=big)
    s = line["s"]
    t_line = block["t0"] + line["at"]
    if t < t_line: return
    # 化ける一瞬
    if line["ghost"] and line["ghost"][0] <= t < line["ghost"][1]: s = line["ghost"][2]; mode = "w"
    else: mode = line["mode"]
    # 何文字見せるか
    if line["reveal"]:
        n = sum(1 for r in line["reveal"] if t - t_line >= r) * 3
    elif line["fast"] or line["sp"] == 0:
        n = len(s)
    else:
        n = int((t - t_line) / line["sp"]) + 1
    n = min(n, len(s))
    track = f.size * (.08 if not big else .14)
    ws = [f.getlength(c) for c in s]
    tw = sum(ws) + track * (len(s) - 1)
    if tw > W * .9:
        f = font(max(8, int(f.size * W * .9 / tw)), en=big); track *= W * .9 / tw
        ws = [f.getlength(c) for c in s]; tw = sum(ws) + track * (len(s) - 1)
    x = x_center - tw / 2
    jx = jy = 0
    d = ImageDraw.Draw(fr, "RGBA")
    a_out = 1.0
    if block["out"] and t > block["t1"] - block["out"]: a_out = max(0, (block["t1"] - t) / block["out"])
    for i, c in enumerate(s[:n]):
        if line["fast"]:
            jx, jy = rnd.randint(-3, 3) * U * 1.5, rnd.randint(-2, 2) * U * 1.5
        cc = line["mark"].get(c, col(mode, i, len(line["s"])))
        if c == "■":
            if i == 0 or s[i - 1] != "■":
                blot = Image.new("RGBA", fr.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(blot)
                bw, bh = f.size * 2.1, f.size * .95; bx0, by0 = x + f.size * .02, y + f.size * .2
                for k in range(14):
                    q = k / 14; bd.ellipse((bx0 + bw * q * .22, by0 + bh * q * .2, bx0 + bw * (1 - q * .2), by0 + bh * (1 - q * .22)), fill=(0, 0, 0, int((70 + 185 * q) * a_out)))
                # 黒い染みが闇に沈まないよう、ごく薄い灰の地を敷く
                halo = Image.new("RGBA", fr.size, (0, 0, 0, 0)); ImageDraw.Draw(halo).rounded_rectangle((bx0 - f.size * .5, by0 - f.size * .35, bx0 + bw + f.size * .5, by0 + bh + f.size * .35), radius=int(f.size * .5), fill=(90, 86, 92, int(90 * a_out)))
                fr.alpha_composite(halo.filter(ImageFilter.GaussianBlur(max(2, int(f.size * .35)))))
                fr.alpha_composite(blot.filter(ImageFilter.GaussianBlur(max(1, int(3 * U)))))
        else:
            d.text((x + jx, y + jy), c, font=f, fill=cc + (int(255 * a_out),))
            if line["ruby"] and c == line["ruby"][0]:
                rf = font(max(8, int(f.size * .34))); rs = line["ruby"][1]; rw = rf.getlength(rs)
                d.text((x + ws[i] / 2 - rw / 2, y - rf.size * 1.25), rs, font=rf, fill=C["r"] + (int(255 * a_out),))
        x += ws[i] + track
    return f.size

def draw_texts(fr, t):
    for blk in TXT:
        if not (blk["t0"] <= t < blk["t1"]): continue
        nl = len(blk["lines"])
        lh = 72 * U * blk["size"] * (1.1 if PORT else 1)
        if blk["pos"] == "center": y0 = H * .5 - lh * nl / 2
        elif blk["pos"] == "credit": y0 = H * .46 - lh * .5
        else: y0 = H * (.80 if not PORT else .78) - lh * nl / 2
        y = y0
        for ln in blk["lines"]:
            draw_line(fr, ln, W / 2, y, t, blk)
            y += lh * (1.45 if blk["pos"] == "credit" and not ln["small"] else 1)

def draw_flood(fr, t):
    t0, t1, n = FLOOD
    if not (t0 <= t < t1): return
    k = int(n * min(1, ((t - t0) / (t1 - t0)) ** 1.4))
    rr = random.Random(77); d = ImageDraw.Draw(fr, "RGBA")
    for i in range(k):
        x, y = rr.random() * W, rr.random() * H
        sz = int(rr.uniform(14, 40) * U); m = rr.random()
        c = C["r"] if m < .45 else (C["b"] if m < .8 else C["w"])
        d.text((x, y), "あはは", font=font(max(8, sz)), fill=c + (int(rr.uniform(120, 230)),))

# ================= 書き出し =================
nframes = int(END * FPS)
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-i", os.path.join(D, "audio2.wav"), "-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "medium",
       "-crf", "26" if PREVIEW else "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", OUT]
ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for fn in range(nframes):
    t = fn / FPS
    fr = picture(t)
    fr = Image.composite(black, fr, vig)
    if t < .8: fr = Image.blend(black, fr, t / .8)
    fr = Image.blend(fr, grains[fn % len(grains)], .045).convert("RGBA")
    if any(a <= t < b for a, b in ASH): draw_ash(fr, t)
    draw_flood(fr, t)
    draw_texts(fr, t)
    ff.stdin.write(fr.convert("RGB").tobytes())
    if fn % (FPS * 10) == 0: print(f"{t:5.1f}s", flush=True)
ff.stdin.close(); ff.wait(); print("wrote", OUT)
