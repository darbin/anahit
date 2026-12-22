"""Seamless, packed multi-scale fields for the bronze shader. Never sampled from a photograph."""
import numpy as np
from PIL import Image
N=2048
rand=np.random.default_rng(1873)
def field(n):
    seed=rand.standard_normal((n,n),dtype='f')
    x=np.arange(N,dtype='f')*n/N
    i=x.astype(int);y=x-i;t=y*y*(3-2*y)
    a=seed[:,i]*(1-t)+seed[:,(i+1)%n]*t
    return (a[i]*(1-t[:,None])+a[(i+1)%n]*t[:,None]).astype('f')
def pack(a):
    return np.clip(128+47*a/a.std(),0,255).astype('B')
m=field(7)+.65*field(19)+.5*field(37)+.39*field(82)+.3*field(175)+.25*field(420)
crust=field(69)*.69+field(126)*.49+field(256)*.7+field(512)*.48+field(1024)*.41
fine=field(682)*.43+field(N)*.35
for i in range(2250):
    a=rand.uniform(-1,1);l=rand.integers(5,111)
    x,y=rand.integers(0,N,2);u=np.arange(l)
    fine[(y+(u*a).astype(int))%N,(x+u)%N]-=np.sin(u/l*np.pi)*rand.uniform(.3,2.1)
Image.fromarray(np.dstack([pack(x) for x in (m,crust,fine)])).save('site/assets/alloy.webp',quality=95)
