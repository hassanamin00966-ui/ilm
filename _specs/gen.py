# usage: python3 gen.py spec.json outdir
from PIL import Image, ImageDraw, ImageFont
import sys, json, os, subprocess
spec=json.load(open(sys.argv[1])); OUT=sys.argv[2]; os.makedirs(OUT,exist_ok=True)
NAVY=(11,31,58); NAVY2=(20,48,86); GREEN=(31,160,85); LIGHT=(232,245,236); WHITE=(255,255,255); GOLD=(245,190,60); MUTE=(60,90,120)
F='/usr/share/fonts/truetype/liberation/'
def f(w,s): return ImageFont.truetype(F+{'b':'LiberationSerif-Bold.ttf','m':'LiberationSerif-Regular.ttf','r':'LiberationSerif-Italic.ttf'}[w],s)
def wrap(d,text,font,maxw):
    lines=[]
    for para in text.split('\n'):
        cur=''
        for w in para.split():
            t=(cur+' '+w).strip()
            if d.textlength(t,font=font)<=maxw: cur=t
            else: lines.append(cur); cur=w
        lines.append(cur)
    return lines
def block(d,y,text,font,fill,maxw,x=70,gap=10,center=False,W=1080):
    for l in wrap(d,text,font,maxw):
        xx=(W-d.textlength(l,font=font))/2 if center else x
        d.text((xx,y),l,font=font,fill=fill); y+=font.size+gap
    return y
def base(n,total,label,W,H,last=False):
    im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
    for yy in range(H):
        t=yy/H; d.line([(0,yy),(W,yy)],fill=(int(11+6*t),int(31+10*t),int(58+18*t)))
    for k in range(-H,W,48): d.line([(k,0),(k+H,H)],fill=(16,40,72),width=1)
    cx,cy=W-220,H-330
    d.ellipse([cx-110,cy-110,cx+110,cy+110],fill=(22,50,86))
    d.ellipse([cx-70,cy-125,cx+130,cy+80],fill=(15,38,68))
    for r in ([0,0,W,24],[0,H-24,W,H],[0,0,24,H],[W-24,0,W,H]): d.rectangle(r,fill=NAVY)
    d.rectangle([24,24,W-24,H-24],outline=GOLD,width=2)
    d.rectangle([34,34,W-34,H-34],outline=MUTE,width=1)
    d.rectangle([0,0,W,12],fill=GREEN)
    d.text((70,60),'ILMISTA',font=f('b',40),fill=WHITE)
    d.text((70+d.textlength('ILMISTA',font=f('b',40))+14,72),'PPSC MCQs',font=f('b',26),fill=GREEN)
    if total:
        pill=f'{n}/{total}'; pw=d.textlength(pill,font=f('b',28))
        d.rounded_rectangle([W-70-pw-40,56,W-70,106],radius=25,fill=NAVY2)
        d.text((W-70-pw-20,64),pill,font=f('b',28),fill=WHITE)
    d.text((70,128),label.upper(),font=f('b',26),fill=GOLD); d.line([(70,168),(W-70,168)],fill=MUTE,width=1)
    d.rectangle([35,H-115,W-35,H-35],fill=NAVY2); d.line([(70,H-116),(W-70,H-116)],fill=GOLD,width=2)
    d.text((70,H-95),'@ilmistaed',font=f('b',30),fill=WHITE)
    t=('Follow for daily MCQs' if H>1500 else 'Save for revision') if last else 'Swipe →'; ft=f('b',28)
    d.text((W-70-d.textlength(t,font=ft),H-92),t,font=ft,fill=GREEN)
    return im,d
