"""Cyber Rose Crimson MV(全尺・歌詞つき)。tools/trailer/render.py を元にしている。手順は README.md。

    python render.py WORK              # 縦 1080x1920 / 30fps → WORK/trailer_9x16.mp4
    python render.py WORK --landscape  # 横 1920x1080        → WORK/trailer_16x9.mp4
    python render.py WORK --preview    # 1/3 解像度・15fps で速く確認

WORK には make_audio.py が作った plan.json と audio.wav、img/(絵)、font/(フォント)を置く。
ショット表(どの絵を何拍目から出すか)と文字は、この下の「ショット表」「文字」を直す。
"""
import json, math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
import random
random.seed(5150)

if len(sys.argv) < 2 or sys.argv[1].startswith("--"):
    sys.exit(__doc__)
D = os.path.abspath(sys.argv[1])
IMG = os.path.join(D, "img")
FONT_JP = os.path.join(D, "font/expo-google-fonts-shippori-mincho-b1-0.4.1/600SemiBold/ShipporiMinchoB1_600SemiBold.ttf")
FONT_EN = os.path.join(D, "font/expo-google-fonts-cinzel-0.4.2/600SemiBold/Cinzel_600SemiBold.ttf")

args = sys.argv[2:]
PREVIEW = "--preview" in args
W, H = (1080, 1920)
if "--landscape" in args: W, H = 1920, 1080
SC = 1 / 3 if PREVIEW else 1
W, H = int(W * SC), int(H * SC)
FPS = 15 if PREVIEW else 30
OUT = os.path.join(D, ("mv_preview" if PREVIEW else "mv") + ("_16x9" if "--landscape" in args else "_9x16") + ".mp4")


# ======================================================================
#  MV 「Eruza: Cyber Rose Crimson (Remastered)」 全尺
#  セクションの開始時刻(秒)だけ直せば、絵の切り替えと歌詞が全部ついてくる。
#  ⚠️ 2026-12-01 時点の時刻は「推定」。Suno の歌詞表示で確かめて直す
# ======================================================================
SONG = json.load(open(os.path.join(D, "mv.json")))      # make_mv_audio で作る: bt(拍), total
bt = SONG["bt"]; TOTAL = round(SONG["total"] - .2, 2)
BAR = 4 * (bt[-1] - bt[0]) / (len(bt) - 1)
snap = lambda x: min(bt, key=lambda b: abs(b - x))

SECTIONS = SONG.get("sections") or [
 ("intro",   0.0), ("verse1", 5.7), ("pre1", 21.3), ("chorus1", 39.0),
 ("verse2", 58.5), ("pre2", 74.1), ("chorus2", 89.7), ("break", 122.3),
 ("bridge", 130.6), ("solo", 164.9), ("final", 197.3), ("outro", 252.0)]
SECTIONS = [(n, snap(t) if t > 0 else 0.0) for n, t in SECTIONS]
SEC = {n: (t, SECTIONS[i + 1][1] if i + 1 < len(SECTIONS) else TOTAL) for i, (n, t) in enumerate(SECTIONS)}

LYRICS = {
 "verse1": ["真夜中の街に　紅い月が光る", "覚えのない痛覚が背中を撫でてく", "泡沫の夢　触れ合う指先", "君のコードが　私を呼んでる"],
 "pre1":   ["記憶をアップロード　空へ投げて", "データの海で　離さないで", "仮想のキスを　本物に変えて", "今夜、運命さえ組み替える"],
 "chorus1":["エルザ　サイバーローズの花咲く夜", "未来を染める　光の香り", "エルザ　ホログラムの微笑み", "幻でもいい　そう、君となら真実"],
 "verse2": ["クロームの翼　回路の灯に開く", "冷たいループを　ふたりで抜けてく", "脆い信号が　やがて炎に変わる", "君のアルゴリズム　解き明かして"],
 "pre2":   ["記憶をアップロード　空へ投げて", "データの海で　離さないで", "仮想のキスを　本物に変えて", "今夜、マトリックスを壊すの"],
 "chorus2":["エルザ　サイバーローズの花咲く夜", "未来を染める　光の香り", "エルザ　ホログラムの微笑み", "幻でもいい　見える？ そう、君となら真実"],
 "bridge": ["ノイズ混じりの星々が　運命を組み替える", "時の裂け目で　君を探す", "オーバードライブする刻", "電脳の中で　永遠を誓う"],
 "final":  ["エルザ　銀河に咲く悲しい造花", "この宇宙（そら）で　煌めく恋の回路", "エルザ　ホログラムのその手を", "掴んだまま　リアルを越えて"],
 "outro":  ["再会の儀、脈打つ夜、もう一度逢いに行くよ", "紅い月と、壊れない約束"],
}

