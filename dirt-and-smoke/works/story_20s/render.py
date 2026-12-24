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
NOCOLOR=('visitor_door','ending_new','mirrorY_closer','insert_soup','comb')
def candle(n,a):                   # 白黒にして、蝋燭（ランタン）の火の色だけ残す
    r,g,b=a[...,0],a[...,1],a[...,2]; l=a@np.array([.3,.59,.11],np.float32)
    l=255*np.clip(l/255,0,1)**.95; l=l+18*np.sin((l/255-.5)*2*math.pi)*.5   # 少しだけ硬く
    M=np.zeros(l.shape,np.float32)
    if n not in NOCOLOR:
        q=(r>205)&(g>120)&(r-b>70)&(g-b>12)
        if n=='veil_face_story': q=(r>185)&(r-b>38); q[:,300:]=False
        if n=='eyes': q|=(r>120)&(r-b>45)&(np.hypot(np.arange(a.shape[1])[None]-1335,np.arange(a.shape[0])[:,None]-335)<70)
        sd=Image.fromarray(q.astype(np.uint8)*255).filter(ImageFilter.MedianFilter(3))
        for rad,k in [(6,3),(24,3.2),(70,3)]: M=np.maximum(M,np.clip(np.asarray(sd.filter(ImageFilter.GaussianBlur(rad)),np.float32)/255*k,0,1))
        M*=np.clip((r-b-14)/40,0,1)
    l=l[...,None]; return np.clip(l+(a-l)*M[...,None]*1.25,0,255),M
def img(n):
    if n not in IM:
        d='assets/drafts' if n=='veil_face_story' else 'assets/img'
        a,M=candle(n,np.asarray(Image.open(f'{R}/{d}/{n}.jpg').convert('RGB'),np.float32))
        if n=='veil_face_story':       # 姉の目元は影に沈める（ゲーム本編まで顔は見せない）
            yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]].astype(np.float32)
            X0,Y0=xx-1015,yy-215; X1=X0*.97+Y0*.22; Y1=Y0*.97-X0*.22          # 顔の傾きに合わせた楕円
            d=np.sqrt((X1/190)**2+(Y1/205)**2)
            v=np.clip((d-.35)/1.0,0,1); v=v*v*(3-2*v)                              # 1で元のまま、0で影
            bl=np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(38)),np.float32)
            tx=a[0:470,590:850]; pic=Image.fromarray(tx.astype(np.uint8)).resize((640,640),Image.BICUBIC)   # 左側のヴェールの布目
            pic=pic.filter(ImageFilter.GaussianBlur(.8)); cl=np.zeros_like(a); cl[0:560,700:1340]=np.asarray(pic,np.float32)[60:620]
            hide=np.clip(1-(d-.86)/.22,0,1)                                         # 目鼻の形を消す範囲
            hide=hide*hide*(3-2*hide)
            base=a*(1-hide[...,None])+(bl*.30+cl*1.0)*hide[...,None]
            top=.55+.45*np.clip((yy-120)/260,0,1); near=np.clip(1-(np.abs(xx-1000)-330)/120,0,1)
            a=np.clip(base*(.45+.55*v)[...,None]*(1-near*(1-top))[...,None],0,255)
        IM[n]=Image.fromarray(a.astype(np.uint8)); IM[n+'#']=Image.fromarray((M*255).astype(np.uint8))
    return IM[n]
def crop(n,cx,cy,w,fl=0.0):        # 中心と幅（元画像px）→ 縦長フレーム。fl=火のゆらぎ
    h=w*H/W; a=img(n); x=min(max(cx-w/2,0),a.width-w); y=min(max(cy-h/2,0),a.height-h); bx=(x,y,x+w,y+h)
    f=np.asarray(a.resize((W,H),Image.BICUBIC,box=bx),np.float32)
    if fl: f=f*(1+fl*np.asarray(IM[n+'#'].resize((W,H),Image.BILINEAR,box=bx),np.float32)[...,None]/255)
    return f
def flick(t): return .10+.13*math.sin(t*23)*math.sin(t*9.7+1)+.07*math.sin(t*41)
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
INK=np.array([232,232,232],np.float32)
def put(f,lines,a,col=INK):
    if a<=0: return f
    m,s=text(lines); f=f*(1-s*a); return f*(1-m*a)+col*m*a
L1=[('Who is still there',80,1310,3)]; L2=[('after I fall asleep?',80,1436,3)]
# 曲の音（0.4秒おき）に合わせたカット：(始まり, 絵, 中心x, 中心y, 幅, 寄る速さ)
CUTS=[(0,'eyes',1275,370,440,34),(.45,'ending_new',800,470,520,40),(.87,'mouth',960,420,500,40),(1.28,'veil_door',1010,470,525,40),(1.72,'needle',480,470,500,40),
 (2.33,'mirrorY_base',1206,470,529,9),(3.63,'veil_chair_night',1035,470,529,4),
 (4.41,'comb',1010,470,529,14),(5.20,'veil_face_story',1000,430,500,24),(6.80,'photo_sisters',845,400,330,34),
 (7.62,'mirrorY_smile',1206,430,470,16),
 (8.43,'insert_soup',800,560,500,26),(8.82,'hands_dirt',560,430,500,22),(9.23,'graveyard_night',560,470,529,22),(9.65,'veil_kneel',955,470,529,22),(10.07,'visitor_door',1160,470,529,22),(10.28,'soot_drawing',790,470,500,22),
 (10.51,'mirrorY_empty',1206,470,529,10)]
