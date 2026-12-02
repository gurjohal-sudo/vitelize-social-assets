import sys, subprocess, math, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

TEAL=(54,172,160); ORANGE=(241,100,34); BLACK=(19,19,19); GREY=(230,235,234); WHITE=(255,255,255)
FONT="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
T="/home/claude/vsa/tools/"
_fc={}
def F(sz,w=700):
    k=(sz,w)
    if k not in _fc:
        f=ImageFont.truetype(FONT,sz); f.set_variation_by_axes([w]); _fc[k]=f
    return _fc[k]
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def prog(t,t0,d=0.35): return ease((t-t0)/d)
def circ(im,sz):
    im=im.convert("RGB").resize((sz,sz)); m=Image.new("L",(sz,sz),0); ImageDraw.Draw(m).ellipse((0,0,sz,sz),fill=255)
    o=Image.new("RGBA",(sz,sz)); o.paste(im,(0,0)); o.putalpha(m); return o
jon=Image.open(T+"people/team-cerf.jpg"); core=Image.open(T+"people/core-progression-logo.png").convert("RGBA")
logo=Image.open(T+"logo-white.png").convert("RGBA")
def wrap(d,text,font,maxw):
    out=[];line=""
    for w in text.split():
        t=(line+" "+w).strip()
        if d.textlength(t,font=font)<=maxw: line=t
        else: out.append(line); line=w
    out.append(line); return out
CW,CH=878,480
def card_base():
    im=Image.new("RGBA",(CW,CH),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,CW,CH),24,fill=(255,255,255,255)); d.rectangle((0,0,10,CH),fill=ORANGE)
    return im,d
def pill(d,xy,text,fill,fg=WHITE,font=None):
    font=font or F(22,700); w=d.textlength(text,font=font)
    d.rounded_rectangle((xy[0],xy[1],xy[0]+w+34,xy[1]+44),22,fill=fill); d.text((xy[0]+17,xy[1]+22),text,font=font,fill=fg,anchor="lm"); return xy[0]+w+34
def slide(im,t,t0,dy=26):
    p=prog(t,t0); a=np.array(im); 
    return p, int((1-p)*dy)

def row_item(im,d,y,text,t,t0,check=True,h=84):
    p=prog(t,t0)
    if p<=0: return
    layer=Image.new("RGBA",(CW,CH),(0,0,0,0)); ld=ImageDraw.Draw(layer)
    yy=y+int((1-p)*20)
    ld.rounded_rectangle((36,yy,CW-24,yy+h),16,fill=(*GREY,255))
    ld.ellipse((54,yy+h/2-20,94,yy+h/2+20),fill=TEAL); ld.line((63,yy+h/2,72,yy+h/2+9,86,yy+h/2-8),fill=WHITE,width=5)
    ld.text((114,yy+h/2),text,font=F(30,800),fill=BLACK,anchor="lm")
    a=layer.split()[3].point(lambda v:int(v*p)); layer.putalpha(a); im.alpha_composite(layer)

def hook(t,t0,eyebrow,headline,sub=None):
    im,d=card_base()
    d.text((44,52),eyebrow,font=F(21,700),fill=TEAL)
    lines=[]
    # headline parts: list of (text,color)
    y=100
    for ln in headline:
        x=44
        for txt,col in ln:
            d.text((x,y),txt,font=F(54,800),fill=col); x+=d.textlength(txt,font=F(54,800))
        y+=70
    if sub: d.text((44,y+14),sub,font=F(26,600),fill=(90,90,90))
    return im
def datecard(t,t0,variant):
    im,d=card_base()
    d.text((44,48),"LIVE SESSION FOR GYM OWNERS",font=F(21,700),fill=TEAL)
    d.text((44,96),"Wed, Dec 16",font=F(88,800),fill=BLACK)
    d.text((44,206),"3:30 pm MT",font=F(88,800),fill=ORANGE)
    d.text((44,326),"2:30 pm PT  |  4:30 pm CT  |  5:30 pm ET",font=F(28,700),fill=(70,70,70))
    d.rounded_rectangle((44,384,CW-44,444),14,fill=BLACK); d.text((CW/2,414),"60 minutes. Live Q&A. Register: link in comments",font=F(25,700),fill=WHITE,anchor="mm")
    return im
