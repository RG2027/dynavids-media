import soundfile as sf, os
from kokoro_onnx import Kokoro
k=Kokoro(os.path.expanduser('~/models/kokoro-v1.0.onnx'),os.path.expanduser('~/models/voices-v1.0.bin'))
L=[("n0","Remember Sofia and Pixel? Episode two is here!",1.2),
   ("n1","Dynavids remembers every past episode, keeps the same cast, and lip-syncs every line.",1.15),
   ("n2","What should happen in episode three? Tell us in the comments.",1.1)]
for n,t,s in L:
    a,sr=k.create(t,voice="af_heart",speed=s,lang="en-us"); sf.write(n+".wav",a,sr); print(n,round(len(a)/sr,2))
