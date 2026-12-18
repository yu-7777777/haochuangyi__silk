import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
rate=32000
mix=np.zeros(270*rate)
rng=np.random.default_rng(47)
def add(start,sound):
    i=int(start*rate)
    mix[i:i+len(sound)]+=sound[:len(mix)-i]
def tone(start,note,length,level,attack=.012,soft=False):
    t=np.arange(int(length*rate))/rate
    phase=2*np.pi*440*2**((note-69)/12)*t
    voice=np.sin(phase)+.28*np.sin(2.002*phase)+.11*np.sin(3*phase)
    if soft:
        voice+=.6*np.sin(phase*1.003)
    add(start,level*voice*np.exp(-t*3/length)*np.minimum(t/attack,1)*np.minimum((length-t)*6,1))
bounds=[0,30,65,100,145,180,215,255,270]
scale=[50,52,54,57,59,62,64,66,69,71,74]
for chapter,(a,b) in enumerate(zip(bounds,bounds[1:])):
    beat=[.85,.64,.59,.75,.5,1.1,.625,.8][chapter]
    motif=[[5,3,1,0],[0,2,3,5,4,3,2,1],[2,3,5,6,5,4,3,1],[5,6,8,6,4,3,4,5],[3,5,6,8,9,8,6,5],[5,3,1,0],[0,3,5,6,8,6,5,3],[5,3,2,0]][chapter]
    for bar,start in enumerate(np.arange(a+1,b-2,beat*8)):
        root=[0,4,3,0][bar%4]
        for interval in [0,3]:
            tone(start,scale[root+interval]-12,beat*11,.074,.65,True)
        for j,k in enumerate(motif):
            at=start+j*beat
            if at>b-1: break
            if j==3 and bar%2: continue
            tone(at,scale[k]+(12 if bar%2 else 0),beat*3,.113)
            if chapter in (2,4,6):
                tone(at+.5*beat,scale[(root+j)%5],.7,.06)
                if j%2==0: tone(at,38,.42,.17)
for at in list(np.arange(.2,4,.68))+list(np.arange(31,52,.64))+list(np.arange(123,133,.75))+[266,266.7,267.4,268.1]:
    for d,f in [(0,640),(.12,390)]:
        t=np.arange(4000)/rate
        add(at+d,.13*(np.sin(t*6.28*f)+rng.normal(size=len(t))*.48)*np.exp(-t*48))
for at,length,level in [(4,.22,.55),(23,7,.11),(68,15,.22),(159,10,.12),(181,15,.12),(211,3,.13),(233,12,.12)]:
    t=np.arange(int(length*rate))/rate
    noise=rng.normal(size=len(t))
    env=np.sin(np.pi*t/length)**2
    add(at,level*(sosfilt(butter(2,900,fs=rate,output='sos'),noise)*env if length>1 else noise*np.exp(-t*38)))
for at in (52,59,133,136,201,248,265):
    t=np.arange(12000)/rate
    add(at,.039*np.sin(6.28*(1700*t+790*t*t))*np.sin(np.pi*t/.375)**3)
mix[-rate*3:]*=np.linspace(1,0,rate*3)
stereo=np.stack([mix+.21*np.roll(mix,8200),mix+.23*np.roll(mix,11100)],1)
write('music.wav',rate,(np.tanh(stereo*1.8)*30000).astype('int16'))
