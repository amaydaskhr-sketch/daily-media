"""Usage: python3 -I make.py content.json outdir
content.json: {"title":str,"subtitle":str,"slides":[{"heading":str,"points":[{"label":str,"text":str}]}],"cta":str}
4-6 slides, 2-4 points each. No emoji (font has none)."""
import sys,json,os,urllib.request
from PIL import Image,ImageDraw,ImageFont,features
assert features.check('raqm'),'Pillow needs raqm for Hindi'
FONT='/tmp/NotoDeva.ttf'
if not os.path.exists(FONT):
    urllib.request.urlretrieve('https://raw.githubusercontent.com/google/fonts/main/ofl/notosansdevanagari/NotoSansDevanagari%5Bwdth%2Cwght%5D.ttf',FONT)
BG=(11,18,32);CARD=(24,36,60);Y=(255,204,51);W=(255,255,255);G=(160,178,205)
def F(s,b=700):
    f=ImageFont.truetype(FONT,s,layout_engine=ImageFont.Layout.RAQM);f.set_variation_by_axes([b,100]);return f
def wrap(d,t,s,b,maxw,maxh):
    while True:
        f=F(s,b);lines=[]
        for w in t.split():
            x=(lines[-1]+' '+w) if lines else w
            if lines and d.textlength(x,font=f)<=maxw: lines[-1]=x
            else: lines.append(w)
        if (len(lines)*s*1.35<=maxh and all(d.textlength(l,font=f)<=maxw for l in lines)) or s<=24: return f,lines,s*1.35
        s-=2
def put(d,t,x,y,s,b,col,maxw,maxh):
    f,ls,lh=wrap(d,t,s,b,maxw,maxh)
    for i,l in enumerate(ls): d.text((x,y+(i-(len(ls)-1)/2)*lh),l,font=f,fill=col,anchor='mm')
def base(footer):
    im=Image.new('RGB',(1080,1350),BG);d=ImageDraw.Draw(im);d.rectangle([0,0,1080,14],fill=Y)
    put(d,"HINDI COMMONSENSE",540,90,38,800,G,900,60);put(d,footer,540,1280,36,600,G,960,60);return im,d
c=json.load(open(sys.argv[1],encoding='utf-8'));out=sys.argv[2];os.makedirs(out,exist_ok=True);n=1
def save(im):
    global n;im.save(f'{out}/{n}.jpg',quality=93);n+=1
assert 4<=len(c['slides'])<=6
im,d=base('Swipe ›');d.rounded_rectangle([80,300,1000,1000],48,fill=CARD)
put(d,c['title'],540,620,100,900,W,840,520);put(d,c['subtitle'],540,1110,48,600,Y,940,120);save(im)
for s in c['slides']:
    im,d=base('Swipe ›');put(d,s['heading'],540,230,76,900,W,960,190)
    p=s['points'];assert 2<=len(p)<=4;h=840//len(p)
    for i,x in enumerate(p):
        y=360+i*h;d.rounded_rectangle([60,y,1020,y+h-24],28,fill=CARD)
        put(d,x['label'],540,y+50,42,800,Y,900,60);put(d,x['text'],540,y+(h-24+70)/2,56,800,W,900,h-24-100)
    save(im)
im,d=base('Save करें • Share करें');d.rounded_rectangle([80,360,1000,1050],48,fill=CARD)
put(d,c['cta'],540,705,80,900,Y,840,560);save(im);print(n-1,'slides')
