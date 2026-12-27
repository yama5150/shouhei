"""曲から歌声だけを抜き、どこで何を歌っているかを秒つきで書き出す（歌詞の位置決めの下書き）。
python3 lyric_times.py <曲.mp3> <作業フォルダ>
作業フォルダに voc.onnx（歌声の抜き出し）と sherpa-onnx-whisper-small/ を置いておく。入手先は SKILL.md。"""
import sys,os,subprocess,numpy as np
from multiprocessing import Process
SONG,T=map(os.path.abspath,sys.argv[1:3]); os.chdir(T); M='sherpa-onnx-whisper-small/small-'
def run(w,seg,v):
    import sherpa_onnx as so
    r=so.OfflineRecognizer.from_whisper(encoder=M+'encoder.int8.onnx',decoder=M+'decoder.int8.onnx',tokens=M+'tokens.txt',language='ja',num_threads=2,tail_paddings=800); out=[]
    for a,b in seg[w::2]:
        s=r.create_stream(); s.accept_waveform(16000,v[max(0,int((a-.15)*16000)):int((b+.15)*16000)]); r.decode_stream(s); out.append(f'{a:7.2f} {b:7.2f} {s.result.text}')
    open(f'asr{w}.txt','w').write('\n'.join(out)+'\n')
if __name__=='__main__':
    import soundfile as sf,sherpa_onnx as so
    subprocess.check_call(['ffmpeg','-v','error','-y','-i',SONG,'-ar','44100','-ac','2','s44.wav']); x,sr=sf.read('s44.wav',dtype='float32',always_2d=True)
    c=so.OfflineSourceSeparationConfig(model=so.OfflineSourceSeparationModelConfig(uvr=so.OfflineSourceSeparationUvrModelConfig(model='voc.onnx'),num_threads=4)); o=so.OfflineSourceSeparation(c).process(sample_rate=sr,samples=np.ascontiguousarray(x.T))
    sf.write('voc.wav',o.stems[0].data.T,o.sample_rate); subprocess.check_call(['ffmpeg','-v','error','-y','-i','voc.wav','-ar','16000','-ac','1','v16.wav']); v,_=sf.read('v16.wav',dtype='float32')
    h=800; e=np.array([20*np.log10(np.sqrt((v[i:i+h]**2).mean())+1e-6) for i in range(0,len(v),h)]); on=e>-40; seg=[]; i=0
    while i<len(on):
        if on[i]:
            j=i; q=0
            while j<len(on) and q<5: q=0 if on[j] else q+1; j+=1
            if (j-q-i)*.05>.35: seg.append((i*.05,(j-q)*.05))
            i=j
        else: i+=1
    def split(a,b):                # 長い塊は、一番静かな所で切る
        if b-a<7: return [(a,b)]
        lo,hi=int((a+2)/.05),int((b-2)/.05); k=lo+int(np.argmin(np.convolve(e,np.ones(3)/3,'same')[lo:hi])); return split(a,k*.05)+split(k*.05,b)
    seg=[s for y in seg for s in split(*y)]; P=[Process(target=run,args=(w,seg,v)) for w in (0,1)]; [p.start() for p in P]; [p.join() for p in P]; assert all(p.exitcode==0 for p in P)
    L=sorted((l for w in (0,1) for l in open(f'asr{w}.txt') if l.strip()),key=lambda l:float(l.split()[0])); open('times.txt','w').writelines(L); print(''.join(L))