WORDS=[(6.00,'Who',0),(6.41,'is',0),(6.80,'still',0),(7.21,'there',0),(8.43,'after',1),(8.82,'I',1),(9.23,'fall',1),(9.65,'asleep?',1)]
def words(f,t,a):                  # 音ひとつに言葉ひとつ
    for row,(line,sz,y,sp) in enumerate([L1[0],L2[0]]):
        k=('w',row)
        if k not in TX:
            ft=font(sz); d=ImageDraw.Draw(Image.new('L',(1,1))); x=(W-(sum(d.textlength(c,font=ft)+sp for c in line)-sp))/2; TX[k]=[]
            for w in line.split(' '):
                m=Image.new('L',(W,H),0); dd=ImageDraw.Draw(m)
                for c in w: dd.text((x,y),c,font=ft,fill=255); x+=d.textlength(c,font=ft)+sp
                x+=d.textlength(' ',font=ft)+sp
                TX[k].append((np.asarray(m,np.float32)[...,None]/255,np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(18)),np.float32)[...,None]/255*2.6,0,.88)))
        ts=[q[0] for q in WORDS if q[2]==row]
        for t0,(m,sh) in zip(ts,TX[k]):
            v=ss(t0-.02,t0+.12,t)*a
            if v>0: f=f*(1-sh*v); f=f*(1-m*v)+INK*m*v
    return f
def opening(t):
    if t<2.10: return 1.0
    if t<2.33: return 1-ss(2.10,2.31,t)
    if t<3.3: return ss(2.45,3.2,t)
    for c in (7.62,10.51):         # まばたき
        if c-.2<=t<c: return 1-ss(c-.2,c-.03,t)
        if c<=t<c+.32: return ss(c+.02,c+.32,t)
    if t>=11.42: return max(0,1-ss(11.42,12.05,t))
    return 1.0
def face(t):
    k=t-SLAM; w=330-58*(1-math.exp(-k*1.6)); j=7*math.exp(-k*3)
    return crop('mirrorY_closer',1204+j*math.sin(k*61),452+j*math.cos(k*47),w)
INS=[(13.0,'photo_sisters',848,372,150),(13.47,'eyes_red',330,330,360),(14.0,'last_stitch',1180,420,330)]   # 顔の合間に一瞬
AFTER=None
def after():                       # 目を閉じても残っている顔（残像）
    global AFTER
    if AFTER is None:
        a=face(14.3); g=a.mean(2); g=np.clip((g-g.min())/(np.percentile(g,99)-g.min()),0,1)
        n=Image.fromarray((g**1.25*255*np.clip(1.35-(U*U*1.5+((Y-H*.46)/(H*.40))**2),0,1)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))
        AFTER=np.asarray(n,np.float32)[...,None]/255*np.array([158,158,158],np.float32)
    return AFTER
def poster():                      # キービジュアル全面。蝋燭の火だけ別に持つ
    if 'P' not in TX:
        a=img('keyvisual_poster'); h=round(a.height*W/a.width); y0=120
        def lay(im,mode):
            c=Image.new(mode,(W,H)); c.paste(im.resize((W,h),Image.LANCZOS),(0,y0)); return np.asarray(c,np.float32)
        e=(np.clip((Y-y0)/60,0,1)*np.clip((y0+h-Y)/90,0,1))[...,None]
        TX['P']=(lay(a,'RGB')*e,lay(IM['keyvisual_poster#'],'L')[...,None]/255*e)
    return TX['P']
def frame(i):
    t=i/FPS
    if t<SLAM-.02:
        c=[c for c in CUTS if c[0]<=t+1e-6][-1]; k=t-c[0]; x=c[2]
        if c[1]=='veil_face_story': x=265+(1000-265)*ss(.12,.75,k)       # 蝋燭から、姉の顔へ
        f=crop(c[1],x,c[3],c[4]-c[5]*k,flick(t))
        if c[1]=='photo_sisters': f=f*.8
        if c[1]=='veil_face_story': f=f*1.3
        if c[1] in('insert_soup','needle'): f=f*1.5
    elif t<14.3:
        f=face(t)*1.12
        for a,n,x,y,w in INS:
            if a<=t<a+.1: f=crop(n,x,y,w)*(.72 if n=='photo_sisters' else 1)
    else: f=after()*(.95*math.exp(-(t-14.3)*.5))*(1-ss(15.95,16.4,t))
    if t<14.3: f=f*VIG[...,None]
    if t<SLAM-.02:
        o=lids(opening(t)); f=f*(o if np.isscalar(o) else o[...,None])
        f=words(f,t,1-ss(11.95,12.25,t))
    elif t>=14.3:
        e=1-ss(19.5,19.95,t)
        f=put(f,[L1[0],L2[0]],ss(14.45,14.9,t)*(1-ss(15.8,16.3,t)))
        k=ss(16.42,16.9,t)*e
        if k>0:
            P,M=poster(); dim=1-.80*ss(17.31,17.9,t)      # タイトルで絵は沈み、蝋燭だけ燃え残る
            f=f+P*(dim*(1-M)+M*(1+flick(t)))*k
            f=put(f,[('DIRT AND SMOKE',86,820,14)],ss(17.44,18.0,t)*e)
            f=put(f,[('主題歌「Somniphobia」',44,962,5)],ss(17.7,18.3,t)*e*.9)
            f=put(f,[('shou.5150',38,1046,5)],ss(17.7,18.3,t)*e*.8)
    f=f+NOISE[i*5%6]*(3.2+min(f.mean(),90)/30)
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
