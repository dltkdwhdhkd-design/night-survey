import json; from PIL import Image,ImageDraw,ImageFont
M=json.load(open('map.json')); S=46; W_=int(41.2*S); H_=int(10.2*S); I=Image.new('RGB',(W_,H_*2+20),(20,20,24)); d=ImageDraw.Draw(I); F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',15,index=1)
for f in(0,1):
    oy=f*(H_+20); P=lambda x,z:((z+20.6)*S,oy+(x+1.8)*S)
    for r in M['rooms']:
        if r['f']==f: d.rectangle((*P(r['x0'],r['z0']),*P(r['x1'],r['z1'])),fill=(52,50,44) if not r['st'] else (44,56,60)); d.text(P(r['x1']-.6,r['z0']+.3),r['name'],font=F,fill=(200,190,150))
    for c in M['cols'][f]: d.rectangle((*P(c[0],max(c[1],-20.5)),*P(min(c[2],8.2),min(c[3],20.5))),fill=(150,70,60) if c[4]>1.5 else (120,100,60),outline=(210,140,120))
    for o in M['doors']:
        if o['f']==f: d.rectangle((*P(1.36,o['z']-.46),*P(1.5,o['z']+.46)),fill=(90,170,90))
    for k,cc in(('sw',(255,230,60)),('hide',(80,200,255)),('tap',(60,90,255)),('brk',(255,120,0)),('curse',(255,60,255)),('throw',(200,200,200))):
        for o in M[k]:
            if o['f']==f: x,y=P(o['x'],o['z']); d.ellipse((x-5,y-5,x+5,y+5),fill=cc)
I.save('/tmp/q.png')
