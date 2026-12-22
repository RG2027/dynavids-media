# original synthesized music + narration + effects
import numpy as np, soundfile as sf, subprocess, re
src=open('/home/user/holiday/render.py').read(); g={}
for l in src.splitlines():
    if l.startswith(('TOT','SC =','VO =','FW =')) or 'TOT = 33.0' in l: 
        if 'TOT =' in l: exec('TOT = 33.0',g)
        elif l.startswith('FW'): g['FW']=[float(x) for x in re.findall(r'\((\d+\.\d+), \.',l)]
        else: exec(l,g)
T,SC,VO,FW=g['TOT'],g['SC'],g['VO'],g['FW']; SR=48000; n=int(T*SR); rng=np.random.default_rng(3); t=np.arange(n)/SR
vo=np.zeros(n)
for k,s in VO.items():
    a,sr=sf.read(k+'.wav'); a=np.interp(np.arange(int(len(a)*2))/2,np.arange(len(a)),a); a=a/np.sqrt(np.mean(a[np.abs(a)>.02]**2))*.13; i=int(s*SR); vo[i:i+len(a)]+=a[:n-i]
L=np.zeros(n);Rr=np.zeros(n)
def add(x,at,g=1.,pan=0.):
    i=int(at*SR); 
    if i<0 or i>=n: return
    x=x[:n-i]; L[i:i+len(x)]+=x*g*(1-max(0,pan)); Rr[i:i+len(x)]+=x*g*(1+min(0,pan))
f=lambda m:440*2**((m-69)/12)
def bell(m,d=1.4):
    q=np.arange(int(d*SR))/SR; F=f(m); return (np.sin(2*np.pi*F*q+1.2*np.exp(-q*9)*np.sin(2*np.pi*F*3.01*q))*np.exp(-q*3.4)+.35*np.sin(2*np.pi*F*2.76*q)*np.exp(-q*8)+.2*np.sin(2*np.pi*F*5.4*q)*np.exp(-q*15))*np.minimum(1,q/.002)
def pad(ms,d):
    q=np.arange(int(d*SR))/SR; x=sum(np.sin(2*np.pi*f(m)*q*(1+dd)+m) for m in ms for dd in(-.0016,.0016)); return x*np.minimum(1,q/.25)*np.minimum(1,(d-q)/.3)/len(ms)/2
def noise(d,lo,hi):
    k=int(d*SR); X=np.fft.rfft(rng.standard_normal(k)); fr=np.fft.rfftfreq(k,1/SR); X[(fr<lo)|(fr>hi)]=0; x=np.fft.irfft(X,k); return x/np.abs(x).max()
bpm=118; b=60/bpm; t0=.38; bar=4*b
ch=[(60,64,67),(57,60,64),(65,69,72),(55,59,62)]           # C Am F G
mel=[[79,None,76,79,84,None,83,None],[81,None,76,None,72,76,81,None],[77,81,84,None,81,None,77,None],[79,None,83,86,83,None,79,None],
     [84,None,79,84,88,None,86,84],[81,84,None,81,76,None,None,76],[77,None,81,None,84,86,None,84],[83,None,86,None,79,None,None,None]]
nb=int((T-t0)/bar)+1
for i in range(nb):
    s=t0+i*bar; c=ch[i%4]; last=s+bar>T-1.2
    add(pad([c[0]-12,*c],bar+.3),s,.10)
    q=np.arange(int(.5*SR))/SR
    for h in (0,2): add(np.sin(2*np.pi*f(c[0]-24)*q)*np.exp(-q*5)*np.minimum(1,q/.005),s+h*b,.22)
    for j in range(8):
        m=mel[i%8][j]
        if m: add(bell(m),s+j*b/2,.085,.35*np.sin(i*3+j))
        add(noise(.09,5500,15000)*np.exp(-np.arange(int(.09*SR))/SR*42),s+j*b/2,.040 if j%2 else .065,.2)
    kq=np.arange(int(.22*SR))/SR; kick=np.sin(2*np.pi*(48*kq+5*(1-np.exp(-kq/.03))))*np.exp(-kq*15)
    for h in range(4): add(kick,s+h*b,.24 if i else .3)
    for h in (1,3): add(noise(.13,1200,7000)*np.exp(-np.arange(int(.13*SR))/SR*28),s+h*b,.055)
bed=np.stack([L,Rr]); L=np.zeros(n);Rr=np.zeros(n)
def whoosh(at,g=.10,d=.4):
    k=int(d*SR); e=np.concatenate([np.linspace(0,1,int(k*.75))**2,np.linspace(1,0,k-int(k*.75))]); add(noise(d,400,5000)*e,at-d*.75,g)
def chime(at,g=.10,ms=(84,88,91,96)):
    for i,m in enumerate(ms): add(bell(m,1.6),at+i*.055,g,(-.4,.4,-.2,.2)[i%4])
def boom(at,g):
    q=np.arange(int(.9*SR))/SR; add(np.sin(2*np.pi*(52*q+3*(1-np.exp(-q/.05))))*np.exp(-q*5),at,g); add(noise(.9,700,6000)*np.exp(-q*6),at+.02,g*.22)
add(noise(.36,2000,9000)*np.linspace(0,1,int(.36*SR))**1.5*(.5+.5*np.sign(np.sin(2*np.pi*18*np.arange(int(.36*SR))/SR))),.0,.05); boom(.38,.5); chime(.40,.13); chime(VO['s1']+2.27,.06,(91,96))
for s in SC[1:8]: whoosh(s)
chime(4.0,.08,(79,84,88,91)); 
for u in (0,.39,.95): add(bell(88+int(u*8),.7),VO['s3b']+u,.08)
chime(VO['s4']+1.8,.10); chime(VO['s5']+2.05,.12,(86,90,93,98)); boom(VO['s5']+2.05,.25); chime(VO['s6']+2.2,.07,(84,91))
for i in range(3): add(noise(.12,1500,9000)*np.exp(-np.arange(int(.12*SR))/SR*30),SC[6]+.30+.3*i+.2,.10)
chime(SC[6]+1.2,.09)
for s in FW: boom(s,.13)
chime(VO['s8b']+.02,.07,(84,88))
fx=np.stack([L,Rr])
e=np.convolve(np.abs(vo),np.ones(9600)/9600,'same'); duck=1-.62*np.clip(e/.03,0,1)
end=np.ones(n); k=int(1.1*SR); end[-k:]=np.linspace(1,0,k)**1.3
m=(bed*.95*duck+fx*(1-.35*np.clip(e/.03,0,1)))*end+vo; m=np.tanh(m*1.0); sf.write('pre.wav',m.T/np.abs(m).max()*.9,SR)
vb=20*np.log10(np.sqrt(np.mean(vo[e>.02]**2))/np.sqrt(np.mean(((bed*duck)[0][e>.02])**2))); print('voice over music dB',round(vb,1))
j=subprocess.run(['ffmpeg','-hide_banner','-i','pre.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; d=dict(re.findall(r'"(\w+)" : "([^"]+)"',j))
subprocess.run(['ffmpeg','-v','error','-y','-i','pre.wav','-af',f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true",'-ar','48000','mix.wav'])
