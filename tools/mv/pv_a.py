"""PV「もう一度、逢いに行く」フル尺(4:47)。探す→決意→抗う→逢いに行く。
使い方: python pv_a.py WORK 曲.mp3 出力.mp4 [--still 秒,秒 out.png]
決めごと: 前半は寒色と雨。サビ1の頭で初めて紅。差し出す手と、ガラス越しの2人はラスサビまで見せない。
          ブリッジはほぼ無彩色で動かさない。いちばん動くのはソロ。揺れ・グリッチ・SDは使わない。
"""
import sys, os, json, math, random, subprocess, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
D, MP3, OUT = sys.argv[1:4]
W, H, FPS = 1080, 1920, 30
A, B, HIT = 0.0, 287.2, 69.303
HERE = os.path.dirname(os.path.abspath(__file__))
LY = [l for l in json.load(open(os.path.join(HERE, "timing_shin.json")))["lyrics"]]
# 絵, 始, 終, (中心x, 中心y, 倍率) 始→終, 色(0=寒色 1=そのまま。組なら変化), 前との重なり秒, 降るもの(R=雨 P=花びら)
C = 1
SH = [
 # イントロ:予感
 ("pv_crystal_rose", 0,    8.2,   (.50,.32,1.45), (.50,.38,1.12), 0, 0, ""),
 ("mvStreet", 8.2,   15.0,  (.42,.50,1.00), (.58,.50,1.12), 0, 1.2, "R"),
 ("imgTitle", 15.0,  29.314,(.55,.42,1.18), (.60,.50,1.40), 0, 1.2, "R"),
 # 1番A〜B:探す(相手の不在)
 ("imgMatsuri",29.314,33.846,(.50,.45,1.05),(.50,.50,1.22), 0, .8, "R"),
 ("imgPod",   33.846,38.425,(.50,.35,1.12), (.50,.30,1.30), .1, .8, ""),
 ("imgKitchen",38.425,43.003,(.35,.55,1.10),(.55,.66,1.32), .12, .8, ""),
 ("imgCalm",  43.003,47.443,(.45,.40,1.25), (.45,.36,1.36), 0, .8, "R"),
 ("imgCity",  47.443,52.989,(.35,.45,1.10), (.65,.48,1.10), 0, .8, "R"),
 ("imgKobo2", 52.989,58.536,(.50,.50,1.02), (.42,.66,1.45), .12, .9, ""),
 ("pv_memory_echo",58.536,63.896,(.30,.18,1.75),(.42,.18,1.62), 0, .9, ""),
 ("mvFace",   63.896,68.35, (.30,.45,1.00), (.32,.42,1.14), .15, .7, "R"),
 (None,       68.35, HIT,   None, None, 0, 0, ""),
 # サビ1:決意
 ("mvRose",   HIT,   71.22, (.50,.38,1.00), (.50,.38,1.06), C, 0, "P"),
 ("imgEdBg",  71.22, 76.961,(.30,.60,1.55), (.50,.30,1.18), C, 0, ""),
 ("mvStage",  76.961,80.81, (.49,.45,1.05), (.49,.42,1.25), C, 0, "P"),
 ("imgRosy",  80.81, 84.66, (.60,.62,1.70), (.48,.20,1.55), C, 0, ""),
 ("imgCalm",  84.66, 88.47, (.50,.40,1.05), (.50,.32,1.20), C, 0, ""),
 ("mvStage",  88.47, 92.275,(.44,.30,1.90), (.52,.30,1.75), C, 0, "P"),
 ("pv_memory_echo",92.275,99.885,(.62,.72,1.50),(.55,.45,1.02), C, .4, ""),  # 雨の中へ踏み出す
 # 2番A〜B:障害
 ("sprEleven",99.885,105.135,(.50,.35,1.15),(.50,.30,1.32), .3, .9, ""),
 ("imgGdRise",105.135,110.293,(.50,.60,1.05),(.50,.40,1.25), C, .7, ""),
 ("imgGdWhip",110.293,115.496,(.40,.80,1.40),(.55,.45,1.10), C, 0, ""),
 ("imgGdFall",115.496,120.653,(.40,.55,1.05),(.30,.68,1.45), C, .5, ""),
 ("imgUsConduct",120.653,126.153,(.50,.45,1.05),(.50,.38,1.35), C, .7, ""),
 ("imgKurama",126.153,131.607,(.55,.40,1.10),(.45,.36,1.35), C, .7, ""),
 ("imgDaiseido",131.607,137.107,(.50,.60,1.05),(.50,.45,1.35), C, .7, ""),
 ("sprSakuyaKen",137.107,142.56,(.65,.42,1.60),(.45,.22,1.45), C, .4, ""),
 # サビ2:抗う(紅と青がぶつかる)
 ("imgRedCrack",142.56,146.4,(.50,.70,1.35),(.50,.45,1.02), C, 0, ""),
 ("mvStage",  146.4, 150.264,(.50,.45,1.30),(.49,.40,1.05), C, 0, "P"),
 ("imgGdAfter",150.264,154.1,(.50,.75,1.50),(.42,.30,1.30), C, 0, ""),
 ("imgSession4",154.1,157.967,(.50,.60,1.25),(.50,.45,1.02), C, 0, ""),
 ("mvFace",   157.967,161.8,(.34,.42,1.20), (.30,.45,1.02), C, 0, ""),
 ("imgRosy",  161.8, 165.671,(.50,.22,1.70),(.50,.40,1.10), C, 0, ""),
 ("imgUsFalter",165.671,169.5,(.50,.40,1.05),(.50,.38,1.20), C, 0, ""),
 ("imgUsBreak",169.5,173.375,(.50,.38,1.20),(.50,.35,1.32), C, 0, ""),
 # ブリッジ:静寂(無彩色・遠くの人影)
 ("imgTransistor",173.375,179.078,(.50,.30,1.10),(.50,.27,1.18), 0, 1.0, ""),
 ("pv_red_blue_worlds",179.078,190.485,(.62,.60,1.20),(.68,.66,1.55), 0, 1.4, ""),
 ("pv_crystal_rose",190.485,195.5,(.50,.36,1.25),(.50,.30,1.55), (0, 1), 1.2, ""),
 (None,       195.5, 196.282,None, None, 0, 0, ""),
]
# ソロ:いちばん動く。舞台と物語を1小節ずつ交互に
s0, s1 = 196.282, 223.421
SOLO = [
 ("mvStage",        (.60,.50,2.2), (.44,.40,1.8), "P"),
 ("pv_memory_echo", (.80,.86,1.8), (.45,.60,1.5), ""),
 ("mvStage",        (.45,.30,2.0), (.55,.32,1.6), "P"),
 ("pv_red_blue_worlds", (.75,.86,1.8), (.68,.62,1.5), ""),
 ("imgGdWhip",      (.35,.85,1.7), (.70,.45,1.3), ""),
 ("imgRosy",        (.85,.62,2.0), (.35,.30,1.6), ""),
 ("mvStage",        (.42,.48,1.9), (.60,.46,2.2), "P"),
 ("pv_red_blue_worlds", (.60,.32,1.8), (.32,.18,1.6), ""),
 ("sprSakuyaKen",   (.85,.45,1.9), (.42,.20,1.6), ""),
 ("imgRedCrack",    (.75,.30,1.5), (.45,.60,1.3), ""),
 ("mvStage",        (.52,.40,1.0), (.50,.32,2.0), "P"),
 ("pv_memory_echo", (.30,.60,1.7), (.62,.22,1.7), ""),
]
st = (s1 - s0) / (len(SOLO) + 2)
SH += [(n, s0 + k * st, s0 + (k + 1) * st, p, q, C, 0, w) for k, (n, p, q, w) in enumerate(SOLO)]
SH += [
 ("pv_red_blue_worlds", s0 + 12 * st, s1, (.50,.45,1.35), (.50,.50,1.00), C, 0, ""),   # 2人が同じ世界にいると分かる
 # ラスサビ:届きそうな距離
 ("mvRose",   s1,     228.003,(.50,.60,1.15),(.50,.36,1.00), C, 0, "P"),
 ("mvHand",   228.003,233.003,(.50,.35,1.05),(.58,.62,1.35), C, 0, ""),
 ("pv_glass_between",233.003,237.912,(.50,.45,1.00),(.50,.42,1.14), C, .5, ""),
 ("pv_glass_between",237.912,242.957,(.52,.48,2.00),(.52,.49,1.80), C, 0, ""),       # 手と手。触れる直前
 # アウトロ:同じ街、違う光
 ("mvStreet", 242.957,257.324,(.42,.50,1.00),(.58,.50,1.30), C, 1.2, ""),
 ("pv_petals_gaze",257.324,271.73,(.50,.42,1.02),(.46,.30,1.28), C, 1.5, ""),
 ("imgTitle", 271.73, B,      (.60,.50,1.40),(.55,.42,1.18), C, 1.8, ""),
]
assert all(abs(a[2] - b[1]) < 1e-6 for a, b in zip(SH, SH[1:])), "場面のすき間"
SRC = {}
def src(n):
    if n not in SRC: SRC[n] = Image.open(glob.glob(f"{D}/img/{n}.*")[0]).convert("RGB")
    return SRC[n]
