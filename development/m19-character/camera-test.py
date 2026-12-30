from camera_policy import *
# Exercise the actual boom solver through the powerhouse and near the south machinery.
normal=camera((-20,-17),(1,0));assert normal['valid'] and not normal['obstructed']
# I2-facing camera crosses the known gap; a camera aimed back into side wall retracts.
blocked=camera((-23.9,-20),(1,0));assert blocked['valid'] and blocked['obstructed']
near_machine=camera((-19,-27.1),(0,1));assert near_machine['valid'] and near_machine['obstructed']
for k in range(101):
 pos=(-23.45+4.16*k/100,-17)
 assert clear(*pos,g['player']['radius'])
 assert camera(pos,(1,0))['valid']
print('105 camera and movement positions passed')
