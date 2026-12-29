"""リール／ショート用 縦長 18秒（1080x1920・30fps）。曲の 246.1〜264.3 秒。
python3 render.py --still 秒,.. out.png ／ 全編は pv-making の build.py（音は make_audio.sh）"""
import sys,os,math,subprocess,importlib.util
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); PV=os.path.abspath(HERE+'/../pv_somniphobia'); sys.path.insert(0,PV)
sp=importlib.util.spec_from_file_location('pvr',PV+'/render.py'); R=importlib.util.module_from_spec(sp); sp.loader.exec_module(R)
import subs; subs.Z=70; subs.C.clear()
W,H,FPS,DUR=1080,1920,30,18.2; T0=246.1; ss=R.ss; IMG=R.R+'/assets/img/'; C={}
rg=np.random.default_rng(4); NO=[rg.normal(0,1,(H//2,W//2)).astype(np.float32).repeat(2,0).repeat(2,1)[...,None] for _ in range(5)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.6*np.clip(np.hypot((xx-W/2)/(W*.72),(yy-H*.46)/(H*.62))-.45,0,1)**1.3)[...,None]
AP=rg.random((130,6))
def port(n,cx,cy=.5,z=1):          # 横長の絵を縦に切り抜く
    a=R.im(n)[0]; h=a.height/z; w=h*W/H; X=min(max(cx*a.width-w/2,0),a.width-w); Y=min(max(cy*a.height-h/2,0),a.height-h); return a.resize((W,H),Image.LANCZOS,box=(X,Y,X+w,Y+h))
# --- 1. スマホの中のスマホへ、どこまでも落ちていく
X0,Y0,X1,Y1=270,284,811,1428; RR=(Y1-Y0)/H; SC=((X0+X1)/2,(Y0+Y1)/2); FX=(SC[0]-W/2*RR)/(1-RR); FY=(SC[1]-H/2*RR)/(1-RR); K=7
def level(k,sec):
    key=('lv',k==K,k==0,sec)
    if key in C: return C[key]
    if 'ph' not in C:
        a=port('pv_phone',832/1672); l=np.asarray(a.convert('L'),np.float32); m=np.zeros((H,W),np.uint8); m[Y0-14:Y1+14,X0-14:X1+14]=(l[Y0-14:Y1+14,X0-14:X1+14]>105)*255
        m=Image.fromarray(m).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.5)); a=Image.fromarray(np.clip(np.asarray(a,np.float32)*1.15,0,255).astype(np.uint8)); a.putalpha(m.point(lambda v:255-v)); C['ph']=a; e=R.im('eyes')[0]; C['ey']=e.resize((W,H),Image.LANCZOS,box=(1010,0,1010+529,941)).convert('RGBA')
    a=(C['ey'] if k==K else C['ph']).copy()
    if k:
        o=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(o); y=1770; d.rounded_rectangle((130,y,950,y+9),4,fill=(255,255,255,80)); p=130+820*sec/18; d.rounded_rectangle((130,y,p,y+9),4,fill=(240,240,240,255)); d.ellipse((p-14,y-10,p+14,y+18),fill=(245,245,245,255)); f=R.font(46)
        d.text((132,y-50),f'0:{sec:02d}',font=f,fill=(240,240,240,255),anchor='lm'); d.text((948,y-50),'0:18',font=f,fill=(200,200,200,255),anchor='rm'); a.alpha_composite(o)
    M=[a]
    while M[-1].width>70: M.append(M[-1].resize((M[-1].width//2,M[-1].height//2),Image.LANCZOS))
    C[key]=M; return M
def fall(t):
    u=min(1,t/5.35); s=K*(.25*u+.75*u**1.7); c=Image.new('RGBA',(W,H),(0,0,0,255))
    for k in range(K,-1,-1):
        z=RR**(k-s)
        if z>4.2: continue          # 画面の外まで大きくなった分は飛ばす
        M=level(k,int(t)); q=0; g=z
        while g<.6 and q<len(M)-1: q+=1; g*=2
        m=M[q]; x0,y0=FX*(1-z),FY*(1-z); sz=M[0].width/m.width
        c.alpha_composite(m.transform((W,H),Image.AFFINE,(1/z/sz,0,-x0/z/sz,0,1/z/sz,-y0/z/sz),Image.BICUBIC))
    return np.asarray(c.convert('RGB'),np.float32)
# --- 2. 紙片が集まって、眠っている顔になる　3. 目の紙片が貼られて、目を覚ます
A,B=5.55,12.0
def prep():
    if 'P' in C: return C['P']
    R.IM['pmin']=-9; P=[]
    for i,(o,b,spr,g,cl) in enumerate(R.pieces()):
        f=2/3; q=lambda a:a.resize((max(2,int(a.width*f)),max(2,int(a.height*f))),Image.LANCZOS); P.append((b[0]*f-85,b[1]*f,q(spr),q(cl),g))
    C['P']=P; e=Image.open(IMG+'eyes.jpg').convert('RGB'); e=e.crop((250,150,1672,640)).resize((1180,int(490*1180/1422)),Image.LANCZOS); w,h=e.size; r=np.random.default_rng(2)
    def edge(n,k,amp): v=np.interp(np.arange(n),np.linspace(0,n,k),r.random(k)); return (v*amp+np.interp(np.arange(n),np.linspace(0,n,k*7),r.random(k*7))*amp*.35).astype(int)
    t0,b0=edge(w,16,34),edge(w,16,34); Y=np.arange(h)[:,None]; m=((Y>t0[None])&(Y<h-1-b0[None])).astype(np.uint8)*255; m=Image.fromarray(m); inn=m.filter(ImageFilter.MinFilter(9)); rim=((np.asarray(m,np.float32)-np.asarray(inn,np.float32))/255)[...,None]
    e=np.asarray(e,np.float32); l=(e@np.array([.3,.59,.11],np.float32))[...,None]; e=(l+(e-l)*.45)*np.array((1.5,1.33,1.24),np.float32); e=e*(1-rim*.75)+np.array((205,190,168),np.float32)*rim*.75; e=Image.fromarray(np.clip(e,0,255).astype(np.uint8)); e.putalpha(m.filter(ImageFilter.GaussianBlur(.8))); C['strip']=e; return P
def face(t,strip=0,z=1,cy=.42):
    P=prep(); c=Image.fromarray(np.clip(np.asarray(port('pv_ash_room',.42),np.float32)*(1-.85*ss(A+1,B-2,t)),0,255).astype(np.uint8)); n=len(P)
    for i,(x,y,spr,cl,g) in enumerate(P):
        ta=A+.35+i*(B-A-1.15)/(n-1); u=(t-(ta-.95))/.95
        if u<=0: continue
        u=min(u,1); k=(1-u)**1.7; w,h=spr.size; X=x+w/2+(g[0]-.5)*1700*k+math.sin(t*2.3+i)*50*k; Y=y+h/2-(600+900*g[1])*k; a=spr
        if u<1: s=1+.5*k; a=spr.resize((max(2,int(w*s*max(.25,abs(math.cos(k*5*g[2]))))),int(h*s)),Image.BILINEAR).rotate((g[3]-.5)*170*k,Image.BILINEAR,expand=True)
        else: v=ss(.05,.5,t-ta); a=cl if v>=1 else Image.blend(spr,cl,v); Y+=max(0,1-(t-ta)/.12)*6
        c.paste(a,(int(X-a.width/2),int(Y-a.height/2)),a)
    if strip>0:
        e=C['strip']; k=1-strip; a=e.resize((int(e.width*(1+.35*k)),int(e.height*(1+.35*k))),Image.BILINEAR).rotate(-3+9*k,Image.BICUBIC,expand=True); al=a.getchannel('A')
        sh=Image.new('RGBA',a.size); sh.putalpha(al.filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(v*.75))); X,Y=int(540-a.width/2),int(700-a.height/2); c.paste(sh,(X+6,Y+18),sh); c.paste(a,(X,Y),a)
    if z>1: w,h=W/z,H/z; X,Y=(W-w)/2,(H-h)*cy; c=c.resize((W,H),Image.BICUBIC,box=(X,Y,X+w,Y+h))
    return np.asarray(c,np.float32)
# --- 4. バンドの一発で、悪夢がまばたきする
HIT=14.12; CUT=[('pv_veil_corner',.47+.29,.42,1.3),('needle',.62,.5,1.1),('pv_self_chair_1',.5,.45,1.1),('hands_dirt',.36,.45,1),('photo_sisters',.44,.35,1.25),('pv_corridor',.5,.5,1.25),('veil_door',.62,.4,1)]; CL=.27; TT=HIT+CL*len(CUT)
SUB=[(.05,5.3,'灰と煙の中で'),(5.8,11.75,'新しい私が'),(12.1,14.05,'目を覚ます')]
def sub(f,t):
    for a,b,s in SUB:
        if not a<=t<b: continue
        L=Image.new('L',(W,H)); al=ss(a,a+.12,t)*(1-ss(b-.15,b,t)) if a>.1 else 1-ss(b-.15,b,t); w=np.random.default_rng(int(t*12)).random(3)
        for j,c in enumerate(s): g=subs.glyph(c,j); L.paste(255,(round(905+w[0]*1.6-g.width/2),round((890 if s=='目を覚ます' else 300)+78*j+w[1]*2-g.height/2+35)),g)
        m=np.asarray(L.filter(ImageFilter.GaussianBlur(.7)),np.float32)[...,None]/255*al; g=np.asarray(L.resize((270,480)).filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BICUBIC),np.float32)[...,None]/255*al
        f=f*(1-np.clip(g*2.1,0,.8)); f=f*(1-m)+np.array((242,240,232),np.float32)*m
    return f
def ash(f,t,k):
    a=Image.new('L',(W//2,H//2)); d=ImageDraw.Draw(a)
    for p in AP: y=((p[1]+t*(.03+.07*p[2]))%1.1)*H/2; x=(p[0]*W/2+math.sin(t*(.5+p[3])+p[4]*6)*14)%(W/2); r=.6+1.5*p[5]; d.ellipse((x-r,y-r,x+r,y+r),fill=int(60+110*p[3]))
    return f+np.asarray(a.resize((W,H),Image.BILINEAR),np.float32)[...,None]*k
def words(f,s,z,y,al,track):
    F=R.font(z); w=sum(F.getlength(c) for c in s)+track*(len(s)-1); x=W/2-w/2; L=Image.new('L',(W,H)); d=ImageDraw.Draw(L)
    for c in s: d.text((x,y),c,font=F,fill=255,anchor='lm'); x+=F.getlength(c)+track
    m=np.asarray(L,np.float32)[...,None]/255*al; return f*(1-m)+np.array((238,234,226),np.float32)*m
def frame(i):
    t=i/FPS
    if t<5.42: f=fall(t); f=ash(f,t,.25)
    elif t<A: f=np.zeros((H,W,3),np.float32)
    elif t<HIT:
        o=1 if t<B-.12 else 0 if t<B+.02 else 1; s=0 if t<B else ss(B-.02,B+.16,t); z=1+.05*ss(A,B,t)+(.10*ss(B,HIT,t)); f=face(t,s,z)*o*1.12; f=ash(f,t,.7)
    elif t<TT:
        j=int((t-HIT)/CL); u=(t-HIT)/CL-j; n,cx,cy,z=CUT[min(j,len(CUT)-1)]; f=np.asarray(port(n,cx,cy,z*(1+.05*u)),np.float32)*((2.1 if n=='pv_veil_corner' else 1.25)+.9*max(0,1-u*5)*(j==0)); f=ash(f,t,.4)
        if t-HIT<.034: f=f*0+225
    else:
        k=1-ss(DUR-.35,DUR-.03,t); e=face(t,1,1.55+.05*(t-TT),.30)*.5; f=e*(1-.35*ss(TT,TT+.5,t)); f=ash(f,t,.8); y0=1120
        f=f*(1-.75*np.clip(1-np.abs(yy-y0-30)/420,0,1)[...,None]); q=ss(TT+.05,TT+.35,t); f=words(f,'Somniphobia',122,y0,q,10); f=words(f,'shou.5150',52,y0+128,ss(TT+.25,TT+.6,t),12); f=words(f,'DIRT AND SMOKE 主題歌',38,y0+212,ss(TT+.4,TT+.75,t)*.8,7); f=f*k
    f=sub(f,t); f=f*VG+NO[i*3%5]*4; return np.clip(f,0,255).astype(np.uint8)
def part(a,b,o):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','medium','-crf','17','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0
if __name__=='__main__':
    T=[float(v) for v in sys.argv[2].split(',')]; n=len(T); c=6; s=Image.new('RGB',(c*324,(n+c-1)//c*576))
    for i,t in enumerate(T): s.paste(Image.fromarray(frame(int(t*FPS))).resize((324,576),Image.LANCZOS),(i%c*324,i//c*576))
    s.save(sys.argv[3])