# 絵:セクションごとの順番。小節数で切る(コーラスは2小節、ソロは1小節で速く)
POOL = {
 "intro":   [("imgSea.jpg", "pan"), ("imgTitle.jpg", "in"), ("imgCity.jpg", "in"), ("imgSeal.jpg", "in")],
 "verse1":  [("imgCity.jpg", "in"), ("imgSeal.jpg", "in"), ("imgSalvage.jpg", "in"), ("sprN.jpg", "out")],
 "pre1":    [("imgKobo2.jpg", "in"), ("sprHmph.jpg", "out"), ("sdPurin.jpg", "in"), ("imgKitchen.jpg", "in")],
 "chorus1": [("imgRosy.jpg", "out"), ("imgMatsuri.jpg", "in"), ("sprYukata.jpg", "out"), ("imgHanabi.jpg", "in"), ("sprSmile.jpg", "out"), ("sdCocoa3.jpg", "in"), ("imgCalm.jpg", "in"), ("sdTsubusu.jpg", "in")],
 "verse2":  [("sprEleven.jpg", "in"), ("imgPod.jpg", "in"), ("sprSomei.jpg", "out"), ("sprSakuya.jpg", "in")],
 "pre2":    [("imgGdRise.jpg", "in"), ("imgGdWhip.jpg", "out"), ("imgGdFall.jpg", "in"), ("imgKurama.jpg", "in")],
 "chorus2": [("imgGdAfter.jpg", "out"), ("imgUsVs.jpg", "in"), ("imgUsConduct.jpg", "out"), ("imgSession4.jpg", "in"), ("sprSakuyaKen.jpg", "out"), ("imgUsFalter.jpg", "in"), ("imgRedCrack.jpg", "out"), ("imgUsBreak.jpg", "in")],
 "break":   [("imgDaiseido.jpg", "in")],
 "bridge":  [("imgTransistor.jpg", "in"), ("imgStage4.jpg", "out"), ("imgTrWing.jpg", "in"), ("sprMizuki.jpg", "in")],
 "solo":    [("imgSession4.jpg", "in"), ("imgRosy.jpg", "out"), ("imgRedCrack.jpg", "in"), ("imgGdWhip.jpg", "out"), ("sprSakuyaKen.jpg", "in"), ("sprSomei.jpg", "out"), ("imgUsConduct.jpg", "in"), ("imgTrWing.jpg", "out")],
 "final":   [("imgStage4.jpg", "in"), ("imgRedCrack.jpg", "out"), ("imgTransistor.jpg", "in"), ("sprSmile.jpg", "out"), ("imgKurama.jpg", "in"), ("imgSession4.jpg", "out"), ("imgCalm.jpg", "in"), ("imgRosy.jpg", "out")],
 "outro":   [("imgKobo2.jpg", "in"), ("imgEdBg.jpg", "in"), ("imgTitle.jpg", "in")],
}
BARS_PER = {"intro": 8, "verse1": 4, "pre1": 4, "chorus1": 1, "verse2": 4, "pre2": 2, "chorus2": 1, "break": 99, "bridge": 4, "solo": 1, "final": 1, "outro": 8}

shots = []
def S(img, t0, t1, mv="in", fx=.5, fy=.42, amt=.12):
    shots.append(dict(img=img, t0=t0, t1=t1, mv=mv, fx=fx, fy=fy, amt=amt))
