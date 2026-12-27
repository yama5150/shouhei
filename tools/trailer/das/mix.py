"""DIRT AND SMOKE トレーラー v2 の音。PV の mix.py と同じ作り(子守唄を段々遅く低く溶かす・息・鐘・主題歌)。
    python mix.py WORK   → WORK/audio2.wav
"""
import subprocess, os, sys
D = os.path.abspath(sys.argv[1])
AUD = os.path.join(D, "audio")
LULLABY = os.path.join(AUD, "dirt_and_smoke_unplugged.mp3")
THEME = os.path.join(AUD, "dirt_and_smoke_guitar_ballad.mp3")
OUT = os.path.join(D, "audio2.wav")
SR = 48000
END = 86.0

# 子守唄:(動画の開始秒, 終了秒, 曲の開始秒(None=前の続き), 速さ, 音量, フェードイン, フェードアウト)
LULL = [
    (0.0,  34.0, 0.0,  1.00, .60, 3.0, .03),
    (34.0, 38.5, None, 0.92, .58, .03, .03),
    (38.5, 42.4, None, 0.85, .52, .03, .03),
    (42.4, 46.4, None, 0.78, .42, .03, .02),   # 46.4 で一瞬で消える
    (51.3, 64.6, 68.1, 0.70, .30, 2.5, 1.6),   # 戻ってくる。低く、遅く
]
THEME_AT, THEME_FROM, THEME_LEN, THEME_VOL = 65.0, 213.5, 14.6, .95
BELL_AT = 0.3
BREATHS = [34.2, 36.0, 38.5, 39.4, 40.2, 41.0, 42.4, 43.1, 43.7, 44.2, 44.46, 44.698, 44.914, 45.108, 45.28, 45.43,
           50.4, 51.4, 52.4, 55.2, 56.2, 57.3, 59.0, 60.6, 62.0]

srcs, filters, labels = [], [], []
prev = 0.0
for i, (t0, t1, s0, r, v, fi, fo) in enumerate(LULL):
    if s0 is None: s0 = prev
    dsrc = (t1 - t0) * r; prev = s0 + dsrc
    srcs.append(["-ss", f"{s0:.3f}", "-t", f"{dsrc:.3f}", "-i", LULLABY]); k = len(srcs) - 1
    d = t1 - t0
    filters.append(f"[{k}:a]aresample={SR},asetrate={SR*r:.0f},aresample={SR},volume={v},"
                   f"afade=t=in:d={fi},afade=t=out:st={max(0, d-fo):.3f}:d={fo},adelay={int(t0*1000)}:all=1[l{i}]")
    labels.append(f"[l{i}]")
srcs.append(["-ss", f"{THEME_FROM}", "-t", f"{THEME_LEN}", "-i", THEME]); k = len(srcs) - 1
filters.append(f"[{k}:a]aresample={SR},volume={THEME_VOL},afade=t=in:d=0.12,afade=t=out:st={THEME_LEN-1.4}:d=1.4,"
               f"adelay={int(THEME_AT*1000)}:all=1[th]"); labels.append("[th]")
bell = "+".join(f"{0.16/(j+1):.3f}*sin(2*PI*{f}*t)*exp(-t/1.6)" for j, f in enumerate([220, 441, 662, 883]))
srcs.append(["-f", "lavfi", "-t", "5", "-i", f"aevalsrc={bell}:s={SR}"]); k = len(srcs) - 1
filters.append(f"[{k}:a]aformat=channel_layouts=stereo,adelay={int(BELL_AT*1000)}:all=1[bell]"); labels.append("[bell]")
for j, bt in enumerate(BREATHS):
    srcs.append(["-f", "lavfi", "-t", "0.5", "-i", f"anoisesrc=d=0.5:c=white:a=0.6:r={SR}:s={j+1}"]); k = len(srcs) - 1
    filters.append(f"[{k}:a]bandpass=f=1200:width_type=q:w=0.8,volume=0.35,afade=t=in:d=0.22,afade=t=out:st=0.25:d=0.25,"
                   f"aformat=channel_layouts=stereo,adelay={int(bt*1000)}:all=1[br{j}]"); labels.append(f"[br{j}]")
filters.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:dropout_transition=0,"
               f"apad=whole_dur={END},atrim=0:{END},alimiter=limit=0.95[out]")
cmd = ["ffmpeg", "-v", "error", "-y"]
for a in srcs: cmd += a
cmd += ["-filter_complex", ";".join(filters), "-map", "[out]", "-ar", str(SR), "-c:a", "pcm_s16le", OUT]
subprocess.run(cmd, check=True); print("wrote", OUT)