L='ABCD'
def carousel(s):
    W,H=1080,1350; lab=s['label']; Q=s['questions']; assert len(Q)==10
    for q in Q: assert len(q['o'])==4 and 0<=q['a']<4
    im,d=base(1,10,lab,W,H)
    y=300
    tag=s.get('tag','10 PPSC MCQs'); tw=d.textlength(tag,font=f('b',30))
    d.rounded_rectangle([70,y,70+tw+52,y+60],radius=30,fill=GREEN); d.text((96,y+12),tag,font=f('b',30),fill=WHITE)
    y=block(d,y+110,s['title'],f('b',88),WHITE,W-140,gap=6)
    y=block(d,y+30,s.get('hook','Can you get 8/10?'),f('b',62),GOLD,W-140)
    block(d,y+40,'Answers with reasons on slides 8–9.',f('m',36),LIGHT,W-140)
    d.rounded_rectangle([70,H-260,450,H-180],radius=18,outline=GREEN,width=3)
    d.text((100,H-240),'SAVE FOR REVISION',font=f('b',32),fill=GREEN)
    im.save(f'{OUT}/slide01.png')
    for sl in range(5):
        im,d=base(sl+2,10,lab,W,H); y=200
        for k in range(2):
            i=sl*2+k; q=Q[i]
            d.text((70,y),f'Q{i+1}',font=f('b',40),fill=GREEN)
            y=block(d,y+56,q['q'],f('b',44),WHITE,W-140,gap=8)+14
            for j,o in enumerate(q['o']):
                d.rounded_rectangle([70,y,W-70,y+64],radius=14,fill=NAVY2)
                d.ellipse([86,y+10,130,y+54],fill=GREEN)
                fl=f('b',26); d.text((108-d.textlength(L[j],font=fl)/2,y+16),L[j],font=fl,fill=WHITE)
                fo=f('m',38)
                while d.textlength(o,font=fo)>W-70-150-20: fo=f('m',fo.size-2)
                d.text((150,y+10+(38-fo.size)//2),o,font=fo,fill=LIGHT)
                y+=76
            y+=40
        assert y-40<H-130, ('overflow slide',sl+2,y)
        im.save(f'{OUT}/slide{sl+2:02d}.png')
    im,d=base(7,10,lab,W,H)
    y=block(d,380,'Done all 10?',f('b',96),WHITE,W-140)
    y=block(d,y+30,'Note your answers, then swipe for the key.',f('m',40),LIGHT,W-140)
    d.text((70,y+80),'Answers →',font=f('b',88),fill=GOLD)
    im.save(f'{OUT}/slide07.png')
    for sn,rng in ((8,range(0,5)),(9,range(5,10))):
        im,d=base(sn,10,lab,W,H)
        d.text((70,190),'ANSWER KEY',font=f('b',54),fill=GOLD); y=290
        for i in rng:
            q=Q[i]
            d.rounded_rectangle([70,y,W-70,y+170],radius=18,fill=NAVY2)
            d.text((100,y+22),f'Q{i+1}',font=f('b',36),fill=GREEN)
            fa=f('b',38); at=f"{L[q['a']]}) {q['o'][q['a']]}"
            while d.textlength(at,font=fa)>W-140-140: fa=f('b',fa.size-2)
            d.text((190,y+20),at,font=fa,fill=WHITE)
            yy=block(d,y+76,q['why'],f('r',31),LIGHT,W-140-150,x=190,gap=4)
            assert yy<y+170, ('reason too long',i+1)
            y+=190
        im.save(f'{OUT}/slide{sn:02d}.png')
    im,d=base(10,10,lab,W,H,last=True)
    y=block(d,330,'Comment your score out of 10!',f('b',72),WHITE,W-140,gap=8)
    y=block(d,y+50,'Follow @ilmistaed for daily PPSC MCQs',f('b',48),GREEN,W-140,gap=8)
    block(d,y+50,'Free PPSC mock test: link in bio',f('m',40),GOLD,W-140)
    im.save(f'{OUT}/slide10.png')
def reel(s):
    W,H=1080,1920; lab=s['label']; frames=s['frames']; n=len(frames)
    files=[]
    for i,fr in enumerate(frames):
        def draw(d,y0):
            y=y0
            if fr.get('kicker'): y=block(d,y,fr['kicker'],f('b',52),GREEN,W-180,x=90)+24
            y=block(d,y,fr['head'],f('b',fr.get('size',92)),WHITE,W-180,x=90,gap=10)+40
            if fr.get('body'): y=block(d,y,fr['body'],f('m',60),LIGHT,W-180,x=90,gap=16)+24
            if fr.get('note'): y=block(d,y+20,fr['note'],f('b',64),GOLD,W-180,x=90)
            return y
        im,d=base(0,0,lab,W,H,last=True)
        hgt=draw(ImageDraw.Draw(Image.new('RGB',(W,H))),0)
        y0=max(220,int((H-hgt)/2)-60)
        d.rectangle([60,y0-40,66,y0+hgt],fill=GREEN)
        draw(d,y0)
        p=f'{OUT}/frame{i+1:02d}.png'; im.save(p); files.append((p,fr.get('dur',6)))
    lst=f'{OUT}/frames.txt'
    with open(lst,'w') as fh:
        for p,dur in files: fh.write(f"file '{p}'\nduration {dur}\n")
        fh.write(f"file '{files[-1][0]}'\n")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',lst,'-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','medium','-crf','20','-c:a','aac','-b:a','128k','-movflags','+faststart',f'{OUT}/reel.mp4'],check=True)
# glyph guard: every character drawn on a slide must be in the font
import string as _s
_OK=set(_s.printable)|set('•→×÷²³–—°…’‘“”½¼')
_drawn={k:v for k,v in spec.items() if k not in ('caption_hook','hashtags','topic','area','type')}
_bad=sorted(set(c for c in __import__('json').dumps(_drawn,ensure_ascii=False) if c not in _OK))
assert not _bad, f'characters missing from the slide font: {_bad}'
{'carousel':carousel,'reel':reel}[spec['type']](spec)
# caption
tags=' '.join(spec['hashtags']); assert len(spec['hashtags'])==5
if spec['type']=='carousel':
    cap=f"{spec['caption_hook']}\n\nAnswers are on slide 8 👉 Comment your score out of 10!\n\n📌 Topic: {spec['topic']} | PPSC syllabus area: {spec['area']}\n📚 Save this post for your final revision.\n🔔 Follow @ilmistaed for daily PPSC MCQs\n🎯 Free PPSC mock test: link in bio\n\n{tags}\n"
else:
    cap=f"{spec['caption_hook']}\n\n📌 Topic: {spec['topic']} | PPSC syllabus area: {spec['area']}\n💬 Which one was new to you? Tell us in the comments.\n🔔 Follow @ilmistaed for daily PPSC MCQs\n🎯 Free PPSC mock test: link in bio\n\n{tags}\n"
open(f'{OUT}/caption.txt','w').write(cap)
print('ok',OUT)