def grade(im, c):
    if c >= 1: return ImageEnhance.Contrast(im).enhance(1.05)
    g = im.convert("L"); cold = Image.merge("RGB", [g.point(lambda v, k=k: int(v * k)) for k in (.62, .74, .92)])
    return Image.blend(cold, im, min(1, .10 + c))
def shot(s, t):
    n, a, b, p, q, c = s[:6]
    if n is None: return Image.new("RGB", (W, H))
    e = min(1.15, max(0, (t - a) / (b - a))); im = src(n)
    if isinstance(c, tuple): c = c[0] + (c[1] - c[0]) * min(1, e)
    x, y, z = [u + (v - u) * e for u, v in zip(p, q)]
    r = max(W / im.width, H / im.height) * z; w, h = W / r, H / r      # 小数のまま切り出して、にじむような滑らかさにする
    x0 = min(max(0, x * im.width - w / 2), im.width - w); y0 = min(max(0, y * im.height - h / 2), im.height - h)
    return grade(im.transform((W, H), Image.AFFINE, (w / W, 0, x0, 0, h / H, y0), Image.BICUBIC), c)
random.seed(5150)
RAIN = [(random.random(), random.random(), random.uniform(1.3, 2.4), random.randint(40, 110)) for _ in range(90)]
PET = [(random.random(), random.random(), random.uniform(.10, .34), random.uniform(20, 44), random.random() * 6.28) for _ in range(20)]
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
            pts = [(xx + ca * px * r - sa * py * r * k, yy + sa * px * r + ca * py * r * k) for px, py in ((-1, 0), (-.4, -.7), (.6, -.55), (1, 0), (.5, .6), (-.4, .6))]
            d.polygon(pts, fill=(205, 22, 52, 215) if r < 32 else (150, 8, 34, 175))
        L = L.filter(ImageFilter.GaussianBlur(1.6))
    return Image.alpha_composite(fr.convert("RGBA"), L)
