import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD='/usr/share/fonts/opentype/inter/'
def F(n,s): return ImageFont.truetype(FD+n,s)
src, kind, out = sys.argv[1:4]
W,H=1080,1920
bg=Image.open(src).convert('RGB').resize((W,H)).filter(ImageFilter.GaussianBlur(28))
bg=Image.blend(bg, Image.new('RGB',(W,H),(8,14,28)), 0.55)
d=ImageDraw.Draw(bg); AMB=(245,180,60); WH=(245,247,250); SOFT=(170,185,200)
def cline(parts,y,f):
    w=sum(d.textlength(t,font=f) for t,_ in parts); x=(W-w)/2
    for t,c in parts: d.text((x,y),t,font=f,fill=c); x+=d.textlength(t,font=f)
if kind=='hook':
    f=F('InterDisplay-Bold.otf',112)
    cline([('What happens',WH)],700,f); cline([('when you open',WH)],840,f); cline([('a ',WH),('website?',AMB)],980,f)
    cline([('in 15 seconds',SOFT)],1170,F('Inter-SemiBold.otf',52))
else:
    cline([('Made with ',WH),('Dynavids',AMB)],640,F('InterDisplay-Bold.otf',104))
    cline([('One typed topic.',WH)],820,F('Inter-SemiBold.otf',62)); cline([('Research, script, voice and 3D.',SOFT)],910,F('Inter-Medium.otf',52))
    f=F('InterDisplay-Bold.otf',64); t='app.dynavids.com'; tw=d.textlength(t,font=f); pw,ph=tw+120,130; x0=(W-pw)/2; y0=1080
    d.rounded_rectangle((x0,y0,x0+pw,y0+ph),ph/2,fill=AMB); d.text((x0+60,y0+28),t,font=f,fill=(10,14,20))
    cline([('Your first video is free',SOFT)],1260,F('Inter-Medium.otf',48))
bg.save(out)