XF = {}
FLASH = []
for name, (a, b) in SEC.items():
    pool = POOL[name]; step = BARS_PER[name] * BAR; t = a; k = 0
    while t < b - .05:
        t1 = min(b, t + step)
        if b - t1 < step * .5: t1 = b
        img, mv = pool[k % len(pool)]
        if step < 3:   # 速いカット(v2):動きを回して変化をつけ、2周目は同じ絵を寄りで切る
            mv = ["in", "pan", "out", "tilt"][k % 4]
            if k >= len(pool): S(img, t, t1, "out", .5, .32, amt=.30)
            else: S(img, t, t1, mv, amt=.10)
        else:
            S(img, t, t1, mv, amt=.12)
        t = t1; k += 1
    XF[a] = .9 if name in ("verse1", "break", "bridge", "outro") else 0
    if name in ("chorus1", "chorus2", "final", "solo"): FLASH.append((a, .55, .9))
    if name in ("chorus1", "chorus2", "final"):
        FLASH += [(s["t0"], .14, .2) for s in shots if a < s["t0"] < b]

# ---- MV専用の絵を、歌詞の行に合わせて差し込む(秒は timing.json の歌詞と同じ) ----
PINS = SONG.get("pins") or [
 ("mvStreet.jpg", 29.5, 38.75, "pan", .5, .5),      # 真夜中の街に 紅い月が光る
 ("mvFace.jpg",   38.75, 48.0, "in", .32, .45),     # 泡沫の夢 触れ合う指先
 ("mvHand.jpg",   53.5, 59.0, "in", .55, .55),      # データの海で 離さないで
 ("mvRose.jpg",   70.0, 77.75, "in", .5, .6),       # エルザ サイバーローズの花咲く夜
 ("mvStage.jpg",  85.5, 93.25, "in", .48, .42),     # エルザ ホログラムの微笑み
 ("mvStage.jpg",  144.0, 151.75, "out", .48, .42),
 ("mvFace.jpg",   159.5, 167.25, "in", .32, .45),   # ホログラムの微笑み(2回目)
 ("mvStage.jpg",  198.0, 205.8, "in", .48, .42),    # ソロの頭
 ("mvRose.jpg",   225.0, 230.0, "in", .5, .62),     # 銀河に咲く悲しい造花
 ("mvHand.jpg",   235.0, 245.0, "in", .55, .55),    # その手を 掴んだまま
 ("mvStreet.jpg", 245.0, 260.0, "pan", .5, .5),     # 再会の儀
]
for img, p0, p1, mv, fx, fy in PINS:
    if not os.path.exists(os.path.join(IMG, img)): continue
    keep = []
    for s_ in shots:
        if s_["t1"] <= p0 or s_["t0"] >= p1: keep.append(s_); continue
        if s_["t0"] < p0: keep.append(dict(s_, t1=p0))
        if s_["t1"] > p1: keep.append(dict(s_, t0=p1))
    shots[:] = keep
    S(img, p0, p1, mv, fx, fy, amt=.10)
    XF[p0] = .5
# ソロ:まとめ画像から切り出した10枚を、1小節ずつ額縁で
GALLERY = ["gMic.jpg", "gAudience.jpg", "gHall.jpg", "gEye.jpg", "gRoseHolo.jpg", "gThrone.jpg", "gCore.jpg", "gRuins.jpg", "gFaceUp.jpg"]
g0 = SEC["solo"][0] + 7.8
g1 = min([p_[1] for p_ in PINS if p_[1] > g0 + 1] + [SEC["final"][0]])   # 次の差し込み絵の頭まで(隙間を作らない)   # ソロの頭の舞台の絵のあと
if all(os.path.exists(os.path.join(IMG, g)) for g in GALLERY):
    shots[:] = [x for x in shots if x["t1"] <= g0 or x["t0"] >= g1 - .3] + [dict(x, t1=g0) for x in shots if x["t0"] < g0 < x["t1"]]
    step = (g1 - g0) / len(GALLERY)
    for k, g in enumerate(GALLERY):
        shots.append(dict(img=g, t0=g0 + k * step, t1=g0 + (k + 1) * step, mv="in", fx=.5, fy=.5, amt=.04, framed=True))
        FLASH.append((g0 + k * step, .12, .18))
