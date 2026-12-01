# Cyber Rose Crimson MV の作り方

「Eruza: Cyber Rose Crimson (Remastered)」4:49 版、全尺・歌詞つきの縦型MV(1080x1920 / 30fps)。
トレーラーの道具(`tools/trailer/render.py`)を元にしている。

## 必要なもの

- 原曲:Suno からダウンロードしたもの(リポジトリには入れない)。**本編の 56kbps モノラルは使わない**
- 歌詞:原曲の mp3 のタグ(`lyrics-eng`)に入っている。`render_mv.py` の `LYRICS` に写してある
- Python の部品:`librosa soundfile pillow`、`ffmpeg`

## 手順

```bash
WORK=/どこか/work; mkdir -p $WORK/img $WORK/font
python3 -m venv /tmp/av && /tmp/av/bin/pip -q install librosa soundfile pillow

# 1. 音声(-14 LUFS)と拍の表 mv.json。歌い出しの秒を直したら sections.json を3つ目に渡す
/tmp/av/bin/python tools/mv/make_mv_audio.py 原曲.mp3 $WORK [sections.json]

# 2. 絵(render_mv.py の POOL に載っているもの)を本編から取り出す
python3 .claude/skills/shouhei-release/scripts/extract_asset.py --ref HEAD imgSea imgSeal ... --out $WORK/img

# 3. フォントはトレーラーと同じ(Shippori Mincho B1 / Cinzel)

# 4. 確認用(1/3解像度・約40秒で書き出せる)→ 本番
/tmp/av/bin/python tools/mv/render_mv.py $WORK --preview
/tmp/av/bin/python tools/mv/render_mv.py $WORK
```

## 直すところ

- **歌詞の時刻は `timing.json`**(翔平が Suno の表示から起こした、1行ごとの開始・終了秒。2026-12-01)。セクションの開始秒も同じファイル。以前は推定で、大きくずれた。歌詞はセクションの中に等間隔で並ぶので、
  歌い出しの時刻さえ合えばだいたい合う。`sections.json` で上書きできる:
  `[["intro",0],["verse1",5.7],["pre1",21.3],["chorus1",39.0], ...]`
- **絵の順番(`POOL`)と切り替えの速さ(`BARS_PER`、小節単位)**
- 歌詞の行(`LYRICS`)
