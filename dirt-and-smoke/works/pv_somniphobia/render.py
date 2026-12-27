"""Somniphobia PV（1920x1080・4:50）。 python3 render.py out.mp4 作業フォルダ / --still 秒,.. out.png
現代の部屋（assets/img/pv/）は白黒、色があるのは火だけ。夢（姉妹の屋敷）がだんだん部屋に入ってくる。"""
import sys,os,subprocess,importlib.util,bisect,math
import numpy as np
from multiprocessing import Process
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from lyrics import LINES
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(HERE+'/../..')
sp=importlib.util.spec_from_file_location('st',R+'/works/story_20s/render.py'); st=importlib.util.module_from_spec(sp); sp.loader.exec_module(st)
ss=st.ss; W,H,FPS,DUR=1920,1080,24,289.97
st.font(40); FT={}
def font(z):
    if z not in FT: FT[z]=ImageFont.truetype(st.FONT,z)
    return FT[z]
# 開始秒, 絵, (中心x,中心y,倍率) から → まで, 明るさ
S=[(0,'pv_ceiling',(.5,.45,1),(.5,.4,1.12),1.1),(9.1,'pv_phone',(.5,.45,1),(.5,.45,1.25),.9),(16.67,'pv_fridge',(.52,.45,1),(.56,.38,1.15),1),
(19.6,'city',(.5,.5,1),(.5,.42,1.1),.85),(24.29,'city',(.3,.3,1.5),(.38,.34,1.42),1),(27.63,'window',(.5,.45,1),(.5,.5,1.08),.75),(30.27,'pv_fridge',(.57,.3,1.5),(.57,.28,1.75),1),(33.41,'pv_ceiling',(.5,.4,1.3),(.5,.45,1.15),1.1),
(36.63,'comb',(.45,.4,1),(.4,.4,1.12),1),(39.45,'veil_hair',(.4,.4,1.1),(.55,.4,1.2),1),(42.27,'needle',(.5,.5,1),(.62,.42,1.3),1.1),
(47.69,'pv_washroom',(.5,.5,1),(.58,.38,1.5),1),(59.73,'pv_ceiling',(.5,.4,1.2),(.5,.4,1.3),1.1),(62.39,'eyes',(.62,.35,1),(.72,.35,1.35),1),(64.67,'veil_door',(.6,.4,1.25),(.6,.4,1),1.05),
(68.6,'mirrorY_base',(.72,.42,1.5),(.72,.42,1.6),1),(72.2,'mirrorY_smile',(.72,.42,1.6),(.72,.4,1.85),1),(74.6,'graveyard_night',(.4,.45,1),(.35,.4,1.15),1.2),(77,'hands_dirt',(.5,.45,1),(.5,.4,1.15),1),
(80.05,'covered_hall',(.5,.5,1),(.5,.52,1.5),1.2),(83.1,'mirrorY_veil',(.72,.4,1.4),(.74,.36,1.75),1),(85.6,'photo_sisters',(.45,.45,1),(.4,.3,2.3),1),
(92.91,'pv_train',(.5,.5,1),(.5,.48,1.06),1),(97.5,'pv_train',(.5,.45,1.6),(.5,.45,1.68),1),(101.8,'pv_train',(.5,.43,2.7),(.5,.43,2.8),1),(105.0,'pv_train',(.5,.455,5.2),(.5,.455,5.7),1.15),
(107.71,'corridor',(.5,.45,1),(.55,.45,1.2),1),(111.23,'nm_smoke',(.5,.5,1.1),(.5,.4,1.25),.8),(114.2,'pv_nut_1',(.5,.45,1),(.5,.33,1.45),.95),(120.2,'visitor_door',(.6,.45,1),(.68,.45,1.25),1.2),
(125.95,'mirrorY_reach',(.72,.45,1.3),(.74,.45,1.6),1),(129.1,'insert_empty_chair',(.55,.5,1),(.6,.5,1.15),.9),(131.61,'pv_box_1',(.5,.5,1),(.42,.35,1.4),.95),
(137.73,'mirror_moon',(.5,.4,1),(.65,.4,1.3),1.1),(143.93,'eyes',(.3,.4,1.15),(.3,.4,1.25),1),(147.25,'nm_lying',(.5,.45,1),(.6,.4,1.2),1),(151.2,'pv_box_2',(.42,.35,1.4),(.42,.3,1.6),.95),
(153.5,'veil_chair_night',(.5,.5,1),(.62,.45,1.2),1.1),(157.2,'pv_nut_2',(.5,.33,1.45),(.5,.3,1.7),.95),(160.3,'pv_box_2',(.42,.26,2.4),(.42,.24,2.7),1),(163.25,'flowers',(.5,.35,1),(.5,.45,1.15),2.1),
(168.7,'mirrorY_closer',(.72,.42,1.2),(.73,.4,1.9),1),(177.0,'pv_ash_room',(.5,.5,1),(.55,.5,1.15),1.15),(184.15,'pv_ash_room',(.75,.62,1.6),(.7,.6,1.5),1.2),(188.6,'pv_corridor',(.5,.5,1),(.515,.55,2.1),1.1),(196.2,'covered_hall',(.5,.5,1),(.5,.52,1.35),1.1),
(199.37,'city',(.65,.3,1.35),(.55,.35,1.25),1),(202.8,'chimney_smoke',(.5,.6,1),(.5,.55,1.12),.42),(205.79,'veil_kneel',(.5,.45,1),(.42,.4,1.2),1.25),(210.57,'hands_dirt',(.68,.42,1.5),(.68,.4,1.65),1.05),(216.3,'mirrorY_base',(.72,.42,1.3),(.72,.42,1.7),1),
(222.23,'pv_box_3',(.42,.35,1.4),(.42,.3,1.6),.95),(224.8,'pv_phone',(.5,.42,1.4),(.5,.42,1.6),.9),(228.7,'pv_nut_3',(.5,.33,1.45),(.5,.3,1.7),.95),(231.05,'pv_nut_3',(.5,.33,3),(.5,.345,4.2),.95),(233.9,'pv_veil_corner',(.72,.45,1.5),(.74,.4,2.1),1.5),
(236.7,'mirrorY_empty',(.72,.47,1.62),(.72,.47,1.9),.9),(245.6,'soot_drawing',(.47,.5,1),(.47,.5,1.15),.95),(248.47,'pv_ash_room',(.4,.45,1.3),(.45,.45,1.2),1.1),(251.7,'pv_ceiling',(.5,.4,1.1),(.5,.42,1),1.25),(258.2,'pv_morning',(.45,.5,1),(.72,.62,1.6),1),
(264.35,'pv_veil_corner',(.5,.5,1),(.68,.5,1.5),1.25),(269.7,'pv_veil_corner',(.78,.5,2.4),(.79,.53,3),1.25),(272.4,'insert_candle_out',(.5,.45,1),(.47,.42,1.12),.9),(274.35,'pv_box_4',(.5,.5,1),(.4,.5,1.5),.95),
(282.42,'pv_nut_3',(.5,.31,4),(.5,.32,4.4),1.1),(282.67,'pv_ceiling',(.5,.4,1.12),(.5,.45,1),1)]
T=[s[0] for s in S]
# 夢（または壊れた姿）が一瞬ちらつく：秒, 絵, (x,y,倍率)
FL=[(7.0,'veil_door',(.6,.4,1)),(12.15,'graveyard_night',(.4,.45,1)),(18.23,'veil_chair_night',(.7,.4,1.3)),(32.0,'veil_kneel',(.45,.4,1.1)),(35.19,'covered_hall',(.5,.5,1.2)),(52.9,'mirrorY_base',(.72,.42,1.7)),(60.87,'veil_door',(.6,.4,1.4)),
(99.9,'corridor',(.5,.45,1)),(119.15,'pv_nut_2',(.5,.335,1.4)),(135.35,'pv_box_2',(.42,.37,1.3)),(152.57,'pv_box_3',(.42,.31,1.55)),(159.19,'pv_nut_3',(.5,.31,1.62)),(181.21,'veil_kneel',(.42,.4,1.2)),(186.53,'comb',(.45,.4,1.1)),(192.95,'hall',(.5,.5,1)),(223.69,'pv_box_4',(.42,.4,1.4)),(255.77,'veil_door',(.6,.4,1.2)),(280.45,'photo_sisters',(.4,.3,2))]
BL=[(5.0,.35),(9.0,.5),(34.6,.3),(47.6,.3),(59.7,.35),(61.6,.3),(64.6,.3),(107.6,.35),(137.65,.35),(151.15,.3),(177.0,.5),(188.55,.4),(199.3,.35),(245.1,.6),(253.4,.4),(256.0,.35),(258.2,.5)]   # まばたき：閉じきる秒, 長さ
OFF=[(97.35,97.6),(101.6,101.9),(104.75,105.1),(107.3,107.71),(243.7,245.5),(281.9,282.42)]                           # 真っ暗
IM={}
def im(n):
    if n not in IM:
        if n[:3]=='pv_':
            a=np.asarray(Image.open(f'{R}/assets/img/pv/{n}.jpg'),np.float32); l=st.lum(a) if hasattr(st,'lum') else a@np.array([.3,.59,.11],np.float32)
            m=np.clip((a[...,0]-a[...,2]-22)/30,0,1) if n in('pv_corridor','pv_veil_corner') else np.zeros_like(l)
            l=l[...,None]; IM[n]=(Image.fromarray(np.clip(l+(a-l)*m[...,None]*1.15,0,255).astype(np.uint8)),Image.fromarray((m*255).astype(np.uint8)) if m.any() else None)
        else: a=st.img(n); k=st.IM[n+'#']; IM[n]=(a,k if k.getextrema()[1]>40 else None)
    return IM[n]
