"""MV用:原曲を配信向けの音量(-14 LUFS)にそろえ、拍の表 mv.json を作る。
    python make_mv_audio.py 原曲.mp3 WORK tools/mv/timing.json
3つ目に tools/mv/timing.json(セクションの開始秒と、歌詞1行ごとの開始・終了秒)を渡す。
"""
import json, os, subprocess, sys
import librosa
song, work = sys.argv[1], sys.argv[2]
y, sr = librosa.load(song, sr=22050, mono=True)
_, beats = librosa.beat.beat_track(y=y, sr=sr)
bt = librosa.frames_to_time(beats, sr=sr).tolist()
d = {"bt": bt, "total": len(y) / sr}
if len(sys.argv) > 3: d.update(json.load(open(sys.argv[3])))   # timing.json: sections と lyrics
json.dump(d, open(os.path.join(work, "mv.json"), "w"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", song, "-af", "loudnorm=I=-14:TP=-1.0:LRA=11",
                "-ar", "48000", "-c:a", "pcm_s16le", os.path.join(work, "mv.wav")], check=True)
print("beats", len(bt), "total", round(d["total"], 2))
