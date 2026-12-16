# Builds photo pins (1000x1500) from AI lifestyle photos in photo-pins/list.json and adds them to rss/schedule.json.
# Safe to re-run: skips ids already built/scheduled. Run by .github/workflows/photo-pins.yml (needs internet).
import json,os,sys,io,urllib.request
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B='https://ssnpinterest.github.io'
F=lambda n,s:ImageFont.truetype(f'{R}/tools/fonts/{n}',s)
CREAM=(250,245,236); INK=(38,34,30); ORANGE=(214,108,52)
def wrap(d,t,f,w):
    L=[];cur=''
    for x in t.split():
        n=(cur+' '+x).strip()
        if d.textlength(n,font=f)<=w: cur=n
        else: L.append(cur);cur=x
    return L+[cur]
def render(photo,kicker,head):
    W,H=1000,1500; im=photo.convert('RGB'); s=max(W/im.width,H/im.height)
    im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    im=im.crop(((im.width-W)//2,(im.height-H)//2,(im.width-W)//2+W,(im.height-H)//2+H))
    d=ImageDraw.Draw(im); fh=F('InterDisplay-ExtraBold.otf',60)
    lines=wrap(d,head,fh,780)
    while len(lines)>3: fh=F('InterDisplay-ExtraBold.otf',fh.size-4); lines=wrap(d,head,fh,780)
    lh=fh.size*1.12; ch=60+40+len(lines)*lh+44
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle((60,56,940,56+ch),36,fill=90)
    im.paste((0,0,0),(0,0),sh.filter(ImageFilter.GaussianBlur(18)))
    d=ImageDraw.Draw(im); d.rounded_rectangle((60,50,940,50+ch),36,fill=CREAM)
    fk=F('Inter-Bold.otf',28); d.text((500,104),kicker,font=fk,fill=ORANGE,anchor='mm')
    y=140
    for l in lines: d.text((500,y),l,font=fh,fill=INK,anchor='ma'); y+=lh
    fb=F('Inter-Bold.otf',38); t='See my picks  →'; tw=d.textlength(t,font=fb)
    d.rounded_rectangle((500-tw/2-44,1300,500+tw/2+44,1392),46,fill=ORANGE); d.text((500,1346),t,font=fb,fill='white',anchor='mm')
    fs=F('Inter-SemiBold.otf',24); t2='smallspacenest  ·  #affiliate'; w2=d.textlength(t2,font=fs); d.rounded_rectangle((500-w2/2-20,1418,500+w2/2+20,1462),22,fill=CREAM); d.text((500,1440),t2,font=fs,fill=INK,anchor='mm')
    return im
def main():
    L=json.load(open(f'{R}/photo-pins/list.json')); S=json.load(open(f'{R}/rss/schedule.json')); ids={s['id'] for s in S}
    os.makedirs(f'{R}/img/photo',exist_ok=True); n=0
    for p in L:
        out=f'{R}/img/photo/{p["id"]}.png'
        if not os.path.exists(out):
            src=p['src'] if p['src'].startswith('http') else 'file://'+os.path.join(R,p['src'])
            raw=urllib.request.urlopen(urllib.request.Request(src,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read()
            render(Image.open(io.BytesIO(raw)),p['kicker'],p['head']).save(out); n+=1
        if p['id'] not in ids:
            S.append({'date':p['date'],'board':p['board'],'title':p['title'],'desc':p['desc']+' #affiliate I may earn a commission from qualifying purchases.',
                      'link':f'{B}/p/{p["page"]}.html?v=photo','img':f'{B}/img/photo/{p["id"]}.png','id':p['id']})
    json.dump(S,open(f'{R}/rss/schedule.json','w'),indent=1,ensure_ascii=False); print('built',n)
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='test':
    render(Image.open(sys.argv[2]),'FRIDGE RESET','Clear Bins That Make a Small Fridge Feel Twice as Big').save('/tmp/test.png')
elif __name__=='__main__': main()
