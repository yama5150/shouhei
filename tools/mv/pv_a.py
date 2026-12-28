"""PV「もう一度、逢いに行く」フル尺(4:47)。探す→決意→抗う→逢いに行く。
使い方: python pv_a.py WORK 曲.mp3 出力.mp4 [--wide] [--still 秒,秒 out.png]
--wide = YouTube用の横長 1920x1080。付けなければ縦長 1080x1920。絵は WORK/hi(高解像度の元絵)を優先し、無ければ WORK/img。
決めごと: 前半は寒色と雨。サビ1の頭で初めて紅。差し出す手と、ガラス越しの2人はラスサビまで見せない。
          ブリッジはほぼ無彩色で動かさない。いちばん動くのはソロ。揺れ・グリッチ・SDは使わない。
"""
import sys, os, json, math, random, subprocess, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
D, MP3, OUT = sys.argv[1:4]
WIDE = "--wide" in sys.argv
W, H, FPS = (1920, 1080, 30) if WIDE else (1080, 1920, 30)
A, B, HIT = 0.0, 287.2, 69.5
HERE = os.path.dirname(os.path.abspath(__file__))
LY = [l for l in json.load(open(os.path.join(HERE, "timing_shin_measured.json")))["lyrics"]]
# 1場面 = (絵, 始, 縦:始の枠, 縦:終の枠, 色, 重なり秒, 降るもの, 横:始の枠, 横:終の枠[, 横で使う別の絵])  終わりは次の場面の始まり
# 枠 = (中心x, 中心y, 倍率)。色 0=寒色 1=そのまま、組なら変化。降るもの R=雨 P=花びら
# 横の枠の4つ目があれば「全体を見せる」:その横位置に絵をまるごと置き、左右は同じ絵をぼかして溶かす
C = 1
S0, S1 = 196.16, 222.6
ROWS = [
 # イントロ:予感
 ("pv_crystal_rose", 0, (.50,.32,1.45), (.50,.38,1.12), 0, 0, "", (.5,.24,1.25), (.5,.36,1.0)),
 ("mvStreet", 7.6,   (.42,.50,1.00), (.58,.50,1.12), 0, 1.2, "R", (.5,.5,1.0), (.6,.45,1.18)),
 ("imgTitle", 14.0,  (.55,.42,1.18), (.60,.50,1.40), 0, 1.2, "R", (.5,.5,1.0,.68), (.5,.6,1.25,.68)),
 # 1番A〜B:探す(相手の不在)
 ("imgMatsuri",26.75,(.50,.45,1.05),(.50,.50,1.22), 0, .8, "R", (.5,.62,1.0), (.5,.50,1.06)),
 ("imgPod",   31.8,  (.50,.35,1.12), (.50,.30,1.30), .1, .8, "", (.5,.5,1.0), (.55,.45,1.25), "wPod"),
 ("imgKitchen",37.5, (.35,.55,1.10),(.55,.66,1.32), .12, .8, "", (.5,.45,1.0), (.5,.66,1.06)),
 ("imgCalm",  42.05, (.45,.40,1.25), (.45,.36,1.36), 0, .8, "R", (.5,.32,1.0), (.48,.24,1.1)),
 ("imgCity",  47.15, (.35,.45,1.10), (.65,.48,1.10), 0, .8, "R", (.5,.22,1.0), (.5,.45,1.0)),
 ("imgKobo2", 52.35, (.50,.50,1.02), (.42,.66,1.45), .12, .9, "", (.5,.42,1.0), (.5,.68,1.05)),
 ("pv_memory_echo",56.9,(.30,.18,1.75),(.42,.18,1.62), 0, .9, "", (.45,.20,1.15), (.45,.16,1.0)),
 ("mvFace",   61.55, (.30,.45,1.00), (.32,.42,1.14), .15, .7, "R", (.5,.5,1.0), (.40,.45,1.25)),
 (None,       68.5,  None, None, 0, 0, "", None, None),
 # サビ1:決意
 ("mvRose",   HIT,   (.50,.38,1.00), (.50,.38,1.06), C, 0, "P", (.5,.32,1.0), (.5,.28,1.06)),
 ("imgEdBg",  71.28, (.30,.60,1.55), (.50,.30,1.18), C, 0, "", (.5,.62,1.0), (.5,.27,1.0)),
 ("mvStage",  74.4,  (.49,.45,1.05), (.49,.42,1.25), C, 0, "P", (.5,.5,1.0), (.5,.42,1.3)),
 ("imgRosy",  76.9,  (.60,.62,1.70), (.48,.20,1.55), C, 0, "", (.5,.52,1.1), (.5,.20,1.0)),
 ("imgCalm",  79.1,  (.50,.40,1.05), (.50,.32,1.20), C, 0, "", (.5,.36,1.0), (.5,.24,1.06)),
 ("mvStage",  81.3,  (.44,.30,1.90), (.52,.30,1.75), C, 0, "P", (.42,.28,2.0), (.50,.30,1.8)),
 ("pv_memory_echo",83.55,(.62,.72,1.50),(.55,.45,1.02), C, .4, "", (.55,.82,1.1), (.5,.24,1.0)),   # 雨の中へ踏み出す
 ("mvStage",  90.8,  (.58,.46,2.0), (.46,.40,1.6), C, 0, "P", (.62,.45,1.7), (.48,.42,1.3)),
 ("imgMatsuri",94.0, (.50,.50,1.25), (.50,.45,1.02), C, 0, "P", (.5,.72,1.0), (.5,.45,1.0)),
 ("imgSeal",  96.8,  (.50,.60,1.30), (.50,.42,1.10), C, 0, "", (.5,.72,1.0), (.5,.40,1.0)),
 # 2番A〜B:障害
 ("sprEleven",99.55, (.50,.35,1.15),(.50,.30,1.32), .3, .9, "", (.5,.42,1.0), (.5,.26,1.05)),
 ("imgGdRise",104.65,(.50,.60,1.05),(.50,.40,1.25), C, .7, "", (.5,.70,1.0), (.5,.45,1.0)),
 ("imgGdWhip",109.8, (.40,.80,1.40),(.55,.45,1.10), C, 0, "", (.5,.72,1.2), (.5,.50,1.0)),
 ("imgGdFall",114.5, (.40,.55,1.05),(.30,.68,1.45), C, .5, "", (.5,.45,1.0), (.45,.72,1.12)),
 ("imgUsConduct",119.75,(.50,.45,1.05),(.50,.38,1.35), C, .7, "", (.5,.5,1.0), (.5,.42,1.3), "wVs"),
 ("imgKurama",124.85,(.55,.40,1.10),(.45,.36,1.35), C, .7, "", (.5,.45,1.0), (.5,.27,1.05)),
 ("imgDaiseido",129.6,(.50,.60,1.05),(.50,.45,1.35), C, .7, "", (.5,.5,1.0), (.5,.55,1.25), "wStage4"),
 ("sprSakuyaKen",134.4,(.70,.45,1.60),(.40,.38,1.50), C, .4, "", (.5,.55,1.2), (.5,.42,1.0)),
 ("sprSakuyaKen",138.4,(.50,.20,1.70),(.48,.17,1.95), C, 0, "", (.5,.20,1.0), (.5,.16,1.15)),
 # サビ2:抗う(紅と青がぶつかる)
 ("imgRedCrack",142.6,(.50,.70,1.35),(.50,.45,1.02), C, 0, "", (.5,.78,1.0), (.5,.40,1.0)),
 ("mvStage",  145.2, (.50,.45,1.30),(.49,.40,1.05), C, 0, "P", (.5,.42,1.35), (.5,.5,1.0)),
 ("imgGdAfter",147.3,(.50,.75,1.50),(.42,.30,1.30), C, 0, "", (.5,.40,1.1), (.5,.18,1.0)),
 ("imgSession4",149.7,(.50,.60,1.25),(.50,.45,1.02), C, 0, "", (.5,.36,1.0), (.5,.20,1.0)),
 ("mvFace",   151.9, (.34,.42,1.20), (.30,.45,1.02), C, 0, "", (.40,.45,1.3), (.5,.5,1.0)),
 ("imgRosy",  154.1, (.50,.22,1.70),(.50,.40,1.10), C, 0, "", (.5,.17,1.1), (.5,.30,1.0)),
 ("imgUsFalter",156.25,(.50,.40,1.05),(.50,.38,1.20), C, 0, "", (.5,.34,1.0), (.5,.26,1.06)),
 ("imgUsBreak",160.0,(.50,.38,1.20),(.50,.35,1.32), C, 0, "", (.5,.28,1.0), (.5,.25,1.1)),
 ("mvStage",  164.4, (.60,.46,2.1), (.42,.38,1.6), C, 0, "P", (.62,.45,1.8), (.45,.40,1.4)),
 ("imgRedCrack",168.6,(.50,.40,1.50),(.50,.72,1.40), C, 0, "", (.5,.5,1.25), (.5,.5,1.0), "wWing"),
 # ブリッジ:静寂(無彩色・遠くの人影)
 ("imgTransistor",172.9,(.50,.30,1.10),(.50,.27,1.18), 0, .6, "", (.5,.28,1.0), (.5,.24,1.05)),
 ("pv_red_blue_worlds",178.05,(.62,.60,1.20),(.68,.66,1.55), 0, 1.4, "", (.5,.62,1.0), (.60,.555,1.2)),
 ("pv_crystal_rose",187.5,(.50,.36,1.25),(.50,.30,1.55), (0, 1), 1.2, "", (.5,.40,1.0), (.5,.33,1.12)),
 (None,       195.3, None, None, 0, 0, "", None, None),
]
# ソロ:いちばん動く。拍に合わせて4拍・2拍で切る(全42拍)。舞台と物語を交互に
BEAT = (S1 - S0) / 42
SOLO = [
 (4, "mvStage",        (.60,.50,2.2), (.44,.40,1.8), "P", (.64,.46,1.9), (.44,.38,1.5)),
 (2, "pv_memory_echo", (.80,.80,1.8), (.45,.60,1.5), "",  (.5,.88,1.1), (.5,.60,1.0)),
 (2, "mvStage",        (.45,.30,2.0), (.55,.32,1.6), "P", (.40,.28,2.2), (.55,.30,1.8)),
 (4, "pv_red_blue_worlds", (.75,.80,1.8), (.68,.60,1.5), "", (.5,.66,1.1), (.55,.54,1.0)),
 (2, "imgGdWhip",      (.35,.85,1.7), (.70,.45,1.3), "",  (.45,.78,1.2), (.55,.50,1.1)),
 (2, "imgRosy",        (.85,.55,2.0), (.35,.25,1.6), "",  (.6,.50,1.3), (.45,.20,1.1)),
 (2, "mvStage",        (.42,.48,1.9), (.60,.46,2.2), "P", (.42,.50,1.7), (.62,.44,2.1)),
 (2, "imgGdAfter",     (.55,.55,1.7), (.42,.20,1.5), "",  (.5,.55,1.1), (.5,.16,1.0)),
 (4, "pv_red_blue_worlds", (.60,.32,1.8), (.32,.18,1.6), "", (.6,.22,1.2), (.42,.12,1.0)),
 (2, "sprSakuyaKen",   (.85,.45,1.9), (.42,.20,1.6), "",  (.6,.48,1.2), (.45,.18,1.05)),
 (2, "imgRedCrack",    (.75,.30,1.5), (.45,.60,1.3), "",  (.6,.25,1.1), (.5,.62,1.0)),
 (2, "mvStage",        (.52,.40,1.0), (.50,.32,2.0), "P", (.5,.5,1.0), (.5,.34,1.9)),
 (2, "pv_memory_echo", (.30,.50,1.7), (.62,.22,1.7), "",  (.4,.30,1.2), (.55,.19,1.1)),
 (4, "imgEdBg",        (.35,.50,1.7), (.55,.27,1.4), "",  (.5,.50,1.1), (.5,.26,1.0)),
]
k = 0
for n_, nm, p, q, w, wp, wq in SOLO: ROWS.append((nm, S0 + k * BEAT, p, q, C, 0, w, wp, wq)); k += n_
ROWS += [
 ("pv_red_blue_worlds", S0 + k * BEAT, (.50,.45,1.35), (.50,.50,1.00), C, 0, "", "split", "split"),   # 2人が同じ世界にいると分かる
 # ラスサビ:届きそうな距離
 ("mvRose",   S1,    (.50,.60,1.15),(.50,.36,1.00), C, 0, "P", (.5,.80,1.0), (.5,.28,1.0)),
 ("mvHand",   227.1, (.50,.35,1.05),(.58,.62,1.35), C, 0, "", (.5,.17,1.0), (.5,.62,1.0)),
 ("pv_glass_between",231.75,(.50,.45,1.00),(.50,.42,1.14), C, .5, "", (.5,.30,1.0), (.5,.34,1.0)),
 ("pv_glass_between",236.1,(.52,.48,2.00),(.52,.49,1.80), C, 0, "", (.51,.50,1.5), (.51,.49,1.3)),    # 手と手。触れる直前
 # アウトロ:同じ街、違う光
 ("mvStreet", 242.5, (.42,.50,1.00),(.58,.50,1.30), C, 1.2, "", (.5,.5,1.0), (.6,.45,1.3)),
 ("pv_petals_gaze",253.25,(.50,.42,1.02),(.46,.30,1.28), C, 1.5, "", (.5,.38,1.0), (.5,.27,1.05)),
 ("imgTitle", 269.0, (.60,.50,1.40),(.55,.42,1.18), C, 1.8, "", (.5,.6,1.25,.68), (.5,.5,1.0,.68)),
]
SH = []
for i, r in enumerate(ROWS):
    n, a, p, q, c, xf, w, wp, wq = r[:9]; e = ROWS[i + 1][1] if i + 1 < len(ROWS) else B; assert e > a, r
    SH.append((r[9] if WIDE and len(r) > 9 else n, a, e, wp if WIDE else p, wq if WIDE else q, c, xf, w))
