"""Cuts, layers and levels the CC0 recordings into ../sounds.mp3 and prints the cue table for index.html.
Usage: python3 build_sounds.py <folder with the downloaded source recordings>. Needs numpy and ffmpeg. Sources: CREDITS.md"""
import subprocess,sys,os,glob,json,numpy as np
D=sys.argv[1];SR=44100;rng=np.random.default_rng(1917)
def load(p):
    f=sorted(glob.glob(os.path.join(D,p)));assert f,p
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',f[0],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
    return x/(abs(x).max()+1e-9)
K=lambda n:load('game-sound*/package/public/sounds/'+n+'.mp3')
def filt(x,lo=0,hi=20000):
    n=len(x)*2;S=np.fft.rfft(x,n);f=np.fft.rfftfreq(n,1/SR);m=1/np.sqrt(1+(f/hi)**8)
    if lo:m*=1/np.sqrt(1+(lo/np.maximum(f,1e-6))**8)
    return np.fft.irfft(S*m,n)[:len(x)]
def pitch(x,r):n=int(len(x)/r);return np.interp(np.arange(n)*r,np.arange(len(x)),x)
def cut(x,a,d,fi=.002,fo=.08):
    y=x[int(max(0,a)*SR):int((max(0,a)+d)*SR)].copy();i,o=max(1,int(fi*SR)),min(len(y),int(fo*SR));y[:i]*=np.linspace(0,1,i);y[-o:]*=np.linspace(1,0,o)**2;return y
def onset(x,thr=.12):
    # start of the first sound, a hair before it
    return max(0,np.argmax(abs(x)>thr*abs(x).max())/SR-.003)
def trim(x,d,fo=.08):return cut(x,onset(x),d,fo=fo)
def shots(x,thr=.45,gap=1.2):
    out=[];i=0;t=thr*abs(x).max();a=abs(x)
    while i<len(x):
        h=np.argmax(a[i:]>t)
        if a[i+h]<=t:break
        out.append((i+h)/SR-.003);i+=h+int(gap*SR)
    return out
def mix(*L):
    n=max(int(o*SR)+len(x) for x,g,o in L);y=np.zeros(n)
    for x,g,o in L:i=int(o*SR);y[i:i+len(x)]+=x*g
    return y
def ir(d,hi,slaps):
    n=int(d*SR);t=np.arange(n)/SR;y=filt(rng.standard_normal(n)*np.exp(-t*6.9/d),150,hi)*np.minimum(1,t/.03);y/=np.sqrt((y**2).sum())
    for at,g in slaps:y[int(at*SR)]+=g
    return y
OPEN=ir(1.3,1700,[(.11,.35),(.23,.22),(.41,.14)])
def echo(x,wet,d=1.):
    n=len(x)+len(OPEN);w=np.fft.irfft(np.fft.rfft(x,2*n)*np.fft.rfft(OPEN,2*n))[:n];y=w*wet;y[:len(x)]+=x;return cut(y,0,d,fi=.0005,fo=d*.45)
def level(x,db):
    # match the loudest 60 ms, then round off peaks
    x=x-x.mean();w=int(.06*SR);e=np.sqrt(np.convolve(x*x,np.ones(w)/w,'same').max());y=x*10**(db/20)/(e+1e-9);return np.tanh(y*.95)/.95*.97
def loop(x,a,d,xf=.4):
    n,f=int(d*SR),int(xf*SR);y=x[int(a*SR):int(a*SR)+n+f].copy();assert len(y)==n+f;k=np.linspace(0,1,f);y[:f]=y[:f]*np.sqrt(k)+y[n:]*np.sqrt(1-k);return y[:n]
F=lambda n:load(f'*/the_free_fir*__{n}P.wav')
C={};LOOPS=set()
thump=filt(cut(load('c2/muffled_dist*'),0,.5,fo=.35),25,120)
kick=lambda r,d:cut(pitch(thump,r),0,d,fo=d*.7)
def gun(src,i,d,wet,low,p=1.,hi=16000,db=-9):
    x=F(src);s=shots(x);y=filt(pitch(cut(x,s[i%len(s)],min(d,.5)*p,fi=.0005,fo=.2),p),40,hi);return level(echo(mix((y,1,0),(kick(1.6,.22),low,0)),wet,d),db)
def own(i,p,q):
    # the player's rifle: a close .30-06 crack over a heavier, lower body and a chest thump, dry and short so half-second shots stay separate
    x,z=F('W_29'),F('I_22');s,t=shots(x),shots(z)
    crack=filt(pitch(cut(x,s[i%len(s)],.4*p,fi=.0005,fo=.25),p),60,13000);body=filt(pitch(cut(z,t[i%len(t)],.4*q,fi=.0005,fo=.25),q),45,1800)
    y=mix((crack/abs(crack).max(),.8,0),(body/abs(body).max(),.8,0),(kick(1.5,.2),.4,0),(filt(crack/abs(crack).max(),1100,9000),.9,0));y+=.3*filt(np.tanh(5*y),150,900)*np.exp(-np.arange(len(y))/SR/.09)
    return level(echo(y,.16,.55),-8)