shots.sort(key=lambda s_: s_["t0"])

# ---- 動画素材(WORK/vid/<名前>/0001.jpg … 24fps)----
def V(name, t0, t1, amt=.04):
    if not os.path.isdir(os.path.join(D, "vid", name)): return
    shots[:] = [x for x in shots if x["t1"] <= t0 or x["t0"] >= t1] + [dict(x, t1=t0) for x in shots if x["t0"] < t0 < x["t1"]] + [dict(x, t0=t1) for x in shots if x["t0"] < t1 < x["t1"]]
    shots.append(dict(img="vid:" + name, t0=t0, t1=t1, mv="in", fx=.5, fy=.45, amt=amt)); shots.sort(key=lambda s_: s_["t0"])
V("ribbon", 0.0, 6.0)                          # イントロ:紅い月と後ろ姿、リボン × タイトル
V("gallery", SEC["outro"][0] + 14.5, SEC["outro"][0] + 20.5)   # アウトロ:エルザの絵が並ぶ

# ---- ダイナミック演出(v2)----
HOT = {n for n in ("chorus1", "chorus2", "final", "solo")}
def sec_at(t):
    for n, (a, b) in SEC.items():
        if a <= t < b: return n
    return "outro"
PULSE = {"chorus1": .045, "chorus2": .045, "final": .055, "solo": .05, "pre1": .015, "pre2": .02, "verse1": .01, "verse2": .012, "bridge": .012}
GLITCH = []
for n in ("chorus1", "chorus2", "final", "solo", "bridge", "outro"):
    GLITCH.append((SEC[n][0], .16))
for n in ("chorus1", "chorus2", "final"):
    a, b = SEC[n]; GLITCH += [(x, .09) for i_, x in enumerate(bt) if a < x < b and i_ % 8 == 0]

texts = []
def T(lines, t0, t1, y=.80, size=50, font=FONT_JP, glow=True, track=.08, fade=.35, slam=False):
    texts.append(dict(lines=lines, t0=t0, t1=t1, y=y, size=size, font=font, glow=glow, track=track, fade=fade, slam=slam))

if SONG.get("lyrics"):   # 行ごとの時刻(timing.json)があればそれを使う
    for t0, t1, ln in SONG["lyrics"]:
        if sec_at(t0 + .6) in HOT:   # サビは大きく、叩きつける
            T([ln], t0 + .02, t1 - .1, y=.74, size=74 if len(ln) <= 14 else 62, fade=.12, slam=True)
            FLASH.append((t0 + .02, .10, .14))
        else:
            T([ln], t0 + .05, t1 - .15, y=.80, size=48 if len(ln) <= 18 else 42)
else:                    # 無ければセクションの中に等間隔
  for name, lines in LYRICS.items():
    a, b = SEC[name]; n = len(lines); seg = (b - a) / n
    for i, ln in enumerate(lines):
        t0 = snap(a + i * seg) + .05; t1 = a + (i + 1) * seg - .1
        T([ln], t0, t1, y=.80, size=48 if len(ln) <= 18 else 42)

ia, ib = SEC["intro"]
T(["CYBER ROSE", "CRIMSON"], .8, 15.5, y=.46, size=104, font=FONT_EN, track=.10, fade=.5)
T(["shou.5150"], .8, 15.5, y=.60, size=40, track=.3, fade=.5)
oa, ob = SEC["outro"]
T(["CYBER ROSE", "CRIMSON"], TOTAL - 9, TOTAL, y=.42, size=104, font=FONT_EN, track=.10, fade=.6)
T(["shouhei.vercel.app"], TOTAL - 7, TOTAL, y=.56, size=44, track=.06, fade=.6)
BODY_END = TOTAL
# ---------------- 下ごしらえ ----------------
def cover(im, w, h, scale):
    r = max(w / im.width, h / im.height) * scale
    return im.resize((max(w, int(im.width * r)), max(h, int(im.height * r))), Image.LANCZOS)

