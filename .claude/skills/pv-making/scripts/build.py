"""PV を4本ずつ並行で書き出し、つなぎ、欠けが無いか確かめる。
python3 build.py <render.py のフォルダ> <曲.mp3> <出力.mp4> <作業フォルダ>
render.py には frame(i)（RGB の numpy 配列を返す）・part(開始コマ, 終わりコマ, 出力)・FPS・DUR が要る。"""
import sys,os,subprocess
from multiprocessing import Pool
D,SONG,OUT,TMP=map(os.path.abspath,sys.argv[1:5]); sys.path.insert(0,D); os.makedirs(TMP,exist_ok=True)
import render as R
N=int(R.DUR*R.FPS); STEP=290; C=[(a,min(a+STEP,N)) for a in range(0,N,STEP)]; P=lambda k:f'{TMP}/c{k:03d}.mp4'
def probe(f): return int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f]).decode().strip().strip(','))
def one(k):
    a,b=C[k]; R.part(a,b,P(k)); n=probe(P(k)); assert n==b-a,f'区間{k}が欠けている {n}/{b-a}'; print(k,'/',len(C)-1,flush=True)
if __name__=='__main__':
    with Pool(min(4,os.cpu_count() or 1)) as p: p.map(one,range(len(C)),chunksize=1)       # どこかで失敗したら、ここで止まる
    open(TMP+'/list.txt','w').write(''.join(f"file '{P(k)}'\n" for k in range(len(C))))
    subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',TMP+'/list.txt','-i',SONG,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','224k','-shortest','-movflags','+faststart',OUT])
    n=probe(OUT); assert n>=N-2,f'つないだ後に欠けた {n}/{N}'
    subprocess.check_call(['ffmpeg','-v','error','-y','-i',OUT,'-vf','fps=100/%f,scale=230:-1,tile=10x10'%R.DUR,'-frames:v','1',TMP+'/sheet.png'])
    print('OK',n,'コマ',os.path.getsize(OUT)//1000000,'MB　一覧:',TMP+'/sheet.png')