SRC = {}
def src(n):
    if n not in SRC: SRC[n] = Image.open((glob.glob(f"{D}/hi/{n}.*") + glob.glob(f"{D}/img/{n}.*"))[0]).convert("RGB")
    return SRC[n]
def grade(im, c):
    if c >= 1: return ImageEnhance.Contrast(im).enhance(1.05)
    g = im.convert("L"); cold = Image.merge("RGB", [g.point(lambda v, k=k: int(v * k)) for k in (.62, .74, .92)])
    return Image.blend(cold, im, min(1, .10 + c))
BG = {}
def whole(im, p, q, e):   # 縦長の絵をまるごと。左右は同じ絵をぼかした背景へ溶かす
    k = id(im)
    if k not in BG:
        r = W / im.width; b = im.resize((W, int(im.height * r))); y = (b.height - H) // 2
        BG[k] = ImageEnhance.Brightness(b.crop((0, y, W, y + H)).filter(ImageFilter.GaussianBlur(60))).enhance(.8)
    x, y, z, px = [u + (v - u) * e for u, v in zip(p, q)]
    r = H / im.height * z; w = int(im.width * r); y0 = min(max(0, y * im.height - H / r / 2), im.height - H / r)
    a = im.transform((w, H), Image.AFFINE, (1 / r, 0, 0, 0, 1 / r, y0), Image.BICUBIC)
    f = int(w * .38); m = Image.new("L", (w, 1)); m.putdata([int(255 * (3 * u * u - 2 * u ** 3)) for u in (min(1, i / f, (w - 1 - i) / f) for i in range(w))])
    out = BG[k].copy(); out.paste(a, (int(px * W - w / 2), 0), m.resize((w, H))); return out
