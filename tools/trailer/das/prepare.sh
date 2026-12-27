#!/bin/bash
# DIRT AND SMOKE トレーラーの素材を WORK に集める(絵・曲・フォント)。
#   bash tools/trailer/das/prepare.sh WORK [ブランチ]
# 素材は Dirt and Smoke の作業ブランチの dirt-and-smoke/assets/ から取り出す(main にはまだ無い)。
set -e
WORK=${1:?WORK を指定}; REF=${2:-origin/claude/dirt-smoke-visual-novel-x984pk}
A=dirt-and-smoke/assets
mkdir -p "$WORK/img" "$WORK/audio" "$WORK/font"
git fetch -q origin "${REF#origin/}" 2>/dev/null || true
for n in cloth_after comb empty_mirror eyes eyes_red insert_empty_chair insert_gloves_off insert_needle keyvisual_poster \
         mirrorY_base mirrorY_reach mirrorY_smile mouth nm_lying nm_smoke prev2 prev3 prev5 veil_chair_night veil_door; do
  git show "$REF:$A/img/$n.jpg" > "$WORK/img/$n.jpg"
done
# 曲: 子守唄 = 主題歌のアンプラグド版 / サビ = 主題歌(歌あり)。リミックス版に替えるときはここに上書きする
git show "$REF:$A/audio/dirt_and_smoke_unplugged.mp3"     > "$WORK/audio/dirt_and_smoke_unplugged.mp3"
git show "$REF:$A/audio/dirt_and_smoke_guitar_ballad.mp3" > "$WORK/audio/dirt_and_smoke_guitar_ballad.mp3"
# フォント: 本文は Noto Serif JP(本編と同じ書体)、タイトルは Cinzel
( cd "$WORK/font" && rm -rf package cinzel tmp && mkdir tmp \
  && npm pack -s @expo-google-fonts/noto-serif-jp >/dev/null && tar xzf expo-google-fonts-noto-serif-jp-*.tgz && rm *.tgz \
  && cd tmp && npm pack -s @expo-google-fonts/cinzel >/dev/null && tar xzf *.tgz && mkdir -p ../cinzel && mv package/600SemiBold ../cinzel/ \
  && cd .. && rm -rf tmp )
echo "ok: $WORK"