C['rifle']=[own(0,.88,.72),own(1,.85,.7),own(2,.9,.74),own(3,.86,.69)]
C['ally']=[gun('E_25',0,.8,.4,.25,db=-11),gun('E_25',1,.8,.4,.25,.95,db=-11),gun('M_21',1,.8,.4,.25,db=-11),gun('E_18',0,.8,.4,.25,1.04,db=-11),gun('M_21',3,.8,.4,.25,.96,db=-11)]
C['foe']=[gun('M_26',i,.8,.8,.3,p,2600,-12) for i,p in ((0,.9),(1,.86),(2,.92),(0,.82))]
C['mg']=[gun('C_28',i,.32,.22,.45,p,9000,-11) for i,p in ((0,.86),(1,.84),(2,.87),(3,.85))]
C['foemg']=[gun('C_28',i,.34,.45,.4,p,2400,-12) for i,p in ((0,.74),(1,.72),(2,.75))]
C['shotgun']=[gun('K_22',0,1.1,.5,.7,.92),gun('K_22',1,1.1,.5,.7,.9)]
a,b=load('c2/gun_reload_s__clipload1.wav'),load('c2/gun_reload_s__clipload2.wav')
C['bolt']=[level(mix((trim(b,.1)*1.,.7,0),(trim(a,.12),.8,.09),(trim(b,.1),.6,.27),(trim(pitch(a,.9),.13),1,.36)),-16),level(mix((trim(pitch(b,.93),.1),.7,0),(trim(a,.12),.8,.1),(trim(pitch(b,1.05),.1),.6,.3),(trim(pitch(a,.85),.13),1,.4)),-16)]
C['pump']=[level(trim(load('c2/gun_reload_s__shotguncock*'),.4),-15)]
rock=[load('c2/75_cc0*rock_breaking_0%d.ogg'%i) for i in (1,2,3)];cave=filt(load('c2/cave_in*'),80,2500)
def boom(x,i,d,p=1.,db=-6):
    y=pitch(trim(x,d*p,fo=d*.4),p);return level(echo(mix((filt(y,28,7000),1,0),(kick(.8,.6),.9,0),(cut(cave,.4+i*.6,.9,fi=.15,fo=.6),.16,.22),(pitch(trim(rock[i%3],.8),.7),.12,.3)),.35,d),db)
ch,e1,e8=load('c2/chunky*'),load('c2/explosions_4__explosion1_0.ogg'),load('c2/explosion_8*');hit=load('cand/battle_at_sea__cannon_hit_1.ogg')
C['boom']=[boom(ch,0,2.1),boom(e1,1,2.),boom(e8,2,1.7,.75),boom(hit,3,2.2,.95)]
C['bigboom']=[boom(mix((ch,1,0),(load('c2/tiny_naval*Metal.wav'),.7,.02),(e8,.6,.18)),1,2.8,.85,-4.5)]
far1,far2=load('c2/explosion_so*'),load('c2/basic_sound*distant*')
C['far']=[level(filt(x,28,h),-13) for x,h in ((cut(far1,0,2.6,fi=.02,fo=1.2),500),(cut(far2,.05,2.3,fi=.02,fo=1.),450),(cut(echo(load('c2/muffled_dist*')[:SR*2],.9,2.6),0,2.6,fo=1.4),420))]
cf=load('c2/cannon_fire*')
C['cannon']=[level(echo(mix((trim(load('cand/25_cc0*cannon_0%d.ogg'%n),.8),.7,0),(pitch(trim(cf,1.),p),1,0)),.6,1.6),-6) for n,p in ((1,1.15),(4,1.05))]
C['mortar']=[level(echo(mix((filt(pitch(trim(load('cand/25_cc0*cannon_02.ogg'),.5),p),60,900),1,0),(kick(1.3,.3),.6,0)),.35,.8),-10) for p in (.72,.66)]
def fall(d,f0,f1):
    # an incoming shell: a falling, breathy whistle that swells
    t=np.arange(int(d*SR))/SR;k=t/d;f=f0*(f1/f0)**(k**1.4);ph=2*np.pi*np.cumsum(f*(1+.006*np.sin(2*np.pi*27*t)))/SR
    air=filt(rng.standard_normal(len(t)),500,3200);y=(np.sin(ph)*.5+np.sin(2.01*ph)*.12)*(1+.5*filt(rng.standard_normal(len(t)),0,40)*3)+air*.35;return cut(y*(.08+k**1.7),0,d,fi=.15,fo=.04)