def shot(s, t):
    n, a, b, p, q, c = s[:6]
    if n is None: return Image.new("RGB", (W, H))
    e = min(1.15, max(0, (t - a) / (b - a))); im = src(n)
    if isinstance(c, tuple): c = c[0] + (c[1] - c[0]) * min(1, e)
    if p == "split":      # 左にエルザ、右にユウジ。1枚の絵の2か所を、境目を溶かして並べる
        def part(x, y, z):
            r = max(960 / im.width, H / im.height) * z; w, h = 1100 / r, H / r
            x0 = min(max(0, x * im.width - w / 2), im.width - w); y0 = min(max(0, y * im.height - h / 2), im.height - h)
            return im.transform((1100, H), Image.AFFINE, (w / 1100, 0, x0, 0, h / H, y0), Image.BICUBIC)
        k = 1.75 - .2 * e; m = Image.new("L", (1100, 1)); m.putdata([min(255, int(i / 280 * 255)) for i in range(1100)])
        out = Image.new("RGB", (W, H)); out.paste(part(.36, .17, k), (0, 0)); out.paste(part(.66, .62, k), (W - 1100, 0), m.resize((1100, H))); return grade(out, c)
    if len(p) == 4: return grade(whole(im, p, q, e), c)
    x, y, z = [u + (v - u) * e for u, v in zip(p, q)]
    r = max(W / im.width, H / im.height) * z; w, h = W / r, H / r      # 小数のまま切り出して、にじむような滑らかさにする
    x0 = min(max(0, x * im.width - w / 2), im.width - w); y0 = min(max(0, y * im.height - h / 2), im.height - h)
    return grade(im.transform((W, H), Image.AFFINE, (w / W, 0, x0, 0, h / H, y0), Image.BICUBIC), c)
