"""Instagramストーリー用 20秒（1080x1920）。 python3 render.py out.mp4 [作業フォルダ] / --still 秒,秒,.. out.png
曲は Somniphobia の最後の20秒（269.97〜289.97秒）。12.4秒の低音で目が開く。"""
import sys,os,subprocess,math
import numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
W,H,FPS,DUR,T0=1080,1920,30,20,269.97
SLAM=12.43
FONT='/tmp/das_story_font.ttf'
def font(sz):
    if not os.path.exists(FONT):
        from fontTools.ttLib import TTFont
        f=TTFont(R+'/assets/font/NotoSerifJP-400.woff2'); f.flavor=None; f.save(FONT)
    return ImageFont.truetype(FONT,sz)
IM={}
def img(n):
    if n not in IM: IM[n]=Image.open(f'{R}/assets/img/{n}.jpg').convert('RGB')
    return IM[n]
def crop(n,cx,cy,w):               # 中心と幅（元画像px）→ 縦長フレーム
    h=w*H/W; a=img(n); x=min(max(cx-w/2,0),a.width-w); y=min(max(cy-h/2,0),a.height-h)
    return np.asarray(a.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h)),np.float32)
def ss(a,b,t):
    x=min(max((t-a)/(b-a),0),1); return x*x*(3-2*x)
Y,X=np.mgrid[0:H,0:W].astype(np.float32); U=(X-W/2)/(W/2); V=(Y-H*.46)/(H/2)
VIG=1-.55*np.clip(U*U*.55+V*V*.6,0,1)
def lids(o):                       # まぶた。o=1で全開、0で閉じる
    if o>=1: return 1.0
    e=o*1.45*np.sqrt(np.clip(1-(U/1.55)**2,0,1))
    return np.clip((e-np.abs(V))/.10+.0,0,1)
NOISE=[np.random.default_rng(i).normal(0,1,(H//2,W//2)).astype(np.float32).repeat(2,0).repeat(2,1)[...,None] for i in range(6)]
TX={}
def text(lines):                   # [(文字,大きさ,y,字間)] → 透明度マスク
    k=str(lines)
    if k not in TX:
        m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)
        for s,sz,y,sp in lines:
            f=font(sz); w=sum(d.textlength(c,font=f)+sp for c in s)-sp; x=(W-w)/2
            for c in s: d.text((x,y),c,font=f,fill=255); x+=d.textlength(c,font=f)+sp
        sh=m.filter(ImageFilter.GaussianBlur(16)); TX[k]=(np.asarray(m,np.float32)[...,None]/255,np.clip(np.asarray(sh,np.float32)[...,None]/255*2.2,0,.85))
    return TX[k]
INK=np.array([232,224,210],np.float32)
def put(f,lines,a,col=INK):
    if a<=0: return f
    m,s=text(lines); f=f*(1-s*a); return f*(1-m*a)+col*m*a
L1=[('Who is still there',80,1310,3)]; L2=[('after I fall asleep?',80,1436,3)]
def opening(t):                    # まばたき
    o=1.0
    for close,shut,op,wide in [(2.05,2.33,2.75,3.5),(5.25,5.55,5.80,6.25),(8.45,8.72,9.05,9.6)]:
        if close<=t<wide: o=min(o,1-ss(close,shut,t) if t<shut else (0 if t<op else ss(op,wide,t)))
    if t>=10.6: o=min(o,1-.45*ss(10.6,11.1,t)+.25*ss(11.1,11.4,t)-.8*ss(11.4,12.1,t))
    return max(o,0)
def face(t):
    k=t-SLAM; w=330-58*(1-math.exp(-k*1.6)); j=7*math.exp(-k*3)
    return crop('mirrorY_closer',1204+j*math.sin(k*61),452+j*math.cos(k*47),w)
AFTER=None
def after():                       # 目を閉じても残っている顔（冷たい色の残像）
    global AFTER
    if AFTER is None:
        a=face(14.3); g=a.mean(2); g=np.clip((g-g.min())/(np.percentile(g,99)-g.min()),0,1)
        n=Image.fromarray((g**1.25*255*np.clip(1.35-(U*U*1.5+((Y-H*.46)/(H*.40))**2),0,1)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))
        AFTER=np.asarray(n,np.float32)[...,None]/255*np.array([112,150,176],np.float32)
    return AFTER
def frame(i):
    t=i/FPS
    if t<2.33: f=crop('eyes',1275,370,470-95*ss(0,2.33,t))                 # 目
    elif t<5.55: f=crop('mirrorY_base',1206,470,529-8*(t-2.33))
    elif t<8.72: f=crop('mirrorY_smile',1206,440,500-12*(t-5.55))
    elif t<SLAM-.02: f=crop('mirrorY_empty',1206,470,529-10*(t-8.72))
    elif t<14.3: f=face(t)*1.12
    else: f=after()*(.95*math.exp(-(t-14.3)*.5))*(1-ss(17.0,18.4,t))
    if t<14.3: f=f*VIG[...,None]
    if t<SLAM-.02:
        o=lids(opening(t)); f=f*(o if np.isscalar(o) else o[...,None])
        gone=1-ss(11.9,12.25,t)
        f=put(f,L1,ss(5.6,6.2,t)*gone); f=put(f,L2,ss(8.8,9.4,t)*gone)
    elif t>=14.3:
        f=put(f,[(L1[0][0],80,1310,3),(L2[0][0],80,1436,3)],ss(14.5,15.0,t)*(1-ss(16.7,17.2,t)))
        f=put(f,[('DIRT AND SMOKE',76,850,14)],ss(17.2,17.8,t)*(1-ss(19.5,19.95,t)))
        f=put(f,[('主題歌「Somniphobia」',40,980,5)],ss(17.5,18.1,t)*(1-ss(19.5,19.95,t))*.8)
        f=put(f,[('shou.5150',34,1056,5)],ss(17.5,18.1,t)*(1-ss(19.5,19.95,t))*.65)
    f=f+NOISE[i*5%6]*(3.2+f.mean()/30)
    return np.clip(f,0,255).astype(np.uint8)
def fb(i): return frame(i).tobytes()
if __name__=='__main__':
    font(10)
    if sys.argv[1]=='--still':
        ts=[float(x) for x in sys.argv[2].split(',')]; n=8; w,h=216,384
        s=Image.new('RGB',(n*w,-(-len(ts)//n)*h))
        with Pool(4) as p:
            for k,b in enumerate(p.map(fb,[int(t*FPS) for t in ts])): s.paste(Image.frombytes('RGB',(W,H),b).resize((w,h)),(k%n*w,k//n*h))
        s.save(sys.argv[3]); sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',str(T0),'-t',str(DUR),'-i',R+'/assets/audio/somniphobia.mp3',
      '-map','0:v','-map','1:a','-af','volume=5dB,alimiter=limit=0.84:level=false,afade=in:d=0.03,apad,afade=out:st=19.3:d=0.7','-t',str(DUR),'-c:v','libx264','-preset','fast','-crf','20','-maxrate','7M','-bufsize','10M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
    with Pool(4) as q:
        for b in q.imap(fb,range(FPS*DUR),chunksize=4): p.stdin.write(b)
    p.stdin.close(); sys.exit(p.wait())
