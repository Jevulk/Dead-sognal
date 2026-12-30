"""Original non-musical exterior wash: periodic shaped noise, no sampled music or audio."""
import numpy as np,wave,json
from pathlib import Path
p=Path(__file__).resolve().parent; sr=24000;n=sr*8;rng=np.random.default_rng(2048)
f=np.fft.rfftfreq(n,1/sr);x=np.fft.rfft(rng.normal(size=n))
# Broad low water wash and airy texture, DC removed; no notes or score.
shape=(f/(f+40))*np.exp(-f/3400)/(1+(f/320)**1.15);shape[0]=0
y=np.fft.irfft(x*shape,n);y*=.22/np.max(np.abs(y))
pcm=np.round(y*32767).astype('<i2')
with wave.open(str(p/'water-wind.wav'),'wb') as w:w.setparams((1,2,sr,n,'NONE','not compressed'));w.writeframes(pcm.tobytes())
audit={'seconds':8,'sample_rate':sr,'peak':float(np.max(np.abs(y))),'rms':float(np.sqrt(np.mean(y*y))),'boundary_step':float(abs(y[0]-y[-1])),'max_adjacent_step':float(np.max(np.abs(np.diff(y)))),'source':'deterministic original filtered noise; no music','listening_verified':False}
assert audit['boundary_step']<audit['max_adjacent_step'];(p/'audio-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