random.seed(5150)
RAIN = [(random.random(), random.random(), random.uniform(1.3, 2.4), random.randint(40, 110)) for _ in range(90)]
PET = [(random.random(), random.random(), random.uniform(.10, .34), random.uniform(20, 44), random.random() * 6.28) for _ in range(20)]
PETAL = [(math.cos(a_), .62 * math.sin(a_) * (1 - .45 * math.cos(a_))) for a_ in [i * math.pi / 12 for i in range(24)]]   # 片側がすぼまった花びら
def weather(fr, t, w):
    if not w: return fr
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    if w == "R":
        for x, y, v, l in RAIN:
            yy = (y + v * (t - A)) % 1.1 * H - 60; xx = x * W - yy * .05
            d.line((xx, yy, xx - l * .05, yy + l), fill=(200, 215, 235, 58), width=2)
    else:
        for x, y, v, r, ph in PET:
            u = t % 60; yy = (y + v * u) % 1.15 * H - 80; xx = (x + .05 * math.sin(u * 1.3 + ph) - v * .35 * u) % 1.1 * W - 40
            k = abs(math.cos(u * 2.2 + ph)) * .8 + .2; an = ph + u; ca, sa = math.cos(an), math.sin(an)
            pts = [(xx + ca * px * r - sa * py * r * k, yy + sa * px * r + ca * py * r * k) for px, py in PETAL]
            d.polygon(pts, fill=(205, 22, 52, 215) if r < 32 else (150, 8, 34, 175))
        L = L.filter(ImageFilter.GaussianBlur(1.6))
    return Image.alpha_composite(fr.convert("RGBA"), L)