C['fall']=[level(fall(1.5,2300,620),-15),level(fall(1.5,1900,520),-15)]
def whiz(d,f0,f1,at):
    t=np.arange(int(d*SR))/SR;n=filt(rng.standard_normal(len(t)),900,7000);f=f0+(f1-f0)/(1+np.exp(-(t-at)*70));return n*.6*np.exp(-((t-at)/.035)**2)+np.sin(2*np.pi*np.cumsum(f)/SR)*.25*np.exp(-((t-at)/.05)**2)
C['whiz']=[level(whiz(.26,a_,b_,.09),-15) for a_,b_ in ((3400,1500),(2900,1200),(4100,1900),(3100,1700))]
def whistle(d,lo,hi,seed):
    # a brass officer's whistle: two close notes, a fast flutter and breath
    t=np.arange(int(d*SR))/SR;env=np.minimum(1,t/.035)*(1+.12*np.sin(2*np.pi*5.5*t));bend=1-.05*np.exp(-t/.05)-.03*np.clip((t-d+.12)/.12,0,1);fl=1+.012*np.sin(2*np.pi*31*t)
    y=sum(g*np.sin(2*np.pi*np.cumsum(f*bend*fl)/SR+seed) for f,g in ((lo,1),(hi,.8),(lo*2,.18),(hi*2,.12)));y*=1+.35*np.sin(2*np.pi*31*t+.6);return cut((y+filt(rng.standard_normal(len(t)),1800,6000)*.35)*env,0,d,fi=.01,fo=.07)
C['whistle']=[level(echo(mix((whistle(.34,2060,2270,0),.8,0),(whistle(1.15,2080,2300,1),1,.44)),.55,2.5),-13)]
C['foewhistle']=[level(filt(echo(whistle(1.2,1760,1930,2),1.6,2.4),300,2200),-20)]
g=load('cand/grunts*');v=lambda n:load(f'cand/voice_clip*__{n}.wav')
C['pain']=[level(filt(x,110,5200),-15) for x in (trim(v('hurt0'),.45),trim(v('hurt3'),.35),trim(v('hurt4'),.4),cut(g,6.96,.4),cut(g,29.84,.45),cut(g,44.94,.4))]
C['death']=[level(filt(x,110,4200),-16) for x in (cut(g,14.46,1.4),cut(g,27.6,.75),cut(g,31.54,.95),cut(g,47.4,1.3),trim(load('cand/zombie*humanDeath1*'),.6),trim(load('cand/zombie*humanDeath2*'),.7))]
cr=load('cand/crowd_shouting*')
C['cheer']=[level(echo(mix((load('cand/cheers_0*'),1,0),(cut(cr,20,2.2,fi=.4,fo=1.),.5,.1)),.4,2.7),-14)]
C['charge']=[level(filt(echo(cut(cr,19.6,2.4,fi=.35,fo=1.1),.8,2.8),200,2600),-17)]
co=load('c2/old_man*');C['cough']=[level(cut(co,0,.75),-18),level(cut(co,2.4,.8),-18)]
C['hit']=[level(x,-14) for x in (trim(load('c2/impact__qubodupImpactMeat01*'),.3),trim(load('c2/impact__qubodupImpactMeat02*'),.3),trim(K('impact-sounds/impactPunch_medium_000'),.3),trim(K('impact-sounds/impactPunch_medium_002'),.3))]
sw=load('c2/rpg_sound_pa__swing.wav')
C['melee']=[level(mix((trim(sw,.16),.35,0),(trim(K('impact-sounds/impactPunch_heavy_00%d'%i),.35),1,.05)),-11) for i in (0,1,3)]
C['dirt']=[level(filt(trim(load('mud/mud_%s.ogg'%n),.3),60,3500),-17) for n in ('11','18','03','08')]
C['metal']=[level(mix((trim(K('impact-sounds/impactMetal_heavy_00%d'%i),.3),1,0),(trim(K('opengameart/clang-4'),.2),.15,0)),-15) for i in (0,1,3)]
C['bag']=[level(filt(trim(K('impact-sounds/impactPunch_heavy_004'),.25)+0,60,1800),-17),level(filt(trim(load('c2/impact__qubodupImpactStone*'),.2),60,1500),-17)]
wb=[load('c2/75_cc0*wood_breaking_0%d.ogg'%i) for i in (3,4)]
C['wreck']=[level(mix((trim(wb[i],.45),.8,0),(trim(K('impact-sounds/impactWood_heavy_00%d'%i),.3),1,.02),(cut(cave,1+i,1.,fi=.05,fo=.7),.45,.05),(kick(1.1,.4),.6,0)),-9) for i in (0,1)]
C['hammer']=[level(trim(x,.3),-16) for x in (K('opengameart/hammer-1'),K('opengameart/hammer-2'),load('c2/impact__qubodupImpactWood*'))]
C['crate']=[level(trim(K('impact-sounds/impactWood_medium_00%d'%i),.3),-15) for i in (0,3)]
C['drop']=[level(mix((trim(K('impact-sounds/impactWood_heavy_001'),.3),1,0),(trim(K('impact-sounds/impactWood_medium_002'),.3),.7,.11),(kick(1.5,.2),.4,0)),-13)]
C['step']=[level(filt(trim(load('mud/mud_%s.ogg'%n),.26),90,4200),-23) for n in ('05','10','12','13','20')]
C['board']=[level(trim(K('impact-sounds/footstep_wood_00%d'%i),.22),-23) for i in (0,1,2,4)]
C['click']=[level(trim(K('impact-sounds/impactWood_light_001'),.15),-19)]
C['kit']=[level(mix((trim(K('rpg-audio/cloth1'),.35),1,0),(trim(K('rpg-audio/metalLatch'),.3),.4,.12)),-17)]
C['pin']=[level(mix((trim(K('rpg-audio/metalClick'),.2),1,0),(trim(sw,.2),.5,.12)),-17)]
C['hiss']=[level(filt(np.concatenate([cut(K('opengameart/hiss-%d'%i),0,.8,fi=.05,fo=.5)]),300,5000),-20) for i in (1,3)]
gg=K('opengameart/clang-2');C['gong']=[level(echo(mix(*[(pitch(trim(gg,.8,fo=.6),1.3+.03*(i%2)),1-.05*i,i*.19) for i in range(7)]),.3,2.3),-16)]
C['dog']=[level(trim(K('opengameart/dog-%d'%i),.28),-14) for i in (1,3)]
C['heart']=[level(filt(trim(load('c2/heartbeat_si*'),.9,fo=.3),25,160),-13)]
ra=K('opengameart/rain-2');C['rain']=[level(filt(loop(ra,.5,7.),150,6000),-22)]
C['wind']=[level(filt(cut(K('opengameart/wind-1'),0,5.8,fi=.6,fo=2.),60,900),-20)]
en=load('cand/enginemechanic__loop*');en=np.tile(en,3);C['tank']=[level(filt(mix((loop(pitch(en,.78),0,3.2,.3),1,0),*[(trim(K('impact-sounds/impactMetal_heavy_00%d'%(i%4)),.12),.13,.05+i*.4) for i in range(8)]),30,2500)[:int(3.2*SR)],-15)]
C['truck']=[level(filt(loop(load('cand/engine_sounds2__engine_sound.mp3'),2,3.4),35,1800),-17)]
C['fire']=[level(filt(loop(load('cand/misc_sfx_pack__Flame.ogg'),.2,2.6),60,5000),-14)]
# phone speakers lose everything under about 200 Hz, so deep sounds get overtones the ear reads as bass
for k,g_ in dict(tank=.5,truck=.3,heart=.8,melee=.4,drop=.35,crate=.25,board=.3,far=.35,cannon=.3,boom=.2,bigboom=.25,mortar=.3).items():
    C[k]=[level(y+g_*filt(np.tanh(7*y),220,1500),20*np.log10(np.sqrt(np.convolve(y*y,np.ones(2646)/2646,'same').max()))) for y in C[k]]
