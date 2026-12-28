"""PV「もう一度、逢いに行く」案の試作:Bメロ〜サビ1(0:47〜1:40)だけを書き出す。
使い方: python proto_a.py WORK 曲.mp3 出力.mp4 [--still 秒,秒 out.png]
考え方: 前半は寒色・雨・相手の不在。サビの頭で初めて紅が鮮明になる。揺れ・グリッチ・脈打ちは使わない。
"""
import sys, os, json, math, random, subprocess, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
D, MP3, OUT = sys.argv[1:4]
W, H, FPS = 1080, 1920, 30
A, B, HIT = 47.443, 99.885, 69.303
HERE = os.path.dirname(os.path.abspath(__file__))
LY = [l for l in json.load(open(os.path.join(HERE, "timing_shin.json")))["lyrics"] if A - .01 <= l[0] < B - .01]
# 絵, 始, 終, (中心x, 中心y, 倍率) 始→終, 色(0=寒色 1=そのまま), 前との重なり秒
SH = [
 ("imgCity",  A,     52.989, (.35,.45,1.10), (.65,.48,1.10), 0, 0),      # 街:遠くの紅い月
 ("imgKobo2", 52.989,58.536, (.50,.50,1.02), (.42,.66,1.45), .12, .9),   # 誰もいない椅子へ寄る
 ("imgTitle", 58.536,63.896, (.55,.45,1.22), (.62,.52,1.42), 0, .9),     # 後ろ姿
 ("mvFace",   63.896,68.35,  (.30,.45,1.00), (.32,.42,1.14), .15, .7),   # 目
 (None,       68.35, HIT,    None, None, 0, 0),                          # サビ前、ひと呼吸の暗転
 ("mvRose",   HIT,   71.22,  (.50,.38,1.00), (.50,.38,1.06), 1, 0),
 ("imgEdBg",  71.22, 76.961, (.30,.60,1.55), (.50,.30,1.18), 1, 0),      # 肩越しに振り向く
 ("mvStage",  76.961,80.81,  (.49,.45,1.05), (.49,.42,1.25), 1, 0),
 ("imgRosy",  80.81, 84.66,  (.60,.62,1.70), (.48,.20,1.55), 1, 0),      # 剣から顔へ
 ("imgCalm",  84.66, 88.47,  (.50,.40,1.05), (.50,.32,1.20), 1, 0),
 ("mvStage",  88.47, 92.275, (.44,.30,1.90), (.52,.30,1.75), 1, 0),      # 歌う寄り
 ("mvStreet", 92.275,B,      (.50,.45,1.00), (.55,.50,1.45), 1, .5),     # 街へ踏み出す
]
SRC = {}
def src(n):
    if n not in SRC: SRC[n] = Image.open(f"{D}/img/{n}.jpg").convert("RGB")
    return SRC[n]
def grade(im, c):
    if c >= 1: return ImageEnhance.Contrast(im).enhance(1.05)
    g = im.convert("L"); cold = Image.merge("RGB", [g.point(lambda v, k=k: int(v * k)) for k in (.62, .74, .92)])
    return Image.blend(cold, im, .10 + c)
def shot(s, t):
    n, a, b, p, q, c, _ = s
    if n is None: return Image.new("RGB", (W, H))
    e = min(1.15, max(0, (t - a) / (b - a))); im = src(n)
    x, y, z = [u + (v - u) * e for u, v in zip(p, q)]
    r = max(W / im.width, H / im.height) * z; w, h = W / r, H / r      # 小数のまま切り出して、にじむような滑らかさにする
    x0 = min(max(0, x * im.width - w / 2), im.width - w); y0 = min(max(0, y * im.height - h / 2), im.height - h)
    return grade(im.transform((W, H), Image.AFFINE, (w / W, 0, x0, 0, h / H, y0), Image.BICUBIC), c)
random.seed(5150)
RAIN = [(random.random(), random.random(), random.uniform(1.3, 2.4), random.randint(40, 110)) for _ in range(90)]
PET = [(random.random(), random.random(), random.uniform(.10, .34), random.uniform(20, 44), random.random() * 6.28) for _ in range(20)]
def weather(fr, t):
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    if t < 53.4 or 58.9 < t < 68.35:   # 工房は室内なので降らせない
        for x, y, v, l in RAIN:
            yy = (y + v * (t - A)) % 1.1 * H - 60; xx = x * W - yy * .05
            d.line((xx, yy, xx - l * .05, yy + l), fill=(200, 215, 235, 58), width=2)
    elif t >= HIT and not (71.22 <= t < 76.961 or 80.81 <= t < 88.47):   # 顔の寄りでは降らせない(傷やシミに見える)
        for x, y, v, r, ph in PET:
            u = t - HIT; yy = (y + v * u) % 1.15 * H - 80; xx = (x + .05 * math.sin(u * 1.3 + ph) - v * .35 * u) % 1.1 * W - 40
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
def frame(t):
    i = max(k for k, s in enumerate(SH) if s[1] <= t + 1e-6); s = SH[i]; fr = shot(s, t)
    if s[6] and t < s[1] + s[6]: fr = Image.blend(shot(SH[i - 1], t), fr, (t - s[1]) / s[6])
    fr = weather(fr, t).convert("RGB")
    if t < A + 1: fr = Image.blend(Image.new("RGB", (W, H)), fr, t - A)
    if 67.6 < t < 68.35: fr = Image.blend(fr, Image.new("RGB", (W, H)), (t - 67.6) / .75)
    if HIT <= t < HIT + .5: fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 232, 236)), .75 * (1 - (t - HIT) / .5) ** 2)
    if t > B - .8: fr = Image.blend(fr, Image.new("RGB", (W, H)), min(1, (t - B + .8) / .7))
    for a, b, L in TX:
        if a <= t < b and not 68.35 < t < HIT:
            k = max(0, min(1, (t - a) / .35, (b - t) / .3)); l = L.copy(); l.putalpha(L.split()[3].point(lambda v: int(v * k)))
            fr = Image.alpha_composite(fr.convert("RGBA"), l).convert("RGB")
    return fr
if "--still" in sys.argv:
    k = sys.argv.index("--still"); ts = [float(x) for x in sys.argv[k + 1].split(",")]
    S = Image.new("RGB", (len(ts) * 276, 480))
    for i, t in enumerate(ts): S.paste(frame(t).resize((270, 480)), (i * 276, 0))
    S.save(sys.argv[k + 2]); sys.exit()
N = int((B - A) * FPS)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-ss", str(A), "-t", str(B - A), "-i", MP3, "-map", "0:v", "-map", "1:a", "-af", f"afade=t=in:d=0.8,afade=t=out:st={B-A-1.2}:d=1.2",
    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
def raw(n): return frame(A + n / FPS).tobytes()
from multiprocessing import get_context
with get_context("fork").Pool(os.cpu_count()) as pool:
    for b_ in pool.imap(raw, range(N), chunksize=4): ff.stdin.write(b_)
ff.stdin.close(); assert ff.wait() == 0; print("wrote", N, "frames")