FONT = ImageFont.truetype([f for f in glob.glob(f"{D}/font/**/*.ttf", recursive=True) if "hippori" in f and "Bold" in f][0], 40)
TY = 950 if WIDE else 1560
TX = []
for a, b, s in LY:
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L); w = d.textlength(s, font=FONT); assert w < W - 120, s
    d.text(((W - w) / 2, TY), s, font=FONT, fill=(0, 0, 0, 230)); L = L.filter(ImageFilter.GaussianBlur(6)); L = Image.alpha_composite(L, L)
    ImageDraw.Draw(L).text(((W - w) / 2, TY), s, font=FONT, fill=(255, 246, 248, 255)); TX.append((a, b, L))
def title(sub, y):
    f = ImageFont.truetype([f for f in glob.glob(f"{D}/font/**/*.ttf", recursive=True) if "inzel" in f and "Regular" in f][0], 76); g = f.font_variant(size=30)
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L); cx = W * .30 if WIDE else W / 2
    for ln, k in (("CYBER ROSE", 0), ("CRIMSON", 104)): d.text((cx, y + k), ln, font=f, fill=(255, 240, 244, 255), anchor="mm")
    d.text((cx, y + 210), sub, font=g, fill=(255, 225, 232, 230), anchor="mm")
    G = L.filter(ImageFilter.GaussianBlur(14)); return Image.alpha_composite(G, L)