LOOPS={'rain','tank','truck','fire'}
# one file: a click at 0.1 s lets the game measure any decoder delay, then the cues with gaps between
out=[np.zeros(int(.1*SR)),np.array([.9,-.9]*4),np.zeros(int(.4*SR))];pos=sum(map(len,out));cues={}
for k,L in C.items():
    cues[k]=[]
    for y in L:
        y=y/max(1,abs(y).max()/.97)
        if k in LOOPS:   # repeat the edges so the join survives compression
            p=int(.08*SR);y2=np.concatenate([y[-p:],y,y[:p]]);cues[k].append([round((pos+p)/SR,4),round(len(y)/SR,4)]);y=y2
        else:cues[k].append([round(pos/SR,4),round(len(y)/SR,3)])
        z=np.zeros(int(.06*SR));out+=[y,z];pos+=len(y)+len(z)
x=np.concatenate(out).astype(np.float32);here=os.path.dirname(os.path.abspath(__file__))
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libmp3lame','-b:a','96k',here+'/../sounds.mp3'],input=x.tobytes(),check=True)
json.dump({'cues':cues,'loops':sorted(LOOPS)},open(here+'/cues.json','w'),separators=(',',':'))
print(len(C),'sounds',sum(map(len,C.values())),'variations',round(len(x)/SR,1),'s',os.path.getsize(here+'/../sounds.mp3')//1024,'KB')
# put the cue table into the game
h=here+'/../index.html';t=open(h).read();a=t.index('/*cues*/')+8;b=t.index('/*end*/')
open(h,'w').write(t[:a]+json.dumps(cues,separators=(',',':'))+t[b:])
