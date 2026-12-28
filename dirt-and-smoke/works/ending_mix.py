import numpy as np,soundfile as sf,subprocess
sr=44100; S='/home/user/shouhei/dirt-and-smoke/assets/audio/somniphobia.mp3'
x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',S,'-ac','2','-ar',str(sr),'-f','f32le','-']),np.float32).reshape(-1,2)
v,_=sf.read('asr/voc.wav',dtype='float32',always_2d=True); n=min(len(x),len(v)); 
a,b=int(230*sr),int(243*sr); l=[(np.dot(x[a+d:b+d,0],v[a:b,0]),d) for d in range(-60,61,1)]; print('ずれ',max(l)[1])
x,v=x[:n],v[:n]; i=x-v; T0=199.4
def seg(y,t1): return y[int(T0*sr):int(t1*sr)].copy()
def ramp(N,t0,t1,p=1): t=T0+np.arange(N)/sr; u=np.clip((t-t0)/(t1-t0),0,1); return (np.cos(u*np.pi/2)**p)[:,None]
def verb(y,sec,seed):
    r=np.random.default_rng(seed); N=int(sec*sr); t=np.arange(N)/sr; out=[]
    for c in range(2):
        h=r.standard_normal(N)*np.exp(-t*6.9/sec); H=np.fft.rfft(h); f=np.fft.rfftfreq(N,1/sr); H*=1/(1+(f/4200)**2)*(f/(f+180)); h=np.fft.irfft(H,N); h[:int(.018*sr)]=0; h/=np.sqrt((h**2).sum())
        L=len(y)+N; k=1<<int(np.ceil(np.log2(L))); out.append(np.fft.irfft(np.fft.rfft(y[:,c],k)*np.fft.rfft(h,k),k)[:L])
    return np.stack(out,1).astype(np.float32)
def fin(y,name):
    y[:int(1.2*sr)]*=np.linspace(0,1,int(1.2*sr))[:,None]; p=np.abs(y).max(); print(name,'peak %.2f'%p,'長さ %.1f'%(len(y)/sr)); y=y/max(1,p/.97); sf.write(name+'.wav',y,sr); subprocess.check_call(['ffmpeg','-v','error','-y','-i',name+'.wav','-b:a','192k',name+'.mp3'])
    for t in np.arange(257.5,274,.5):
        k=int((t-T0)*sr); q=y[k:k+sr//2]
        if len(q): print('%.1f:%.0f'%(t,20*np.log10(np.sqrt((q**2).mean())+1e-6)),end=' ')
    print()
# C：バンドが入ってから、響かせながら自然に消える（次の歌が始まる 264.4 の前に）
c=seg(x,264.4); c*=ramp(len(c),260.45,264.35,1.6); fin(np.vstack([c,np.zeros((sr,2),np.float32)]),'ending_C')
# D：バンドは入らない。伴奏が先に引いて、歌声だけが残り、部屋に響いて消える
E=260.75; iv=seg(i,E)*ramp(int(E*sr)-int(T0*sr),258.6,259.75); vv=seg(v,E); vv*=ramp(len(vv),260.5,260.74)
t=T0+np.arange(len(vv))/sr; send=np.clip((t-257.9)/1.2,0,1)[:,None]*vv; w=verb(send,4.2,1)*.62; d=np.zeros_like(w); d[:len(vv)]=iv+vv; d+=w; d=d[:int((266.2-T0)*sr)]; d*=ramp(len(d),264.6,266.1); fin(d,'ending_D')
# E（採用）：C を長く。4:24 から次の歌が始まるので、そこから先は歌を抜いた伴奏だけ。和音2つぶん鳴らし、残り2つぶんでゆっくり消える
T1=272.8; e1,e2=seg(x,T1),seg(i,T1); m=1-np.clip((T0+np.arange(len(e1))/sr-263.9)/.4,0,1)[:,None]; e=e1*m+e2*(1-m); e*=ramp(len(e),266.2,272.7,1.5); fin(np.vstack([e,np.zeros((sr,2),np.float32)]),'ending_E')
