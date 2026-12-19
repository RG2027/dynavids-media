import soundfile as sf, os
from kokoro_onnx import Kokoro
k=Kokoro(os.path.expanduser('~/models/kokoro-v1.0.onnx'),os.path.expanduser('~/models/voices-v1.0.bin'))
L=[("s0","What happens when you open a website?",1.15),("s1","A user request first hits the load balancer.",1.1),("s2","The load balancer sends it to one of the servers.",1.1),("s3","The server reads data from the database, through a Redis cache.",1.1),("s4","Made with Dynavids, from one typed topic.",1.05)]
for n,t,s in L:
    a,sr=k.create(t,voice="af_heart",speed=s,lang="en-us"); sf.write(n+".wav",a,sr); print(n,round(len(a)/sr,2))
