import math,json
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix
V=Vector
R=.032
C=V((0,0,.035))
# Palm +Z, fingers +X, thumb side -Y: anatomical left hand.
FINGERS={
 'index':(-.059,-.025,[.040,.025,.020]),
 'middle':(-.058,-.007,[.044,.028,.021]),
 'ring':(-.061,.010,[.042,.027,.020]),
 'little':(-.066,.027,[.033,.022,.018])}
# Grip poses are solved against the knob sphere, and then baked.
def finger(name,angles):
 x,y,lens=FINGERS[name];p=V((x,y,0));points=[p.copy()]
 for length,angle in zip(lens,angles):
  p=p+V((math.cos(angle)*length,0,math.sin(angle)*length));points.append(p)
 return points
def s(t):return min(1,max(0,t))**2*(3-2*min(1,max(0,t)))
def data(t,angles):
 # Approach, grip at 38%, hold to 50%, open thereafter.
 approach=s(t/.24);grip=s((t-.24)/.14);door=math.radians(33)*s((t-.50)/.50)
 offset=V((-.105*(1-approach),0,0))
 chains={n:[p+offset for p in finger(n,[(1-grip)*a+grip*b for a,b in zip([-.25,-.25,-.15],ang)])] for n,ang in angles.items()}
 # Opposed left thumb: anatomical base on -Y, three segments including metacarpal.
 # Open and closed absolute joint coordinates, fixed lengths via vector interpolation.
 thumb_open=[V((-.113,-.038,-.003)),V((-.087,-.058,.004)),V((-.062,-.069,.008)),V((-.044,-.075,.012))]
 thumb_closed=[V((-.113,-.038,-.003)),V((-.084,-.044,.009)),V((-.057,-.041,.025)),V((-.024,-.033,.035))]
 p=thumb_open[0].copy();q=[p+offset]
 for j in range(3):
  a=thumb_open[j+1]-thumb_open[j];b=thumb_closed[j+1]-thumb_closed[j];d=a.normalized().lerp(b.normalized(),grip).normalized()
  p=p+d*b.length;q.append(p+offset)
 chains['thumb']=q
 return chains,offset,door,grip
