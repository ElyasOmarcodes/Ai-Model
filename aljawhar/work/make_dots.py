import numpy as np, json, math
from global_land_mask import globe
X0,X1=200,667          # horizontal span on 1024-wide canvas
LON0,LON1=-168,190
s=(X1-X0)/math.radians(LON1-LON0)
miller=lambda lat: 1.25*math.log(math.tan(math.pi/4+0.4*math.radians(lat)))
YTOP=26; LATTOP=84
def latof(y):
    m=(y-(191.3047))/(-83.3180)
    return math.degrees((math.atan(math.exp(m/1.25))-math.pi/4)/0.4)
P=5.9
dots=[]
y=YTOP
while y<=279:
    lat=latof(y)
    x=X0
    while x<=X1:
        lon=LON0+math.degrees((x-X0)/s)
        if lon>180: lon-=360
        # sample a small neighbourhood so thin land (Japan, Central America) survives
        hit=any(globe.is_land(min(89,max(-89,lat+dy)),((lon+dx+180)%360)-180)
                for dy in (-0.9,0,0.9) for dx in (-0.9,0,0.9))
        if hit and lat>-57: dots.append((round(x,2),round(y,2)))
        x+=P
    y+=P
json.dump({'pitch':P,'r':1.75,'dots':dots},open('work/dots.json','w'))
print(len(dots), 'lat bottom', latof(279))
