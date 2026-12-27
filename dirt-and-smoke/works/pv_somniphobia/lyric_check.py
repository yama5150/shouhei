"""歌詞タイミング確認版（横長 1280x720）。python3 lyric_check.py out.mp4 / --still 秒,.. out.png　絵は仮。"""
import sys,os,subprocess,importlib.util,bisect
import numpy as np
from multiprocessing import Process
from PIL import Image,ImageDraw,ImageFont
from lyrics import LINES
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(HERE+'/../..')
sp=importlib.util.spec_from_file_location('st',R+'/works/story_20s/render.py'); st=importlib.util.module_from_spec(sp); sp.loader.exec_module(st)
W,H,FPS,DUR=1280,720,24,289.97
st.font(40); F=ImageFont.truetype(st.FONT,40); S=ImageFont.truetype(st.FONT,19)
# (開始秒, 絵 か '*まだ無い絵の説明')
BG=[(0,'*夜の天井'),(9,'*布団の中、スマホの光'),(19.6,'city'),(30.2,'*深夜の台所、冷蔵庫の灯り'),(36.6,'comb'),(42.3,'needle'),(48.3,'*洗面所の鏡'),(54.1,'mirrorY_base'),
(59.8,'covered_hall'),(65,'veil_door'),(68.7,'mirrorY_smile'),(74.7,'graveyard_night'),(80.2,'veil_hair'),(85.8,'photo_sisters'),(92.5,'*終電。端の席に、くるみ割り人形'),(104,'corridor'),
(114.4,'*くるみ割り人形（口は閉じてる）'),(120.2,'visitor_door'),(126,'hands_dirt'),(131.6,'*枕元に、オルゴール'),(138,'mirror_moon'),(144,'eyes'),(151.2,'*オルゴールにひび'),(153.6,'veil_chair_night'),(157.3,'*人形の口が少し開く'),
(163.2,'flowers'),(168.8,'mirrorY_closer'),(177,'*部屋に灰が降る'),(188.5,'*マンションの廊下。奥に灯り'),(199.6,'city'),(205.8,'veil_kneel'),(210.6,'hands_dirt'),(216.7,'mirrorY_base'),(222.4,'*オルゴールの歯が欠ける'),(228.8,'*人形の口が大きく開く'),
(234,'*部屋の隅に、ヴェールの女'),(236.8,'mirrorY_empty'),(245.8,'soot_drawing'),(251.9,'*朝。起き上がる後ろ姿。ベッドには、まだ誰か寝てる'),(264.3,'mirrorY_empty'),(274,'*壊れたオルゴールが止まる'),(285,'')]
ST=[b[0] for b in BG]; yy=np.linspace(0,1,H)[:,None]; SH=(1-.72*np.clip((yy-.55)/.3,0,1))[...,None]
def bg(t):
    i=bisect.bisect_right(ST,t)-1; a,n=BG[i]; e=ST[i+1] if i+1<len(ST) else DUR; k=t-a
    if not n or n[0]=='*':
        im=Image.new('RGB',(W,H),(9,9,9))
        if n: d=ImageDraw.Draw(im); d.text((W/2,300),n[1:],font=F,fill=(92,92,92),anchor='mm'); d.text((W/2,350),'（絵待ち）',font=S,fill=(70,70,70),anchor='mm')
        return im
    im=st.img(n); w=im.width*(.98-.10*k/max(e-a,1)); h=w*H/W
    if h>im.height: h=im.height; w=h*W/H
    x,y=(im.width-w)/2,(im.height-h)/2
    f=np.asarray(im.resize((W,H),Image.BILINEAR,box=(x,y,x+w,y+h)),np.float32)*(min(1,k/.4)*min(1,max(0,(e-t)/.3))*.8)*SH
    return Image.fromarray(f.astype(np.uint8))
def frame(i):
    t=i/FPS; im=bg(t); d=ImageDraw.Draw(im); act=[l for l in LINES if l[1][0]<=t<l[2]]
    for r,(s,T,e) in enumerate(act):
        y=588+(r-(len(act)-1)/2)*58; x=W/2-F.getlength(s)/2; o=min(1,(e-t)/.3); base=(178,140,255) if s.startswith('心の') else (240,240,240)
        for j,c in enumerate(s):
            q=max(0,min(1,(t-T[j])/.18))*o
            if q>0: X=x+F.getlength(s[:j]); d.text((X+2,y+2),c,font=F,fill=(0,0,0),anchor='lm'); d.text((X,y),c,font=F,fill=tuple(int(b*q) for b in base),anchor='lm')
    d.text((24,20),f'{int(t//60)}:{t%60:04.1f}',font=ImageFont.truetype(st.FONT,30),fill=(150,150,150))
    return im
def part(a,b,o):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','23','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0
if __name__=='__main__':
    if sys.argv[1]=='--still':
        ts=[float(x) for x in sys.argv[2].split(',')]; s=Image.new('RGB',(4*430,-(-len(ts)//4)*242))
        for k,t in enumerate(ts): s.paste(frame(int(t*FPS)).resize((430,242)),(k%4*430,k//4*242))
        s.save(sys.argv[3]); sys.exit()
    N=int(DUR*FPS); tmp=sys.argv[2]; q=[N*k//4 for k in range(5)]; fs=[f'{tmp}/p{k}.mp4' for k in range(4)]
    P=[Process(target=part,args=(q[k],q[k+1],fs[k])) for k in range(4)]; [p.start() for p in P]; [p.join() for p in P]; assert all(p.exitcode==0 for p in P)
    open(tmp+'/l.txt','w').write(''.join(f"file '{f}'\n" for f in fs))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',tmp+'/l.txt','-i',R+'/assets/audio/somniphobia.mp3','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[1]],check=True)