def lineup(t,t0):
    im,d=card_base()
    d.text((44,40),"THE SPEAKERS",font=F(21,700),fill=TEAL)
    rows=[("craig","Dr. Micah Craig, MD","MEDICAL DIRECTOR, VITELIZE",0),("jon","Jon Cerf","FOUNDER, CORE PROGRESSION",0.0),("EC","Elena Cisneros","HOST, VITELIZE",2.4),("AN","Alexis Nixon","VITELIZE",3.4)]
    y=82
    for k,name,role,off in rows:
        p=prog(t,t0+off)
        if p<=0: y+=96; continue
        layer=Image.new("RGBA",(CW,CH),(0,0,0,0)); ld=ImageDraw.Draw(layer); yy=y+int((1-p)*18)
        ld.rounded_rectangle((32,yy,CW-24,yy+88),16,fill=(*GREY,255))
        if k=="craig":
            ld.ellipse((44,yy+8,116,yy+80),fill=TEAL); ld.text((80,yy+44),"MC",font=F(26,800),fill=WHITE,anchor="mm")
        elif k=="jon":
            layer.alpha_composite(circ(jon,72),(44,yy+8))
        else:
            ld.ellipse((44,yy+8,116,yy+80),fill=ORANGE); ld.text((80,yy+44),k,font=F(26,800),fill=WHITE,anchor="mm")
        ld.text((134,yy+32),name,font=F(30,800),fill=BLACK,anchor="lm"); ld.text((134,yy+64),role,font=F(15,700),fill=TEAL,anchor="lm")
        if k=="jon":
            c=core.copy(); c.thumbnail((140,70)); bg=Image.new("RGBA",(c.width+16,c.height+10),(255,255,255,255)); bg.alpha_composite(c,(8,5)); layer.alpha_composite(bg,(CW-24-bg.width-12,yy+(88-bg.height)//2))
        a=layer.split()[3].point(lambda v:int(v*p)); layer.putalpha(a); im.alpha_composite(layer); y+=96
    return im
def agenda(t,t0,items,title="WHAT DR. CRAIG COVERS"):
    im,d=card_base(); d.text((44,44),title,font=F(21,700),fill=TEAL)
    y=86
    for txt,at in items:
        row_item(im,d,y,txt,t,at); y+=98
    return im
def joncard(t,t0):
    im,d=card_base()
    pj=circ(jon,150); im.alpha_composite(pj,(40,44))
    d.text((216,70),"Jon Cerf",font=F(42,800),fill=BLACK); d.text((216,122),"FOUNDER, CORE PROGRESSION",font=F(18,700),fill=TEAL)
    c=core.copy(); c.thumbnail((200,100)); im.alpha_composite(c,(CW-24-c.width-14,52))
    items=[("Why it belongs in the gym",0),("The missed revenue",1.5),("The growth engine gyms are missing",2.9)]
    y=216
    for txt,off in items:
        row_item(im,d,y,txt,t,t0+off,h=70); y+=84
    return im
def kinetic(t,t0):
    im,d=card_base()
    p1=prog(t,t0,0.4); p2=prog(t,t0+1.6,0.4)
    l1=Image.new("RGBA",(CW,CH),(0,0,0,0)); d1=ImageDraw.Draw(l1)
    d1.text((44,70),"The gym keeps",font=F(78,800),fill=BLACK); d1.text((44,160),"the floor.",font=F(78,800),fill=BLACK)
    l1.putalpha(l1.split()[3].point(lambda v:int(v*p1))); im.alpha_composite(l1)
    l2=Image.new("RGBA",(CW,CH),(0,0,0,0)); d2=ImageDraw.Draw(l2); oy=int((1-p2)*30)
    d2.text((44,270+oy),"Vitelize carries",font=F(78,800),fill=ORANGE); d2.text((44,360+oy),"the medicine.",font=F(78,800),fill=ORANGE)
    l2.putalpha(l2.split()[3].point(lambda v:int(v*p2))); im.alpha_composite(l2)
    return im
def cta(t,t0):
    im,d=card_base()
    d.text((44,48),"SAVE YOUR SEAT",font=F(21,700),fill=TEAL)
    d.text((44,92),"Register now.",font=F(80,800),fill=BLACK)
    d.text((44,196),"Link in the comments",font=F(48,800),fill=ORANGE)
    d.text((44,290),"Wed, Dec 16  |  3:30 pm MT  |  2:30 pm PT",font=F(30,800),fill=BLACK)
    d.text((44,340),"Dr. Micah Craig, Jon Cerf, Elena Cisneros, Alexis Nixon",font=F(21,700),fill=(80,80,80))
    lg=logo.copy(); 
    d.rounded_rectangle((44,392,CW-44,452),14,fill=BLACK); d.text((CW/2,422),"VITELIZE HEALTH  |  vitelize.com",font=F(24,700),fill=WHITE,anchor="mm")
    return im
def vsapp(t,t0):
    im,d=card_base()
    d.text((44,44),"WHO OWNS THE MEMBER RELATIONSHIP",font=F(20,700),fill=TEAL)
    cols=[("AN APP",["No local coach","Remote only","No relationship"],(120,120,120)),("YOUR GYM",["In person coaching","Resistance training","Trust already built"],TEAL)]
    for i,(h,its,col) in enumerate(cols):
        x=44+i*410
        d.rounded_rectangle((x,92,x+380,CH-36),18,fill=(*GREY,255)); d.text((x+24,128),h,font=F(34,800),fill=col if i else (90,90,90),anchor="lm")
        for j,it in enumerate(its):
            p=prog(t,t0+0.6+i*0.9+j*0.35)
            if p>0:
                yy=186+j*72
                d.text((x+24,yy),("x  " if i==0 else "+  ")+it,font=F(25,700),fill=(BLACK if i else (100,100,100)))
    return im
def trainers(t,t0):
    im,d=card_base(); d.text((44,44),"THE MODEL",font=F(21,700),fill=TEAL)
    items=[("Physician-led, clinician delivered",0),("Your trainers lead resistance training",1.2),("Your members stay in your gym",2.4)]
    y=90
    for txt,off in items: row_item(im,d,y,txt,t,t0+off,h=88); y+=106
    return im

def build(which,mode):
    src=f"/home/claude/webinar/{which}2.mp4"
    if which=="A":
        dur=31.28
        P=[(0.35,2.51,"I'm Doctor Micah Craig, Medical Director at Vitelize."),(3.06,4.56,"On Wednesday, December 16,"),(4.82,6.54,"I'm speaking at a live session for gym owners,"),(7.21,9.17,"alongside Jon Cerf of Core Progression,"),(9.61,11.36,"Elena Cisneros and Alexis Nixon."),(11.93,13.50,"I'll walk through the therapies we offer,"),(13.98,15.35,"how physician oversight works,"),(15.71,17.34,"the intake and the virtual consult,"),(17.86,19.31,"and how medication reaches the patient."),(19.88,22.42,"Jon will explain why these therapies belong in the gym,"),(22.87,24.93,"and the revenue and growth engine gyms are missing."),(25.81,26.93,"Your trainers keep the floor."),(27.46,28.90,"Our clinicians carry the medicine."),(29.44,31.1,"Register using the link in the comments.")]
        def panel(t):
            if t<3.0: return hook(t,0,"LIVE SESSION FOR GYM OWNERS",[[("Physician-led care,",BLACK)],[("inside the gym.",ORANGE)]],"Wednesday, December 16"),0.0
            if t<7.1: return datecard(t,3.0,0),3.0
            if t<11.9: return lineup(t,7.1),7.1
            if t<19.9: return agenda(t,11.9,[("The therapies we offer",11.93),("Physician oversight",13.98),("Intake and virtual consult",15.71),("Medication delivery",17.86)]),11.9
            if t<25.6: return joncard(t,19.9),19.9
            if t<29.3: return kinetic(t,25.7),25.7
            return cta(t,29.3),29.3
    else:
        dur=17.4
        P=[(0.38,2.39,"Your members are already asking about metabolic health."),(2.76,4.45,"Many of them are getting that care from an app"),(4.96,6.03,"and never set foot in your gym."),(6.73,9.1,"On December 16, I'll show you how a physician-led program"),(9.1,10.8,"can run through your gym instead,"),(11.18,13.64,"with your trainers delivering the resistance training that supports it."),(14.32,15.06,"Join our live session."),(15.59,17.2,"The registration link is in the comments.")]
        def panel(t):
            if t<4.9: return hook(t,0,"A QUESTION FOR GYM OWNERS",[[("Your members are",BLACK)],[("already asking.",ORANGE)]],"About metabolic health"),0.0
            if t<6.7: return vsapp(t,4.9),4.9
            if t<11.1: return datecard(t,6.7,0),6.7
            if t<15.5: return trainers(t,11.1),11.1
            return cta(t,15.5),15.5
    if mode=="v": W,H=1080,1920
    else: W,H=1920,1080
    fps=30; n=int(dur*fps)
    # background
    bg=Image.new("RGBA",(W,H),BLACK+(255,)); bd=ImageDraw.Draw(bg)
    for y in range(H): 
        k=y/H; bd.line((0,y,W,y),fill=(int(19+10*k),int(19+22*k),int(19+22*k),255))
    if mode=="v":
        vx,vy,vw,vh=72,330,936,560   # video window
        px,py=101,1035
        capy=1000-110
    else:
        vx,vy,vw,vh=60,110,1150,647
        px,py=1260,160
    bd.ellipse((W-420,-200,W+200,420),fill=(54,172,160,40))
    lg=logo.copy(); lw=330 if mode=="v" else 300; lg.thumbnail((lw,200)); bg.alpha_composite(lg,((W-lg.width)//2 if mode=="v" else 60, 190 if mode=="v" else 36))
    # footer strip
    if mode=="v":
        bd.rectangle((0,1640,W,1700),fill=ORANGE); 
    # ffmpeg
    if mode=="v":
        vf=f"[0:v]scale=-2:{vh},crop={vw}:{vh}:{int(930/1080*vh*1920/1080*0+ (930*vh/1080 - vw/2))}:0[v]"
    else:
        vf=f"[0:v]scale={vw}:{vh}[v]"
    cmd=["ffmpeg","-v","error","-y","-i",src,"-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(fps),"-i","-","-i",T+"music/athletic_percussive.flac",
         "-filter_complex",vf+f";[v]format=rgba[vv];[1:v]format=rgba[ov];[ov][vv]overlay={vx}:{vy}:shortest=0[tmp];"
         f"[tmp]null[outv];[0:a]volume=1.0[va];[2:a]volume=0.10,atrim=0:{dur},afade=t=in:d=0.5,afade=t=out:st={dur-1.2}:d=1.2[ma];[va][ma]amix=inputs=2:duration=first:normalize=0[a]",
         "-map","[outv]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-t",f"{dur}",f"/home/claude/webinar/build/{which}_{mode}.mp4"]
    # overlay order: ov (bg) under video? we need bg below video: base=bg frames(stdin), top=video; fix order above: [ov][vv] overlay puts vv over ov. but we then need cards over video -> second pass via drawing into stdin frames isn't possible. so draw cards on stdin too, with video hole transparent? Instead composite everything in PIL except video, video placed beneath stdin layer with transparent hole.
    cmd=["ffmpeg","-v","error","-y","-i",src,"-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(fps),"-i","-","-i",T+"music/athletic_percussive.flac",
         "-filter_complex",f"color=c=0x131313:s={W}x{H}:r={fps}[base];"+vf+f";[base][v]overlay={vx}:{vy}[bv];[1:v]format=rgba[ov];[bv][ov]overlay=0:0:format=auto[outv];"
         f"[2:a]volume=0.10,atrim=0:{dur},afade=t=in:d=0.5,afade=t=out:st={dur-1.2}:d=1.2[ma];[0:a][ma]amix=inputs=2:duration=first:normalize=0[a]",
         "-map","[outv]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-t",f"{dur}",f"/home/claude/webinar/build/{which}_{mode}.mp4"]
    pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    # static layer: bg with hole
    static=bg.copy()
    sd=ImageDraw.Draw(static)
    # hole punch for video window
    hole=Image.new("L",(W,H),255); hd=ImageDraw.Draw(hole); hd.rounded_rectangle((vx,vy,vx+vw,vy+vh),22,fill=0)
    sa=np.array(static); sa[...,3]=np.minimum(sa[...,3],np.array(hole)); static=Image.fromarray(sa)
    # window border
    ImageDraw.Draw(static).rounded_rectangle((vx-3,vy-3,vx+vw+3,vy+vh+3),24,outline=TEAL+(255,),width=4)
    # round the corners of video by an overlay mask: draw corner masks
    cm=Image.new("RGBA",(W,H),(0,0,0,0)); 
    corner=Image.new("L",(W,H),0); cd=ImageDraw.Draw(corner); cd.rectangle((vx,vy,vx+vw,vy+vh),fill=255); cd.rounded_rectangle((vx,vy,vx+vw,vy+vh),22,fill=0)
    cm.paste(Image.new("RGBA",(W,H),BLACK+(255,)),(0,0),corner)
    static.alpha_composite(cm)
    for i in range(n):
        t=i/fps
        fr=static.copy()
        # lower third on video
        p=prog(t,0.5,0.4)*(1-prog(t,4.6,0.3))
        if p>0:
            lt=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lt)
            bx=vx+24; by=vy+vh-110+int((1-p)*30)
            ld.rounded_rectangle((bx,by,bx+470,by+84),14,fill=(19,19,19,225)); ld.rectangle((bx,by,bx+8,by+84),fill=ORANGE)
            ld.text((bx+28,by+30),"Dr. Micah Craig, MD",font=F(28,800),fill=WHITE,anchor="lm"); ld.text((bx+28,by+60),"MEDICAL DIRECTOR, VITELIZE",font=F(16,700),fill=TEAL,anchor="lm")
            lt.putalpha(lt.split()[3].point(lambda v:int(v*p))); fr.alpha_composite(lt)
        # captions
        cap=[c for c in P if c[0]<=t<=c[1]+0.15]
        d=ImageDraw.Draw(fr)
        if cap:
            txt=cap[0][2]; f=F(36 if mode=="v" else 34,800)
            if mode=="v":
                lines=wrap(d,txt,f,vw); y0=vy+vh+22
                for k,l in enumerate(lines[:2]):
                    d.text((W/2,y0+k*46),l,font=f,fill=WHITE,anchor="mt",stroke_width=0)
            else:
                lines=wrap(d,txt,f,vw); y0=vy+vh+30
                for k,l in enumerate(lines[:2]):
                    d.text((vx+vw/2,y0+k*44),l,font=f,fill=WHITE,anchor="mt")
        # panel card
        card,t0=panel(t)
        p=prog(t,t0,0.4)
        out=1.0
        if mode=="v":
            cx,cy=px,py+int((1-p)*40)
            c=card
        else:
            c=card.resize((630,int(CH*630/CW)),Image.LANCZOS)
            cx=1240; cy=210+int((1-p)*40)
        if p>0:
            a=c.split()[3].point(lambda v:int(v*min(1,p*1.6))); c2=c.copy(); c2.putalpha(a); fr.alpha_composite(c2,(cx,cy))
        # progress bar
        d.rectangle((0,H-10 if mode=="v" else H-8,int(W*t/dur),H-10+10 if mode=="v" else H),fill=ORANGE)
        if mode=="v":
            d.text((W/2,1670),"Live session for gym owners  |  Wed Dec 16  |  3:30 pm MT",font=F(26,800),fill=WHITE,anchor="mm")
        else:
            d.rounded_rectangle((60,860,W-60,930),14,fill=ORANGE); d.text((W/2,895),"Live session for gym owners  |  Wed Dec 16  |  3:30 pm MT  |  Register: link in comments",font=F(30,800),fill=WHITE,anchor="mm")
        pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()
if __name__=="__main__":
    build(sys.argv[1],sys.argv[2])
