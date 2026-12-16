import sys; sys.path.insert(0,'work')
import pashto_thmanyah as P
f=P.Font('fonts/thmanyahserifdisplay-Bold.otf'); rows=[]; y=300
for yx,rx,ry in [(0.75,0.45,0.6),(0.85,0.5,0.7),(0.7,0.4,0.8),(0.8,0.55,0.55)]:
    P.YEH_X,P.RING_X,P.RING_Y=yx,rx,ry
    d,w=P.text_path(f,"نړېدلي څلي",260,40,y,kashida={2:3,7:3},gaps={1:170})
    rows.append(f'<path d="{d}" fill="#7a0c10"/><text x="1300" y="{y}" font-size="34">{yx} {rx} {ry}</text>'); y+=330
open('/tmp/claude-0/s/768336387775/scratchpad/tt.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1700" height="{y}"><rect width="1700" height="{y}" fill="#fff"/>{"".join(rows)}</svg>')
