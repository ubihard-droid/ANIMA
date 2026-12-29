"""Materiales dibujados para la esquina de Ciudad Vieja."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import random, math
base=Path(__file__).parent
rng=random.Random(45)
def txt(x,y,msg,sz,color):
    d.text((x,y),msg,font=ImageFont.truetype('LiberationSans-Bold.ttf',sz),fill=color,anchor='mm')
def r(x,y,w,h,c):d.rectangle((x,y,x+w-1,y+h-1),fill=c)
ink='#102239'; gold='#FACC15'; pale='#f6e4bc'; stone='#b79a79'
def trim(x,y,w,h):
    for off,c in [(6,'#654f44'),(0,stone),(-3,pale)]:r(x,y+off,w,h,c)
def glass(x,y,w,h,lit):
    r(x-9,y-8,w+18,h+18,'#56453d')
    r(x,y,w,h,'#142836')
    for i in range(2):
        for j in range(3):
            a=x+5+i*(w//2);b=y+5+j*(h//3)
            r(a,b,w//2-9,h//3-9,('#f6b256','#ffc572','#eaa364')[j] if lit else ('#6d8891','#445964','#293946')[j])
            r(a,b,6,h//3-9,'#aa7140' if lit else '#354653')
    trim(x-15,y+h+5,w+30,6)
def iron(x,y,w):
    for i in range(x,x+w,12):
        r(i,y,3,54,ink)
        d.ellipse((i-4,y+8,i+6,y+27),outline=ink,width=2)
    for j in (0,6,36,50):r(x,y+j,w,4,ink)
    trim(x-8,y+54,w+16,7)
for index,wall in enumerate(['#d59868','#84a9aa','#deb97e','#c0785d']):
    im=Image.new('RGB',(1024,1024),wall);d=ImageDraw.Draw(im)
    for i in range(24000):
        x,y=rng.randrange(1024),rng.randrange(1024)
        r(x,y,rng.randint(1,4),rng.randint(1,3),tuple(int(v*rng.uniform(.91,1.02)) for v in im.getpixel((x,y))))
    for y in range(0,1024,39):
        r(0,y,1024,2,'#997658');r(0,y+2,1024,1,pale)
    for x in (0,979):
        for y in range(0,1024,43):r(x,y,45,40,'#e0caab')
    for y in (20,45,356,655,669,985):trim(0,y,1024,10)
    for y in (94,395):
        for x in range(130,960,190):
            glass(x-54,y,108,207,rng.random()<.3)
            for z in [x-73,x+60]:r(z,y-8,13,215,pale)
            trim(x-83,y-15,166,10)
            trim(x-67,y-25,134,6)
            iron(x-78,y+171,156)
            if rng.random()<.55:
                r(x-27,y+147,54,19,'#ae552d')
                for j in range(25):
                    q=x+rng.randint(-32,32);w=y+rng.randint(112,147)
                    d.ellipse((q,w,q+12,w+15),fill=rng.choice(['#375e3e','#557442','#8c953a','#d65544']))
    for x in (82,308,534,760):
        glass(x,723,180,254,index%2==0)
        if index%2:
            for j in range(x,x+180,14):r(j,723,3,254,ink)
        else:
            for j in range(10):r(x-10+j*20,700,20,45,'#7c2930' if j%2 else '#fae1b1')
    r(28,639,302,62,ink);txt(179,668,'SARAND\u00cd' if index==0 else 'CIUDAD VIEJA',35,'white')
    im.save(base/f'fachada{index}.png')
im=Image.new('RGB',(1024,1024),'#bfa782');d=ImageDraw.Draw(im)
for y in range(0,1024,38):r(0,y,1024,3,'#806b58')
for x in (60,524):glass(x,51,432,260,False)
iron(17,237,990)
for x in (80,554):glass(x,603,388,409,True)
for x in (9,492,977):r(x,582,37,442,pale)
for y in (312,574,995):trim(0,y,1024,15)
r(0,333,1024,219,ink);r(0,345,1024,6,gold);r(0,533,1024,6,gold)
txt(154,435,'GT',158,gold);txt(641,435,'inventos',147,'#f8fafc')
r(175,579,674,79,ink);txt(512,617,'MONTEVIDEO',61,'#e9faff')
for x in (460,550):r(x,815,12,76,gold)
im.save(base/'inventos.png')