TT = 430 if WIDE else 520
TX += [(16.0, 23.0, title("shou.5150", TT)), (273.5, B - 1.5, title("shouhei.vercel.app", TT))]
HITS = (HIT, 142.6, S0, S1)
def frame(t):
    i = max(k for k, s in enumerate(SH) if s[1] <= t + 1e-6); s = SH[i]; fr = shot(s, t)
    if s[6] and t < s[1] + s[6]: fr = Image.blend(shot(SH[i - 1], t), fr, (t - s[1]) / s[6])
    fr = weather(fr, t, s[7]).convert("RGB")
    if t < A + 1: fr = Image.blend(Image.new("RGB", (W, H)), fr, t - A)
    for x in (68.5, 195.3):
        if x - .75 < t < x: fr = Image.blend(fr, Image.new("RGB", (W, H)), (t - x + .75) / .75)
    for x in HITS:
        if x <= t < x + .5: fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 232, 236)), .75 * (1 - (t - x) / .5) ** 2)
    if t > B - 2.5: fr = Image.blend(fr, Image.new("RGB", (W, H)), min(1, (t - B + 2.5) / 2.3))
    for a, b, L in TX:
        if a <= t < b:
            k = max(0, min(1, (t - a) / .15, (b - t) / .25)); l = L.copy(); l.putalpha(L.split()[3].point(lambda v: int(v * k)))
            fr = Image.alpha_composite(fr.convert("RGBA"), l).convert("RGB")
    return fr
cw, ch, col = (400, 225, 7) if WIDE else (230, 409, 10)
def small(t): return frame(t).resize((cw, ch))
if "--still" in sys.argv:
    k = sys.argv.index("--still"); ts = [float(x) for x in sys.argv[k + 1].split(",")]
    S = Image.new("RGB", (col * (cw + 6), -(-len(ts) // col) * (ch + 26))); d = ImageDraw.Draw(S)
    from multiprocessing import get_context
    with get_context("fork").Pool(os.cpu_count()) as pool: ims = pool.map(small, ts)
    for i, im in enumerate(ims): x, y = i % col * (cw + 6), i // col * (ch + 26); S.paste(im, (x, y + 24)); d.text((x + 4, y + 6), f"{ts[i]:.1f}", fill="white")
    S.save(sys.argv[k + 2]); sys.exit()
N = int((B - A) * FPS)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-ss", str(A), "-t", str(B - A), "-i", MP3, "-map", "0:v", "-map", "1:a", "-af", f"afade=t=in:d=0.8,afade=t=out:st={B-A-2}:d=2",
    "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
def raw(n): return frame(A + n / FPS).tobytes()
from multiprocessing import get_context
with get_context("fork").Pool(os.cpu_count()) as pool:
    for b_ in pool.imap(raw, range(N), chunksize=4): ff.stdin.write(b_)
ff.stdin.close(); assert ff.wait() == 0; print("wrote", N, "frames")
