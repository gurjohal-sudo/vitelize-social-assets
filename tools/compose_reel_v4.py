import sys, subprocess
from PIL import Image, ImageDraw, ImageFont
FD="/home/claude/webinar/v2/fonts/"
TEAL=(79,195,181); FIELD=(12,58,54); WHITE=(255,255,255); MUTE=(190,210,206)
def F(sz,w=800): return ImageFont.truetype(FD+f"pj{w}.ttf",sz)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def prog(t,t0,d=0.3): return ease((t-t0)/d)
SRC="/tmp/hg/B4.mp4"; DUR=19.5; W,H=1080,1920; FPS=30
logo=Image.open("/home/claude/vsa/tools/logo-white.png").convert("RGBA"); logo.thumbnail((300,120))
CAPS=[(0.38,2.49,"Your members are already asking about metabolic health."),(2.91,4.56,"Many of them are getting that care online,"),(4.92,6.32,"and your gym is not part of it."),(6.84,7.81,"On December 16,"),(8.23,9.9,"I'll show you how a physician-led program"),(9.9,12.03,"can become a new revenue stream for your gym,"),(12.61,15.50,"with your trainers delivering the resistance training that supports it."),(16.10,17.01,"Join our live session."),(17.52,19.26,"The registration link is in the comments.")]
HOOKS={"q":[("A member asks you about",WHITE),("metabolic health.",WHITE),("What do you say?",TEAL)],
       "w":[("Your members are asking.",WHITE),("Who is answering?",TEAL)]}
def cards(variant):
    return [
     (0.0,2.7,HOOKS[variant],None),
     (2.7,6.6,[("Many get that care",WHITE),("online.",TEAL)],"Your gym is not part of it."),
     (6.6,12.4,[("A new revenue stream",WHITE),("for your gym.",TEAL)],"Live session: Wed, Dec 16  |  3:30 pm MT  |  2:30 pm PT"),
     (12.4,16.0,[("Physician-led care.",WHITE),("Your trainers lead.",TEAL)],"Your members stay in your gym."),
     (16.0,19.5,[("Register now.",WHITE),("Link in the comments.",TEAL)],"Wed, Dec 16  |  3:30 pm MT"),
    ]
def wrap(d,text,font,maxw):
    out=[];line=""
    for w in text.split():
        t=(line+" "+w).strip()
        if d.textlength(t,font=font)<=maxw: line=t
        else: out.append(line); line=w
    out.append(line); return out
def build(variant,outp):
    cs=cards(variant)
    cmd=["ffmpeg","-v","error","-y","-i",SRC,"-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
      "-filter_complex",f"color=c=0x0C3A36:s={W}x{H}:r={FPS}[base];[0:v]crop=1080:1080:420:0,fps={FPS}[v];[base][v]overlay=0:640[bv];[1:v]format=rgba[ov];[bv][ov]overlay=0:0:format=auto[outv]",
      "-map","[outv]","-map","0:a","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-t",str(DUR),outp]
    pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(int(DUR*FPS)):
        t=i/FPS
        fr=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(fr)
        fr.alpha_composite(logo,((W-logo.width)//2,150))
        for (a,b,lines,sub) in cs:
            if a<=t<b:
                p=prog(t,a,0.25); oy=int((1-p)*24)
                layer=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(layer)
                fs=72 if variant=="q" and a==0 else 78
                f=F(fs,800); y=330+oy
                for txt,col in lines:
                    ld.text((W/2,y),txt,font=f,fill=col,anchor="mt"); y+=fs+10
                if sub: ld.text((W/2,y+14),sub,font=F(36,700),fill=MUTE,anchor="mt")
                layer.putalpha(layer.split()[3].point(lambda v:int(v*p)))
                fr.alpha_composite(layer)
        # lower third name
        if 0.4<=t<4.5:
            p=prog(t,0.4,0.3)
            ld=ImageDraw.Draw(fr); ld.rounded_rectangle((60,1200,620,1284),14,fill=(8,36,33,230))
            ld.text((88,1226),"Dr. Micah Craig, MD",font=F(30),fill=WHITE,anchor="lm"); ld.text((88,1262),"MEDICAL DIRECTOR, VITELIZE",font=F(17,700),fill=TEAL,anchor="lm")
        # caption
        cap=[c for c in CAPS if c[0]<=t<=c[1]+0.15]
        if cap:
            f=F(44,800); lines=wrap(d,cap[0][2],f,900)[:2]
            h=len(lines)*56+28; y0=1490-h
            d.rounded_rectangle((70,y0,W-70,1490),20,fill=(8,36,33,225))
            for k,l in enumerate(lines): d.text((W/2,y0+14+k*56),l,font=f,fill=WHITE,anchor="mt")
        d.rectangle((0,H-12,int(W*t/DUR),H),fill=TEAL)
        d.text((W/2,1800),"VITELIZE HEALTH  |  vitelizehealth.com",font=F(26,700),fill=MUTE,anchor="mm")
        pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()
if __name__=="__main__": build(sys.argv[1],sys.argv[2])
