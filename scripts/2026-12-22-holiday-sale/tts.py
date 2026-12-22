import soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
k=Kokoro('/home/user/voice/kokoro-v1.0.onnx','/home/user/voice/voices-v1.0.bin')
L=[("s1","Get up to fifty percent more video credits, for the same price!",1.08),
("s2","It's the Dinah vids Holiday Sale.",1.03),
("s3a","Type one topic, and Dinah vids makes the whole video.",1.08),
("s3b","Script, voice, and animation.",1.05),
("s4","Pick Lite or Starter, and get thirty percent extra credits.",1.06),
("s5","Pick Pro, Studio or Business, and get fifty percent extra!",1.06),
("s6","It works on monthly and yearly plans, and prices stay the same.",1.06),
("s7","The offer ends on January first.",1.03),
("s8a","So start the new year with more videos.",1.05),
("s8b","Choose your plan at app dot Dinah vids dot com.",1.03)]
tot=0
for n,t,s in L:
    a,sr=k.create(t,voice="af_heart",speed=s,lang="en-us")
    i=np.where(np.abs(a)>0.012)[0]; a=a[max(0,i[0]-240):i[-1]+1200]
    sf.write(n+".wav",a,sr); tot+=len(a)/sr
    e=np.convolve(np.abs(a),np.ones(720)/720,'same'); q=e<0.006
    g=[];st=None
    for j in range(0,len(q),120):
        if q[j] and st is None: st=j
        if not q[j] and st is not None:
            if j-st>0.07*sr: g.append((round(st/sr,2),round(j/sr,2)))
            st=None
    print(n,round(len(a)/sr,2),g)
print(sr,tot)
