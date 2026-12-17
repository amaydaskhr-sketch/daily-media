"""Usage: python3 -I make.py content.json outdir
content.json: {"title":str,"subtitle":str,"emoji":str,"cta":str,"cta_emoji":str,"cta_note":str,
"slides":[{"heading":str,"emoji":str,"points":[{"emoji":str,"label":str,"text":str}]}]}
4-6 slides, 2-4 points each. Put emoji only in the emoji fields (the Hindi font has none)."""
import sys,json,os,urllib.request
from PIL import Image,ImageDraw,ImageFont,ImageFilter,features
assert features.check('raqm'),'Pillow needs raqm for Hindi'
FONT='/tmp/NotoDeva.ttf'
if not os.path.exists(FONT):
    urllib.request.urlretrieve('https://raw.githubusercontent.com/google/fonts/main/ofl/notosansdevanagari/NotoSansDevanagari%5Bwdth%2Cwght%5D.ttf',FONT)
EMOJI='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
assert os.path.exists(EMOJI),'Noto Color Emoji font missing'
W=(255,255,255);Y=(255,206,64);INK=(12,17,35);G=(188,200,230)
ACCENTS=[(56,189,248),(52,211,153),(251,146,60),(196,140,255),(244,114,182),(250,204,21)]
def F(s,b=700):
    f=ImageFont.truetype(FONT,s,layout_engine=ImageFont.Layout.RAQM);f.set_variation_by_axes([b,100]);return f
def wrap(d,t,s,b,maxw,maxh):
    while True:
        f=F(s,b);lines=[]
        for w in t.split():
            x=(lines[-1]+' '+w) if lines else w
            if lines and d.textlength(x,font=f)<=maxw: lines[-1]=x
            else: lines.append(w)
        if len(lines)*s*1.35<=maxh and all(d.textlength(l,font=f)<=maxw for l in lines): return f,lines,s*1.35
        assert s>24,'text does not fit: '+t
        s-=2
def put(d,t,x,y,s,b,col,maxw,maxh,align='m'):
    f,ls,lh=wrap(d,t,s,b,maxw,maxh)
    for i,l in enumerate(ls): d.text((x,y+(i-(len(ls)-1)/2)*lh),l,font=f,fill=col,anchor=align+'m')
def emoji(im,ch,cx,cy,size):
    f=ImageFont.truetype(EMOJI,109);t=Image.new('RGBA',(160,160),(0,0,0,0))
    ImageDraw.Draw(t).text((80,80),ch,font=f,embedded_color=True,anchor='mm')
    t=t.crop(t.getbbox());k=size/max(t.size);t=t.resize((round(t.width*k),round(t.height*k)),Image.LANCZOS)
    im.paste(t,(int(cx-t.width/2),int(cy-t.height/2)),t)
def base(accent,page,total,footer):
    g=Image.new('RGB',(1,2));g.putpixel((0,0),(24,30,72));g.putpixel((0,1),(8,11,26))
    im=g.resize((1080,1350),Image.BILINEAR)
    glow=Image.new('L',(1080,1350),0);gd=ImageDraw.Draw(glow)
    gd.ellipse([620,-260,1340,460],fill=95);gd.ellipse([-320,900,380,1600],fill=70)
    im.paste(Image.new('RGB',im.size,accent),(0,0),glow.filter(ImageFilter.GaussianBlur(130)))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle([300,44,780,112],34,fill=(255,255,255));put(d,"HINDI COMMONSENSE",540,78,32,800,INK,440,50)
    x=540-(total-1)*17
    for i in range(total):
        r=10 if i==page else 6
        d.ellipse([x+i*34-r,1226-r,x+i*34+r,1226+r],fill=Y if i==page else (110,122,160))
    put(d,footer,540,1290,34,600,G,960,56);return im,d
c=json.load(open(sys.argv[1],encoding='utf-8'));out=sys.argv[2];os.makedirs(out,exist_ok=True)
S=c['slides'];assert 4<=len(S)<=6;total=len(S)+2;n=1
def save(im):
    global n;im.save(f'{out}/{n}.jpg',quality=93);n+=1
im,d=base(ACCENTS[0],0,total,'Swipe करें ›')
d.ellipse([370,170,710,510],fill=(255,255,255));emoji(im,c['emoji'],540,340,210)
put(d,c['title'],540,720,96,900,W,940,380)
d.rounded_rectangle([90,975,990,1135],40,fill=Y);put(d,c['subtitle'],540,1055,44,700,INK,840,130);save(im)
for k,s in enumerate(S):
    a=ACCENTS[k%len(ACCENTS)];im,d=base(a,k+1,total,'Swipe करें ›')
    d.ellipse([60,150,240,330],fill=(255,255,255));emoji(im,s['emoji'],150,240,112)
    d.rounded_rectangle([272,162,472,214],26,fill=a);put(d,f'STEP {k+1}/{len(S)}',372,188,30,800,INK,180,44)
    put(d,s['heading'],272,276,62,900,W,750,108,'l')
    p=s['points'];assert 2<=len(p)<=4;h=min(820//len(p),340);top=365+(820-h*len(p))//2
    for i,x in enumerate(p):
        y=top+i*h;b=y+h-22;d.rounded_rectangle([52,y,1028,b],34,fill=W)
        d.rounded_rectangle([52,y,74,b],11,fill=a);cy=(y+b)/2
        d.ellipse([100,cy-58,216,cy+58],fill=(238,241,250));emoji(im,x['emoji'],158,cy,72)
        put(d,x['label'],244,y+50,32,800,(91,82,170),750,46,'l')
        put(d,x['text'],244,(y+80+b-12)/2,48,700,INK,750,b-y-92,'l')
    save(im)
im,d=base(ACCENTS[1],total-1,total,'Save करें • Share करें • Follow करें')
d.rounded_rectangle([80,190,1000,1150],60,fill=W)
emoji(im,c['cta_emoji'],540,380,220);put(d,c['cta'],540,700,70,900,INK,800,360)
d.rounded_rectangle([130,925,950,1095],36,fill=Y);put(d,c['cta_note'],540,1010,40,800,INK,760,140);save(im)
print(n-1,'slides')
