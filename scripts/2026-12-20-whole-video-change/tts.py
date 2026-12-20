import soundfile as sf, os
from kokoro_onnx import Kokoro
k=Kokoro(os.path.expanduser('~/models/kokoro-v1.0.onnx'),os.path.expanduser('~/models/voices-v1.0.bin'))
L=[("n0","Finished your video, then spotted one wrong word everywhere?",1.2),
   ("n1","New in Dynavids: change the whole video at once. Replace a word, or describe the change.",1.15),
   ("n2","Only the scenes that change are re-voiced and re-animated. Then it renders again.",1.15),
   ("n3","Fix it once, everywhere.",1.1)]
for n,t,s in L:
    a,sr=k.create(t,voice="af_heart",speed=s,lang="en-us"); sf.write(n+".wav",a,sr); print(n,round(len(a)/sr,2))