def crop(n,c,t,sway=0):
    a,m=im(n); x,y,z=c; w=a.width/z; h=w*H/W
    if h>a.height: h=a.height; w=h*W/H
    cx=x*a.width+sway*w*.0022*math.sin(t*1.1); cy=y*a.height+sway*w*.0022*math.sin(t*.83+1)
    X=min(max(cx-w/2,0),a.width-w); Y=min(max(cy-h/2,0),a.height-h); b=(X,Y,X+w,Y+h)
    f=np.asarray(a.resize((W,H),Image.BICUBIC,box=b),np.float32)
    if m is not None: f=f*(1+st.flick(t)*np.asarray(m.resize((W//4,H//4),Image.BILINEAR,box=b).resize((W,H),Image.BILINEAR),np.float32)[...,None]/255)
    return f,b
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.55*np.clip(np.hypot((xx-W/2)/(W*.62),(yy-H/2)/(H*.72))-.45,0,1)**1.3)[...,None]
SH=(1-.5*np.clip((yy/H-.72)/.16,0,1))[...,None]
rng=np.random.default_rng(7); NO=[rng.normal(0,1,(H//2,W//2)).astype(np.float32).repeat(2,0).repeat(2,1)[...,None] for _ in range(5)]
AP=rng.random((420,6))
def ash(t,n):
    if n<=0: return 0
    a=Image.new('L',(W//2,H//2)); d=ImageDraw.Draw(a)
    for p in AP[:int(n)]:
        s=.03+.05*p[2]; y=((p[1]+t*s)%1.1-.05)*H/2; x=((p[0]+.02*math.sin(t*(.5+p[3])+p[4]*6)+t*.006)%1)*W/2; r=.6+1.7*p[5]**3; d.ellipse((x-r,y-r,x+r,y+r),fill=int(70+120*p[4]))
    return np.asarray(a.filter(ImageFilter.GaussianBlur(.8)).resize((W,H)),np.float32)[...,None]*.6
ASH={'city':120,'window':60,'pv_ash_room':380,'chimney_smoke':140,'covered_hall':60,'nm_smoke':180,'graveyard_night':50,'soot_drawing':120,'nm_lying':90,'mirrorY_empty':60,'pv_box_4':70}
def paste_src(f,b,src,box,al):     # 元画像の座標 box に src を重ねる
    X,Y,X2,Y2=b; k=W/(X2-X); x0,y0,x1,y1=[(box[0]-X)*k,(box[1]-Y)*k,(box[2]-X)*k,(box[3]-Y)*k]; w,h=int(x1-x0),int(y1-y0)
    lay=Image.new('L',(W,H)); ma=Image.new('L',(W,H)); s,m=src; lay.paste(s.resize((w,h),Image.BICUBIC),(int(x0),int(y0))); ma.paste(m.resize((w,h),Image.BILINEAR),(int(x0),int(y0)))
    m=np.asarray(ma,np.float32)[...,None]/255*al; return f*(1-m)+np.asarray(lay,np.float32)[...,None]*m
def girl():
    if 'g' not in IM:
        g=im('mirrorY_base')[0].crop((1026,250,1386,690)).convert('L').filter(ImageFilter.GaussianBlur(2.2)); w,h=g.size; y,x=np.mgrid[0:h,0:w]
        IM['g']=(g.point(lambda v:min(255,int(v*1.25+16))),Image.fromarray((255*np.clip(1.9-2*np.hypot((x-w/2)/(w/2),(y-h/2)/(h/2)),0,1)).astype(np.uint8)))
    return IM['g']
def eye():
    if 'e' not in IM:
        a=im('eyes')[0].convert('L'); w=265; h=561; cw=int(a.height*.8*w/h); e=a.crop((1335-cw//2,40,1335+cw//2,40+int(a.height*.8))).resize((w,h),Image.BICUBIC).point(lambda v:min(255,int(v*1.5+22)))
        p=im('pv_phone')[0].convert('L').crop((700,139,965,700)); IM['e']=(e,p.point(lambda v:255 if v>225 else 0).filter(ImageFilter.GaussianBlur(1.2)))
    return IM['e']
def inner():                       # 仮面の奥の、泣いている目
    if 'n' not in IM:
        a=im('eyes')[0].convert('L').crop((1155,215,1515,540)).resize((336,304),Image.BICUBIC); h,w=304,336; y,x=np.mgrid[0:h,0:w]
        IM['n']=(a,Image.fromarray((255*np.clip(1.75-1.9*np.hypot((x-w/2)/(w/2),(y-h/2)/(h/2)),0,1)).astype(np.uint8)))
    return IM['n']
def breathe(f,b,t):                # 布団の中の誰かが、息をしている
    k=W/(b[2]-b[0]); cx,cy=(1130-b[0])*k,(560-b[1])*k; d=6*k*(.5+.5*math.sin((t-258)*1.9)); g=np.exp(-((xx-cx)/(300*k))**2-((yy-cy)/(130*k))**2)*d
    y=np.clip(yy+g,0,H-1.01); i=y.astype(np.int32); q=(y-i)[...,None]; j=xx.astype(np.int32); return f[i,j]*(1-q)+f[i+1,j]*q
def lids(o):
    if o>=.999: return 1
    if o<=.001: return 0
    c=H*.47; r=np.abs(yy-c)/(H*.78*o*np.sqrt(np.clip(1-((xx-W/2)/(W*.72))**2,.02,1))); return np.clip((1.06-r)/.22,0,1)[...,None]
def shot(t):
    i=bisect.bisect_right(T,t+1e-6)-1; a,n,c0,c1,br=S[i]; e=T[i+1] if i+1<len(T) else DUR; u=(t-a)/(e-a); u=u*u*(3-2*u)*.5+u*.5
    for q,m,c in FL:
        if q<=t<q+.125: return crop(m,c,t)[0]*1.05,m
    f,b=crop(n,[p+(r-p)*u for p,r in zip(c0,c1)],t,1); k=t-a
    if n=='eyes' and a>140: f,b=crop(n,(.3,.4,1.15+.1*u+.035*max(0,math.sin(k*2*math.pi/.74))**6),t)
    if n=='pv_washroom': f=paste_src(f,b,girl(),(985,150,1255,480),.86*ss(49.2,55.5,t)*(1-ss(58.9,59.5,t)))
    if n=='pv_phone':
        on=ss(13.6,13.75,t)*(1-ss(16.2,16.3,t)) if t<20 else ss(225.6,225.8,t)
        if on>0: f=paste_src(f,b,eye(),(700,139,965,700),on)
        f=f*(.93+.07*math.sin(t*31)*math.sin(t*7))
    if n=='pv_fridge': f=f*(.94+.06*math.sin(t*47)*math.sin(t*5.3))
    if n=='pv_train': f=f*(1-.55*(math.sin(t*13)*math.sin(t*3.1)>.86))
    if n=='pv_nut_3' and 231<t<234: f=paste_src(f,b,inner(),(794,279,878,355),ss(231.4,232.3,t))
    if n=='pv_morning': f=breathe(f,b,t)
    if 196.2<=t<197.7: g,_=crop('pv_corridor',(.515,.55,2.1),t); q=ss(196.2,197.7,t); f=g*(1-q)+f*q      # 部屋の廊下が、屋敷の廊下につながる
    if n=='insert_candle_out': br*=1-ss(273.4,274.3,t)
    if a==282.67: br*=1-.62*ss(283.6,284.8,t)
    return f*br,n
def text(f,s,z,y,al,col=(236,236,236),track=0,T0=None,t=0,end=1e9):
    F=font(z); w=F.getlength(s)+track*(len(s)-1); x=W/2-w/2; a=Image.new('L',(W,H)); d=ImageDraw.Draw(a)
    for j,c in enumerate(s):
        q=1 if T0 is None else ss(0,.32,t-T0[j]+.05)
        if q>0: d.text((x+F.getlength(s[:j])+track*j,y+(1-q)*7),c,font=F,fill=int(255*q),anchor='lm')
    y0,y1=int(max(0,y-z*1.3)),int(min(H,y+z*1.3)); a=a.crop((0,y0,W,y1))
    sh=np.asarray(a.filter(ImageFilter.GaussianBlur(9)),np.float32)[...,None]/255; m=np.asarray(a,np.float32)[...,None]/255*al; r=f[y0:y1]
    r=r*(1-np.clip(sh*1.5,0,.75)*al); r=r+np.array(col,np.float32)*sh*.16*al; f[y0:y1]=r*(1-m)+np.array(col,np.float32)*m; return f
ROW=[]
for i,(s,ts,e) in enumerate(LINES): ROW.append(1 if i and ROW[i-1]==0 and LINES[i-1][2]>ts[0]+.4 else 0)
def frame(i):
    t=i/FPS; f,n=shot(t); f=f*VG
    a=ash(t,ASH.get(n,0))
    f=f+a
    o=1.0
    if t<2.4: o=ss(.5,2.2,t)
    for c,d in BL:
        if abs(t-c)<d: o=min(o,ss(.12,1,abs(t-c)/d))
    f=f*lids(o)
    for a,b in OFF:
        if a<=t<b: f=f*0
    act=[(l,ROW[j]) for j,l in enumerate(LINES) if l[1][0]-.05<=t<l[2]]
    if act: f=f*SH
    for (s,ts,e),r in act:
        al=min(1,(e-t)/.45)
        if s.startswith('心の'): f=text(f,s,76,H*.47,al,(170,128,255),8,ts,t)
        elif s[0] in 'Wa' and ts[0]>260: f=text(f,s,62,(870,952)[r],al,track=3,T0=ts,t=t)
        else: f=text(f,s,56,(886,964)[r],al,track=3,T0=ts,t=t)
    k=ss(20.1,21.3,t)*(1-ss(23.2,24.1,t))
    if k>0: f=text(f,'Somniphobia',118,H*.46,k,track=16)
    k=1-ss(288.6,289.7,t); q=ss(284.2,285.4,t)*k
    if q>0: f=text(f,'Somniphobia',118,H*.43,q,track=16); f=text(f,'shou.5150',46,H*.56,ss(285,286,t)*k,track=8); f=text(f,'DIRT AND SMOKE 主題歌',34,H*.635,ss(285.4,286.4,t)*k*.75,track=6)
    f=f*k+NO[i*3%5]*3.6
    return np.clip(f,0,255).astype(np.uint8)
def part(a,b,o):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','21','-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0
if __name__=='__main__':
    if sys.argv[1]=='--still':
        ts=[float(x) for x in sys.argv[2].split(',')]; s=Image.new('RGB',(5*384,-(-len(ts)//5)*216))
        for k,t in enumerate(ts): s.paste(Image.fromarray(frame(round(t*FPS))).resize((384,216)),(k%5*384,k//5*216))
        s.save(sys.argv[3]); sys.exit()
    N=int(DUR*FPS); tmp=sys.argv[2]; q=[N*k//4 for k in range(5)]; fs=[f'{tmp}/v{k}.mp4' for k in range(4)]
    P=[Process(target=part,args=(q[k],q[k+1],fs[k])) for k in range(4)]; [p.start() for p in P]; [p.join() for p in P]; assert all(p.exitcode==0 for p in P)
    open(tmp+'/v.txt','w').write(''.join(f"file '{f}'\n" for f in fs))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',tmp+'/v.txt','-i',R+'/assets/audio/somniphobia.mp3','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',sys.argv[1]],check=True)
