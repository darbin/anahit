"""Original short score for the ten shots of the portrait film.

One 3.8-second measure per shot. All instruments and the room response
are synthesized locally. Output is stereo PCM for the final AAC encode.
"""
import sys
import wave
import numpy as np

rate=48000
beat=.95
pi=np.pi
rng=np.random.default_rng(146)
total=38*rate
dry=np.zeros((2,total))
send=np.zeros_like(dry)
def clock(length):
    return np.arange(round(length*rate))/rate

def pitch(note):
    return 440*2**((note-69)/12)

def fade(x):
    return .5-.5*np.cos(pi*np.clip(x,0,1))

def mix(at,signal,pan,space):
    start=round(at*beat*rate)
    stop=min(start+len(signal),total)
    t=np.arange(stop-start)
    gain=np.sqrt([.5-pan*.5,.5+pan*.5])
    x=signal[:len(t)]*fade(t/92)*fade((len(signal)-t)/800)
    dry[:,start:stop]+=gain[:,None]*x
    send[:,start:stop]+=gain[:,None]*x*space

def string(at,note,weight,pan):
    # Plucked string with a brief pick attack and progressively shorter partials.
    t=clock(4.3)
    f=pitch(note)
    phase=2*pi*f*(t+.000055*(1-np.exp(-55*t)))
    y=np.zeros_like(t)
    for k in range(1,11):
        level=np.sin(.57*k)/(k**1.64)
        tail=np.exp(-t*(.98+.42*k+.041*k**2))
        y+=level*tail*(np.sin(phase*k*(1+.000054*k*k))+.41*np.sin(phase*k*1.00184))
    y+=.013*np.exp(-180*t)*rng.normal(size=t.size)
    mix(at,y*weight*fade(t/.004),pan,.55)

def bow(at,note,duration,weight,pan):
    t=clock(duration*beat+.88)
    ph=rng.uniform(0,2*pi)
    f=pitch(note)
    phase=2*pi*f*(t+.00023*np.sin(2*pi*.79*t+ph)+.000068*np.sin(2*pi*4.6*t))
    y=np.zeros_like(t)
    for k,w in enumerate([1,.38,.24,.122,.07,.046,.033,.018,.012,.008],1):
        y+=w*np.sin(phase*k+ph*k+.023*np.sin(t*4.1*k))
    amp=(.84+.1*np.cos(3.3*t+ph)+.06*np.sin(5.1*t))
    mix(at,weight*amp*y*fade(t/.58)*fade((duration*beat+.88-t)/1.17),pan,.52)

def reed(at,note,length,weight,bend=0):
    t=clock(length*beat+.11)
    f=pitch(note)
    breath=fade(t/min(.125,length*beat*.3))*fade((length*beat+.11-t)/min(.23,length*beat*.49))
    v=rng.uniform(4.7,5.17)
    vibrato=.0038*np.sin(2*pi*(v*t-.05*np.sin(t*7)))*fade(t/.55)
    cents=vibrato-.018*np.exp(-29*t)+.0012*np.sin(9*t)
    cents+=(2**(bend/12)-1)*(1-fade(t/.106))
    phase=2*pi*f*np.cumsum(1+cents)/rate
    air=np.convolve(rng.normal(size=t.size),np.hanning(21)/10,mode='same')
    y=np.sin(phase)+.208*breath*np.sin(2*phase+.7)+.176*breath*np.sin(3*phase+1.4)
    y+=.068*np.sin(4*phase+.3)+.027*breath*np.sin(5*phase+.1)+.022*air
    mix(at,y*breath*(.94+.047*np.sin(t*10)+.022*np.sin(t*35))*weight,.06,.69)

def frame_drum(at,weight):
    t=clock(1.75)
    phase=2*pi*(66*t+2*(1-np.exp(-44*t)))
    y=np.sin(phase)*np.exp(-6.15*t)+.37*np.sin(phase*1.511)*np.exp(-8.5*t)
    y+=.16*np.sin(phase*2.56)*np.exp(-13*t)
    y+=.37*np.convolve(rng.normal(size=t.size),np.hanning(33)/16,mode='same')*np.exp(-48*t)
    mix(at,weight*y*fade(t/.0037),-.08,.23)