FONT = ImageFont.truetype([f for f in glob.glob(f"{D}/font/**/*.ttf", recursive=True) if "hippori" in f and "Bold" in f][0], 40)
TX = []
for a, b, s in LY:
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L); w = d.textlength(s, font=FONT); assert w < W - 120, s
    d.text(((W - w) / 2, 1560), s, font=FONT, fill=(0, 0, 0, 230)); L = L.filter(ImageFilter.GaussianBlur(7))
    ImageDraw.Draw(L).text(((W - w) / 2, 1560), s, font=FONT, fill=(255, 246, 248, 255)); TX.append((a, b, L))
def title(sub, y):
    f = ImageFont.truetype([f for f in glob.glob(f"{D}/font/**/*.ttf", recursive=True) if "inzel" in f and "Regular" in f][0], 76); g = f.font_variant(size=30)
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    for ln, k in (("CYBER ROSE", 0), ("CRIMSON", 104)): d.text((W / 2, y + k), ln, font=f, fill=(255, 240, 244, 255), anchor="mm")
    d.text((W / 2, y + 210), sub, font=g, fill=(255, 225, 232, 230), anchor="mm")
    G = L.filter(ImageFilter.GaussianBlur(14)); return Image.alpha_composite(G, L)
TX += [(17.5, 23.5, title("shou.5150", 520)), (275.5, B - 1.5, title("shouhei.vercel.app", 520))]
HITS = (HIT, 142.56, s0, s1)
def frame(t):
    i = max(k for k, s in enumerate(SH) if s[1] <= t + 1e-6); s = SH[i]; fr = shot(s, t)
    if s[6] and t < s[1] + s[6]: fr = Image.blend(shot(SH[i - 1], t), fr, (t - s[1]) / s[6])
    fr = weather(fr, t, s[7]).convert("RGB")
    if t < A + 1: fr = Image.blend(Image.new("RGB", (W, H)), fr, t - A)
    for x in (68.35, 195.5):
        if x - .75 < t < x: fr = Image.blend(fr, Image.new("RGB", (W, H)), (t - x + .75) / .75)
    for x in HITS:
        if x <= t < x + .5: fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 232, 236)), .75 * (1 - (t - x) / .5) ** 2)
    if t > B - 2.5: fr = Image.blend(fr, Image.new("RGB", (W, H)), min(1, (t - B + 2.5) / 2.3))
    for a, b, L in TX:
        if a <= t < b and not 68.35 < t < HIT:
            k = max(0, min(1, (t - a) / .35, (b - t) / .3)); l = L.copy(); l.putalpha(L.split()[3].point(lambda v: int(v * k)))
            fr = Image.alpha_composite(fr.convert("RGBA"), l).convert("RGB")
    return fr
def small(t): return frame(t).resize((230, 409))
if "--still" in sys.argv:
    k = sys.argv.index("--still"); ts = [float(x) for x in sys.argv[k + 1].split(",")]
    cw = 230; ch = 409; col = 10; S = Image.new("RGB", (col * (cw + 6), -(-len(ts) // col) * (ch + 26))); d = ImageDraw.Draw(S)
    from multiprocessing import get_context
    with get_context("fork").Pool(os.cpu_count()) as pool: ims = pool.map(small, ts)
    for i, im in enumerate(ims): x, y = i % col * (cw + 6), i // col * (ch + 26); S.paste(im, (x, y + 24)); d.text((x + 4, y + 6), f"{ts[i]:.1f}", fill="white")
    S.save(sys.argv[k + 2]); sys.exit()
N = int((B - A) * FPS)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-ss", str(A), "-t", str(B - A), "-i", MP3, "-map", "0:v", "-map", "1:a", "-af", f"afade=t=in:d=0.8,afade=t=out:st={B-A-2}:d=2",
    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
def raw(n): return frame(A + n / FPS).tobytes()
from multiprocessing import get_context
with get_context("fork").Pool(os.cpu_count()) as pool:
    for b_ in pool.imap(raw, range(N), chunksize=4): ff.stdin.write(b_)
ff.stdin.close(); assert ff.wait() == 0; print("wrote", N, "frames")
