import sys; sys.path.insert(0,'work')
from pashto_thmanyah import Font, text_path
rows=[]; y=230
for w in ["Light","Regular","Bold","Black"]:
    f=Font(f'fonts/thmanyahserifdisplay-{w}.otf')
    for k in (0,3):
        kd={2:k,7:k} if k else None
        d,wd=text_path(f,"نړېدلي څلي",190,40,y,kashida=kd)
        rows.append(f'<path d="{d}" fill="#7a0c10"/><text x="1500" y="{y}" font-size="30" font-family="monospace">{w} k={k} w={wd:.0f}</text>'); y+=250
open('/tmp/claude-0/s/768336387775/scratchpad/tt.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="{y}" viewBox="0 0 1800 {y}"><rect width="1800" height="{y}" fill="#fff"/>{"".join(rows)}</svg>')