# Low open fifths and muted upper strings. The melody answers the
# opening D minor figure when the sitter comes into view.
harmony=[
 [38,45,53,64],[34,41,50,57],[31,43,53,58],[33,45,52,61],[38,45,53,62],
 [41,48,57,60],[31,43,50,58],[34,41,50,57],[33,45,52,61],[38,45,53,64]]
levels=[.83,.64,.70,.98,1,.79,.89,1,1.04,.85]
for i,chord in enumerate(harmony):
    at=4*i
    for j,(n,w) in enumerate(zip(chord,[.177,.096,.079,.057])):
        for direction in (-1,1):
            bow(max(0,at-.37+.027*j),n+direction*(.021+j*.01),4 if i!=9 else 3.23,
                w*levels[i],direction*(.18+j*.182))
    if i not in (1,5,6):frame_drum(at,.46 if i!=9 else .35)
    if i in (3,4,7,8):
        frame_drum(at+2.52,.17)
        frame_drum(at+3.02,.222)
    pattern=[(0,0),(.49,1),(.766,2),(1.53,3),(2.51,1),(3.27,2)]
    if i in (1,6):pattern=[(0,0),(.78,2),(2,3),(3.5,1)]
    if i==9:pattern=[(0,0),(.075,1),(.14,2),(.203,3),(.27,4)]
    notes=[chord[0]+12,chord[1]+12,chord[2]+12,chord[3]+12,74]
    for k,j in pattern:
        string(at+k,notes[j],(.41 if j==0 else .235)*rng.uniform(.9,1.13),[-.25,.31,-.49,.46,.17][j])
for at,n,d,g,b in [
 (.38,69,1.27,.207,-1),(1.68,67,.32,.192,2),(2.03,65,1.34,.196,1),
 (3.45,64,.41,.155,1),(3.96,62,2.3,.205,2),(6.55,65,.62,.153,0),
 (7.42,67,.45,.172,-1),(8.01,69,1.16,.198,-2),(9.24,70,.25,.147,-1),
 (9.51,69,.63,.21,1),(10.17,67,1.28,.18,2),(11.7,64,1.74,.17,0),
 (13.55,61,.8,.175,1),(14.5,64,.93,.186,-1),(15.52,69,.39,.185,-2),
 (16,74,1.96,.176,-1),(18.05,72,.78,.176,1),(18.99,69,1.97,.201,2),
 (21.11,67,.31,.136,1),(21.47,65,.86,.19,1),(22.49,64,.48,.16,1),
 (23.08,62,1.16,.19,0),(24.5,67,1.27,.199,-2),(25.84,69,.39,.168,-1),
 (26.26,70,.43,.187,-1),(26.72,69,.94,.19,1),(27.77,65,1.54,.165,1),
 (29.48,62,.6,.17,1),(30.27,65,.61,.19,-1),(30.97,67,.43,.179,-2),
 (31.45,69,1.16,.229,-1),(32.66,67,.43,.17,1),(33.15,64,1.23,.201,1),
 (34.61,61,.77,.18,0),(35.48,64,.47,.15,-2),(36,62,2.78,.218,2)]:
    reed(at,n,d,g,b)

# Correlated early reflections and diffuse, darker stereo decay.
audio=dry.copy()
for ch in (0,1):
    t=clock(3.2)
    ir=rng.normal(size=t.size)*np.exp(-2.26*t)*fade((t-.026)/.035)
    ir=np.convolve(ir,np.hanning(12)/6,mode='same')
    ir*=.37/np.sqrt(np.dot(ir,ir))
    for delay,gain in [(.038,.21),(.062,.13),(.105,.104),(.179,.088),(.473,.068)]:
        ir[round((delay+ch*.007)*rate)]+=gain
    length=1<<(total+len(ir)-1).bit_length()
    s=np.fft.rfft(send[ch]+.62*send[1-ch],length)
    audio[ch]+=np.fft.irfft(s*np.fft.rfft(ir,length),length)[:total]
t=clock(38)
audio*=fade((38-t)/1.41)*fade(t/.009)
audio=np.tanh(audio*1.32)
audio*=.86/np.abs(audio).max()
with wave.open(sys.argv[1],'wb') as output:
    output.setparams((2,2,rate,total,'NONE',''))
    output.writeframes((audio.T*32767).round().astype('<i2').tobytes())
