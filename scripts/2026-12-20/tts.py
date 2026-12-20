import soundfile as sf, os
from kokoro_onnx import Kokoro
k=Kokoro(os.path.expanduser('~/models/kokoro-v1.0.onnx'),os.path.expanduser('~/models/voices-v1.0.bin'))
L=[("s0","How does Shazam know a song in seconds?",1.15),
   ("s1","It turns the sound into a map of frequencies over time.",1.1),
   ("s2","Then it keeps only the loudest peaks, like stars.",1.1),
   ("s3","Pairs of peaks become a fingerprint, matched against millions of songs.",1.1),
   ("s4","Dynavids turns a topic like this into an explainer video.",1.05)]
for n,t,s in L:
    a,sr=k.create(t,voice="af_heart",speed=s,lang="en-us"); sf.write(n+".wav",a,sr); print(n,round(len(a)/sr,2))
