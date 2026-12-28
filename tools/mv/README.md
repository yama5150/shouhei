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

## MV専用の絵(2026-12-01)

本編に無い絵を `render_mv.py` の `PINS` で歌詞の行に合わせて差し込んでいる(秒は `timing.json` と同じ)。
絵そのものはリポジトリに入れていない(翔平の手元。作業フォルダの `img/` に置く):
`mvStreet.jpg`(雨の街・横長) / `mvFace.jpg`(顔の寄り・横長) / `mvHand.jpg`(手を伸ばす・縦長) /
`mvRose.jpg`(大聖堂のステージと薔薇・縦長) / `mvStage.jpg`(ギターを弾いて歌うエルザ・横長)。
横長の絵は `fx`(左右のどこを中心にするか)で縦に切り出す。

## 試作A「もう一度、逢いに行く」(`pv_a.py` に統合済み)

v2 は「根本的に何か足らない」となり、ちゃこ(ChatGPT)の見立て「エルザの視線の先に誰がいるのか」を採用。
流れは **探す→決意→抗う→逢いに行く**。前半は寒色と雨、サビの頭で初めて紅を出す。揺れ・グリッチ・SD は使わない。
Bメロ〜サビ1(0:47〜1:40)だけを書き出す。良ければフル尺へ広げる。

## v3 フル尺(`pv_a.py`)

試作Aをフル尺へ広げたもの。ちゃこの新素材5枚(`pv_crystal_rose` `pv_glass_between` `pv_memory_echo` `pv_petals_gaze` `pv_red_blue_worlds`)を `WORK/img/` に置いて使う。
ガラス越しの2人は一番強い絵なので、ラスサビ「手をとって もう一度」まで見せない。

### v4:字幕の実測と、YouTube用の横長

- 字幕の秒は `timing_shin_measured.json`。歌声を抜き出し、Parakeet と SenseVoice の2つで行ごとに測った。旧 `timing_shin.json` は最大2.5秒遅れていたので、新しい作業では使わない
- `--wide` で 1920x1080。縦長の絵は横幅いっぱいに切り出して縦に流す。題字の場面だけ、絵をまるごと置いて左右をぼかす
- 絵は `WORK/hi/`(翔平がチャットに送った 1024x1536 の元絵)を優先する。ゲーム内の 768x1152 を横長に使うと粗い