cache = {}
FIT = {}   # 横長の画面に縦長・正方形の絵を出すとき: ぼかした同じ絵を背景に、絵全体を中央に置く
LAND = W > H
for s in shots:
    if s["img"] in cache or s.get("framed") or s["img"].startswith("vid:"): continue
    im = Image.open(os.path.join(IMG, s["img"])).convert("RGB")
    cache[s["img"]] = cover(im, W, H, 1 + s["amt"] + .02)
    if LAND and im.width / im.height < 1.3:
        bg = cover(im, W, H, 1.0)
        bx, by = (bg.width - W) // 2, (bg.height - H) // 2
        bg = bg.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(int(40 * SC)))
        bg = Image.blend(bg, Image.new("RGB", (W, H), (6, 2, 12)), .45)
        FIT[s["img"]] = (bg, im)

FRAMES = {}
def framed(s, t):
    """小さい絵を引き伸ばさず、ぼかした背景の上に額縁のように置く(まとめ画像から切り出した絵用)"""
    if s["img"] not in FRAMES:
        im = Image.open(os.path.join(IMG, s["img"])).convert("RGB")
        bg = cover(im, W, H, 1.1); bx, by = (bg.width - W) // 2, (bg.height - H) // 2
        bg = bg.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(int(30 * max(SC, .4))))
        bg = Image.blend(bg, Image.new("RGB", (W, H), (6, 2, 12)), .5)
        r = min(W * .80 / im.width, H * .50 / im.height, 2.4 * SC * 3)   # 2.4倍より大きくしない
        fg = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        FRAMES[s["img"]] = (bg, fg)
    bg, fg = FRAMES[s["img"]]
    p = min(1, max(0, (t - s["t0"]) / max(.001, s["t1"] - s["t0"])))
    z = 1 + .04 * p
    f2 = fg.resize((int(fg.width * z), int(fg.height * z)), Image.BILINEAR)
    fr = bg.copy(); x = (W - f2.width) // 2; y = int(H * .40 - f2.height / 2)
    b = max(2, int(6 * SC * 3 / 3))
    ImageDraw.Draw(fr).rectangle((x - b, y - b, x + f2.width + b, y + f2.height + b), fill=(232, 210, 220))
    fr.paste(f2, (x, y))
    return fr

VID = {}
def vid_frame(s, t):
    name = s["img"][4:]
    if name not in VID:
        d = os.path.join(D, "vid", name); VID[name] = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith(".jpg")]
    fs = VID[name]; im = Image.open(fs[min(len(fs) - 1, int((t - s["t0"]) * 24))]).convert("RGB")
    p = min(1, max(0, (t - s["t0"]) / max(.001, s["t1"] - s["t0"])))
    big = cover(im, W, H, 1 + s["amt"] * p); x0 = (big.width - W) // 2; y0 = int((big.height - H) * s["fy"])
    return big.crop((x0, y0, x0 + W, y0 + H))

