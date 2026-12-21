"""Render the vector hero composition and encode its square-reveal animation.

Requires Pillow and resvg-py. The supplied AI portrait is embedded as-is in SVG.
"""
from pathlib import Path
import base64
import io
import random
import sys
from PIL import Image
import resvg_py

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
BG='#0d1117'
GLYPHS={
 'H':['10001','10001','10001','11111','10001','10001','10001'],
 'A':['01110','10001','10001','11111','10001','10001','10001'],
 'L':['10000','10000','10000','10000','10000','10000','11111'],
 'I':['11111','00100','00100','00100','00100','00100','11111'],
 'D':['11110','10001','10001','10001','10001','10001','11110'],
}

portrait=base64.b64encode((ASSETS/'portrait.png').read_bytes()).decode()
pixels=[]
for n,char in enumerate('HALID'):
    for row,line in enumerate(GLYPHS[char]):
        for col,bit in enumerate(line):
            if bit=='1': pixels.append((378+n*112+col*18,91+row*18))
rng=random.Random(76)
order=list(range(len(pixels))); rng.shuffle(order)
rank={index:position/len(order) for position,index in enumerate(order)}
tiles=[(x,y) for y in range(24,337,16) for x in range(24,337,16)]
tile_order=list(range(len(tiles))); rng.shuffle(tile_order)
tile_rank={index:position/len(tiles) for position,index in enumerate(tile_order)}

def svg(progress=1):
    out=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="370" viewBox="0 0 1000 370">
<title>Halid Elnehsen — mobil ve masaüstü uygulama geliştirme</title>
<defs><clipPath id="portrait"><rect x="24" y="24" width="312" height="312" rx="8"/></clipPath></defs>
<rect width="1000" height="370" rx="12" fill="{BG}"/>
<rect x=".5" y=".5" width="999" height="369" rx="12" fill="none" stroke="#252b34"/>
<image x="24" y="24" width="312" height="312" clip-path="url(#portrait)" xlink:href="data:image/png;base64,{portrait}"/>
<g font-family="Consolas,DejaVu Sans Mono,monospace">
<text x="378" y="48" fill="#a6afba" font-size="12" letter-spacing="2">HALIT1ELNEHSEN / PROFILE</text>
<text x="378" y="263" fill="#f0f3f6" font-size="32" font-weight="700" letter-spacing="5">ELNEHSEN</text>
<text x="378" y="299" fill="#c4cbd4" font-size="16">Mobil ve masaüstü uygulama geliştirme.</text>
<text x="378" y="329" fill="#a6afba" font-size="13">Flutter · Kotlin · C# / .NET</text>
</g>'''
    for i,(x,y) in enumerate(pixels):
        color='#ff554f' if rank[i]<=progress else '#271b21'
        out+=f'<rect x="{x}" y="{y}" width="15" height="15" rx="2" fill="{color}"/>'
    if progress<1:
        for i,(x,y) in enumerate(tiles):
            if tile_rank[i]>progress: out+=f'<rect x="{x}" y="{y}" width="16" height="16" fill="{BG}"/>'
    for i in range(20):
        out+=f'<rect x="{378+i*29}" y="351" width="23" height="3" rx="1" fill="'+('#ff554f' if i/20<=progress else '#271b21')+'"/>'
    return out+'</svg>'

def raster(progress):
    return resvg_py.svg_to_bytes(svg_string=svg(progress))

if __name__=='__main__':
    (ASSETS/'hero.svg').write_text(svg(),encoding='utf-8')
    (ASSETS/'hero.png').write_bytes(raster(1))
    frames=[]
    progress_values=[1]+[1-i/5 for i in range(1,6)]+[i/24 for i in range(1,25)]
    durations=[3000]+[90]*5+[75]*23+[6500]
    for progress in progress_values:
        frames.append(Image.open(io.BytesIO(raster(progress))).convert('RGB'))
    frames[0].save(ASSETS/'hero.gif',save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=True,disposal=2)
    print(f'Hero: {len(frames)} frames; {(ASSETS/"hero.gif").stat().st_size:,} bytes')
