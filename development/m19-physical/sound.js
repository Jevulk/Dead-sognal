// Procedural mechanical effects; not music. Browser AudioContext required.
function repairSounds(){
 let context=null,enabled=false;
 function enable(){enabled=!enabled;if(enabled&&typeof window.AudioContext==='function'){context=context||new window.AudioContext();context.resume?.()}return enabled}
 function cue(kind){if(!enabled||!context)return;let now=context.currentTime,dur=kind==='result'?0.14:0.065,n=Math.ceil(context.sampleRate*dur),b=context.createBuffer(1,n,context.sampleRate),a=b.getChannelData(0);
 let seed=37;for(let i=0;i<n;i++){seed=(seed*16807)%2147483647;let t=i/context.sampleRate;let noise=seed/1073741823-1;let click=Math.exp(-t*(kind==='switch'?45:70));a[i]=.16*click*(.65*noise+.35*Math.sin(2*Math.PI*(kind==='seat'?720:245)*t))}
 let src=context.createBufferSource();src.buffer=b;src.connect(context.destination);src.start(now);
 }
 return {enable,cue};
}