def frame_of(s, t):
    if s["img"].startswith("vid:"): return vid_frame(s, t)
    if s.get("framed"): return framed(s, t)
    big = cache[s["img"]]
    p = min(1, max(0, (t - s["t0"]) / max(.001, s["t1"] - s["t0"])))
    e = p * p * (3 - 2 * p)                      # なめらかに
    a = s["amt"]
    z = {"in": 1 + a * e, "out": 1 + a * (1 - e), "pan": 1 + a * .5, "tilt": 1 + a * .5, "still": 1}[s["mv"]]
    if s["img"] in FIT:
        bg, im = FIT[s["img"]]
        fh = int(H * .94 * (1 + (z - 1) * .6))
        fw = int(im.width * fh / im.height)
        fg = im.resize((fw, fh), Image.BILINEAR)
        fr = bg.copy()
        fr.paste(fg, ((W - fw) // 2, (H - fh) // 2 + int(H * .02)))
        return fr
    # big は「画面を (1+a+.02) 倍で覆う大きさ」。z 倍に寄る = 切り出す窓を 1/z にする
    base_w = big.width / (1 + a + .02)
    base_h = base_w * H / W
    if base_h > big.height / (1 + a + .02):
        base_h = big.height / (1 + a + .02); base_w = base_h * W / H
    ww, hh = base_w * (1 + a + .02) / z, base_h * (1 + a + .02) / z
    ww, hh = min(ww, big.width), min(hh, big.height)
    if s["mv"] == "pan":
        cx = (big.width - ww) * (.15 + .7 * e) + ww / 2
    else:
        cx = s["fx"] * big.width
    cy = s["fy"] * big.height
    if s["mv"] == "tilt":   # 縦に流す
        cy = (big.height - hh) * (.75 - .5 * e) + hh / 2
    x0 = min(max(0, cx - ww / 2), big.width - ww)
    y0 = min(max(0, cy - hh / 2), big.height - hh)
    return big.crop((int(x0), int(y0), int(x0 + ww), int(y0 + hh))).resize((W, H), Image.BILINEAR)

# 周辺減光
vig = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vig)
for i in range(40):
    r = i / 40
    vd.ellipse((-W * .35 + W * .35 * r, -H * .25 + H * .25 * r, W * 1.35 - W * .35 * r, H * 1.25 - H * .25 * r), fill=int(170 * (1 - r) ** 2))
vig = vig.filter(ImageFilter.GaussianBlur(W / 10))
black = Image.new("RGB", (W, H), (6, 2, 12))

def text_layer(tx):
    f = ImageFont.truetype(tx["font"], int(tx["size"] * SC))
    lh = int(tx["size"] * SC * 1.55)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    n = len(tx["lines"])
    y = int(H * tx["y"] - lh * n / 2)
    for line in tx["lines"]:
        tr = tx["size"] * SC * tx["track"]
        widths = [d.textlength(c, font=f) for c in line]
        tw = sum(widths) + tr * (len(line) - 1)
        if tw > W * .9:  # はみ出すなら字間を詰める
            tr = max(0, (W * .9 - sum(widths)) / max(1, len(line) - 1))
            tw = sum(widths) + tr * (len(line) - 1)
        x = (W - tw) / 2
        for c, cw in zip(line, widths):
            d.text((x, y), c, font=f, fill=(246, 238, 250, 255))
            x += cw + tr
        y += lh
    # 読みやすさ: 文字の後ろにぼかした暗い帯を敷く
    bb = layer.getbbox()
    if bb:
        band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pad_x, pad_y = int(90 * SC), int(46 * SC)
        ImageDraw.Draw(band).rounded_rectangle((bb[0] - pad_x, bb[1] - pad_y, bb[2] + pad_x, bb[3] + pad_y),
                                                radius=int(60 * SC), fill=(6, 2, 12, 150))
        band = band.filter(ImageFilter.GaussianBlur(int(36 * SC)))
    if tx["glow"]:
        g = layer.split()[3].filter(ImageFilter.GaussianBlur(max(2, int(10 * SC))))
        glow = Image.new("RGBA", (W, H), (232, 55, 95, 0)); glow.putalpha(g.point(lambda v: int(v * .85)))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(layer.split()[3].filter(ImageFilter.GaussianBlur(max(1, int(4 * SC)))).point(lambda v: int(v * .9)))
        out = Image.alpha_composite(sh, glow); out = Image.alpha_composite(out, layer)
        return Image.alpha_composite(band, out) if bb else out
    return Image.alpha_composite(band, layer) if bb else layer

tl = [text_layer(t) for t in texts]

def shot_at(t):
    for i, s in enumerate(shots):
        if s["t0"] <= t < s["t1"]: return i
    return len(shots) - 1

# ---------------- 書き出し ----------------
nframes = int(TOTAL * FPS)
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-i", os.path.join(D, "mv.wav"), "-c:v", "libx264", "-preset", "medium" if not PREVIEW else "veryfast",
       "-crf", "18" if not PREVIEW else "26", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "256k",
       "-movflags", "+faststart", "-shortest", OUT]
ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for n in range(nframes):
    t = n / FPS
    i = shot_at(t); s = shots[i]
    fr = frame_of(s, t)
    # 前のショットからのクロスフェード
    xf = XF.get(s["t0"])
    if xf and i > 0 and t < s["t0"] + xf:
        fr = Image.blend(frame_of(shots[i - 1], t), fr, (t - s["t0"]) / xf)
    # 色: 少し落として紅を足す
    fr = ImageEnhance.Contrast(fr).enhance(1.06)
    # ---- ダイナミック演出:拍で脈打つ / 小節頭で揺れる / グリッチ ----
    sn = sec_at(t); k_ = max(0, min(len(bt) - 1, sum(1 for x in bt if x <= t) - 1)); db = t - bt[k_]
    amp = PULSE.get(sn, 0)
    if amp and 0 <= db < .35:
        z = 1 + amp * math.exp(-db / .07)
        bw, bh = int(W * z), int(H * z); bigf = fr.resize((bw, bh), Image.BILINEAR)
        ox = oy = 0
        if sn in HOT and k_ % 4 == 0:   # 小節の頭:揺れ
            sh = int(16 * SC * 3 * math.exp(-db / .06)); ox = random.randint(-sh, sh); oy = random.randint(-sh, sh)
        x0 = max(0, min(bw - W, (bw - W) // 2 + ox)); y0 = max(0, min(bh - H, (bh - H) // 2 + oy))
        fr = bigf.crop((x0, y0, x0 + W, y0 + H))
    for gt, gd in GLITCH:
        if gt <= t < gt + gd:
            d = int(14 * SC * 3 * (1 - (t - gt) / gd)) + 2
            r_, g_, b_ = fr.split(); fr = Image.merge("RGB", (ImageChops.offset(r_, d, 0), g_, ImageChops.offset(b_, -d, 0)))
            for _ in range(5):   # 横にずれる帯
                y1 = random.randint(0, H - 20); hgt = random.randint(6, int(60 * SC * 3) + 6)
                band = fr.crop((0, y1, W, min(H, y1 + hgt))); fr.paste(band, (random.randint(-d * 3, d * 3), y1))
            break
    fr = Image.composite(black, fr, vig)
    # 冒頭の暗転明け・最後の暗転
    if t < .8: fr = Image.blend(black, fr, t / .8)
    if t > TOTAL - 1.2: fr = Image.blend(fr, black, min(1, (t - (TOTAL - 1.2)) / 1.0))
    # 閃光
    for ft, strength, dur in FLASH:
        if ft <= t < ft + dur:
            fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 236, 242)), strength * (1 - (t - ft) / dur) ** 2)
    fr = fr.convert("RGBA")
    for tx, layer in zip(texts, tl):
        if tx["t0"] <= t < tx["t1"]:
            a = min(1, (t - tx["t0"]) / tx["fade"], (tx["t1"] - t) / tx["fade"])
            if a <= 0: continue
            if tx.get("slam") and t - tx["t0"] < .18:   # 叩きつけ:大きく出て縮む
                q = (t - tx["t0"]) / .18; z = 1 + .28 * (1 - q) ** 2
                lw, lh = int(W * z), int(H * z); L = layer.resize((lw, lh), Image.BILINEAR)
                cy_ = int(H * tx["y"]); oy_ = int(cy_ * z) - cy_
                layer = L.crop(((lw - W) // 2, oy_, (lw - W) // 2 + W, oy_ + H))
            if a < 1:
                l2 = layer.copy(); l2.putalpha(layer.split()[3].point(lambda v, a=a: int(v * a))); fr = Image.alpha_composite(fr, l2)
            else:
                fr = Image.alpha_composite(fr, layer)
    ff.stdin.write(fr.convert("RGB").tobytes())
    if n % (FPS * 5) == 0: print(f"{t:5.1f}s", flush=True)
ff.stdin.close(); ff.wait()
print("wrote", OUT)
