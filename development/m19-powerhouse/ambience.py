"""Original non-musical procedural machinery room tone, no external audio. Loop-ready technical draft."""
from pathlib import Path
import json, wave, numpy as np
p=Path(__file__).parent;sr=24000;duration=8;n=sr*duration;t=np.arange(n)/sr;rng=np.random.default_rng(19)
freq=np.fft.rfftfreq(n,1/sr)
def noise(low,high):
 raw=rng.standard_normal(n);f=np.fft.rfft(raw)
 mask=(1-np.exp(-(freq/max(low,1))**4))*np.exp(-(freq/high)**4);y=np.fft.irfft(f*mask,n)
 return y/max(np.std(y),1e-9)
low=noise(25,170);air=noise(140,1100);room=noise(700,3000)
rumble=.042*low+.015*air+.004*room
# Distinct low mechanical tones, constant unpitched texture rather than music; all periods wrap exactly.
v=rumble+.016*np.sin(2*np.pi*47.0*t)+.009*np.sin(2*np.pi*94.0*t+.3)
v*=.94+.06*np.sin(2*np.pi*.375*t)
v*=.25/max(abs(v));pcm=np.round(v*32767).astype('<i2')
with wave.open(str(p/'powerhouse-roomtone.wav'),'wb') as w:
 w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(pcm.tobytes())
z=float(np.abs(v[-1]-v[0]));rms=float(np.sqrt(np.mean(v*v)));assert abs(v).max()<=.250001 and z<.12
(p/'audio-audit.json').write_text(json.dumps({'status':'original non-musical draft, listening acceptance pending','sample_rate':sr,'duration_seconds':duration,'peak_dBFS':float(20*np.log10(max(abs(v)))),'rms_dBFS':float(20*np.log10(rms)),'loop_boundary_step':z,'channels':1},indent=2)+'\n')
