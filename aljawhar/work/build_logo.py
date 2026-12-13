import re
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

S=6; X0,Y0=110,430
raw=open('work/arabic.svg').read()
g=re.search(r'<g transform="([^"]+)"[^>]*>(.*?)</g>',raw,re.S)
arabic=f'<g transform="translate({X0},{Y0}) scale({1/S}) {g.group(1)}">{g.group(2)}</g>'

def text_path(txt, x0, x1, base_y, cap_h, weight=700):
    f=TTFont('/home/user/Ai-Model/fonts/google/Montserrat[wght].ttf')
    f=instantiateVariableFont(f,{'wght':weight})
    gs=f.getGlyphSet(); cmap=f.getBestCmap(); hmtx=f['hmtx']
    capH=f['OS/2'].sCapHeight; sc=cap_h/capH
    names=[cmap[ord(c)] for c in txt]
    # bounding ink of each glyph to compute spacing from ink edges
    from fontTools.pens.boundsPen import BoundsPen
    inks=[]
    for n in names:
        bp=BoundsPen(gs); gs[n].draw(bp); inks.append(bp.bounds)
    inkw=sum((b[2]-b[0]) for b in inks)*sc
    gap=((x1-x0)-inkw)/(len(txt)-1)
    d=''; x=x0
    for n,b in zip(names,inks):
        pen=SVGPathPen(gs)
        tp=TransformPen(pen,(sc,0,0,-sc,x-b[0]*sc,base_y))
        gs[n].draw(tp); d+=pen.getCommands()
        x+=(b[2]-b[0])*sc+gap
    return d

latin=text_path('ALJAWHAR',308,539.5,734.5,18.8)
def svg(fill_ar, fill_lat, bg=None, dot='#FBA144'):
    vb=(110,430,1030,370)
    bgr=''
    if bg=='gradient':
        bgr=('<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0A6FE0"/>'
             '<stop offset="1" stop-color="#035ED8"/></linearGradient></defs>'
             f'<rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="url(#g)"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" width="{vb[2]}" height="{vb[3]}">'
            f'{bgr}<g fill="{fill_ar}" id="arabic">{arabic.replace("<g ",chr(60)+"g ",1)}</g>'
            f'<path id="latin" fill="{fill_lat}" d="{latin}"/>'
            f'<circle id="dot" cx="812" cy="749.3" r="32.4" fill="{dot}"/></svg>')
import sys
open('logo/logo-white.svg','w').write(svg('#FFFFFF','#FFFFFF'))
open('logo/logo-blue.svg','w').write(svg('#0B4FB8','#0B4FB8'))
open('logo/logo-on-blue.svg','w').write(svg('#FFFFFF','#FFFFFF',bg='gradient'))

# square social avatar like the original artwork
sq=('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1254 1254" width="1254" height="1254"><defs>'
    '<linearGradient id="bg" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A8CF2"/><stop offset="1" stop-color="#0459D6"/></linearGradient>'
    '<linearGradient id="sh" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".10"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>'
    '</defs><rect width="1254" height="1254" fill="url(#bg)"/>'
    '<path d="M80 0 H760 C860 0 900 60 930 140 L1254 1000 V1254 L1254 1254 L1030 600 C980 420 900 268 760 268 H172 Z" fill="url(#sh)"/>'
    '<path d="M1170 0 H1254 V250 Z" fill="#14A6FF" fill-opacity=".55"/>'
    f'<g fill="#FFFFFF">{arabic}</g><path fill="#FFFFFF" d="{latin}"/>'
    '<circle cx="812" cy="749.3" r="32.4" fill="#FBA144"/></svg>')
open('logo/logo-square.svg','w').write(sq)
