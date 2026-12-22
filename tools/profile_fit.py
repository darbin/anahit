"""Nasal relief in the orthographic front camera. Units are image pixels."""
import numpy as np
from sculpt import smooth,g,profile

def adjust(points):
    # Rework depth along front sight lines only. The medial edge of each
    # eye is outside the support of the bridge adjustment.
    X,Y,Z=points.T
    select=(X>155)&(X<253)&(Y>177)&(Y<342)&(Z>135)
    x,y,z=points[select].T
    u=x-(206.7-6.23*g(y-294,33))
    a=abs(u)
    support=smooth((z-142)/19)*smooth((y-177)/23)*smooth((342-y)/14)
    # The brow leads into a long, nearly planar ridge. Make the turn into
    # the lobule one continuous arc instead of the small step above its tip.
    crest,width=profile(y,[
      [177,175,18],[192,181.4,16],[208,186.6,16.8],[222,190,15.4],
      [233,193,15.7],[245,197.95,16.6],[258,203.96,17.9],
      [271,210,18.7],[282,215.45,19.4],[288,217.95,19.5],[293.8,219.4,20.2],
      [298.4,219.91,21],[302.5,219.58,21],[306.52,218.15,20.4],
      [309.68,215.73,18.4],[312.24,210,16.1],[314.6,202,15],
      [317.8,191.1,14.8],[321,184.6,14],[326,180.7,14],[336,177.8,16],[342,179,17]])
    # Most of the adjustment is common to the two flanks. Preserve the
    # narrow facets that catch the overhead light in the frontal photograph.
    crown=crest-(.0376-.016*g(y-311,16))*u**2
    d=(crown-z)*np.exp(-(a/width)**3.15)*smooth((y-179)/32)*smooth((337-y)/19)
    bias=profile(y,[[177,0],[199,1.41],[215,1.08],[231,1.83],[241,1.6],
                 [257,1.29],[276,2.38],[285,.34],[291,-2.36],[295,-1.46],[300,.05],
                 [306,-.11],[310,-.51],[315,-3.68],[322,-7.32],[328,-3.79],[337,0]])[0]
    # Do not pull the tear duct or the upper lip out with the bridge.
    w=.56+.33*g(y-295,13)-.3*g(y-317,12)
    d=w*d+(1-w)*bias*g(u,24.1)
    d*=1-smooth((a-9)/6)*smooth((252-y)/14)
    # Round off the tip into two low lobes. Undercut the alar rim, retain
    # the short cylindrical columella, and let the wings turn into the cheeks.
    d+=1.18*g(a-6,5.77)*g(y-299.6,8.37)-.36*g(u,2.98)*g(y-300,5)
    l=x-203.4
    v=abs(l)
    d+=5.13*g(v-25.18,7.99)*g(y-309.2,9.62)
    d-=1.62*g(v-35.65,3.8)*g(y-310,8.5)
    d-=5.8*g(v-16.55,8.84)*g(y-316.3-.23*(v-17),4.42)
    d-=2.1*g(v-15.4,8.81)*g(y-321.2,4.25)
    d+=1.16*g(l+.45,5.2)*g(y-319,6.7)
    d-=2.31*g(v-9,5.3)*g(y-328,4.3)
    d+=3.87*g(v-25.43,6.44)*g(y-314.8,5.41)-2.55*g(v-31,4.34)*g(y-319,4.33)
    d-=3.63*g(u,15.21)*g(y-315.47,4.81)
    d+=.44*g(u-.2,11.98)*g(y-305.62,5.67)
    d-=1.6*g(v-14.2,6.2)*g(y-304.1,11)
    d+=1.21*g(a-8,4.21)*g(y-297,7.88)
    d+=2.68*g(v-23,5.58)*g(y-318.7,4.66)
    d-=2.28*g(u,14.27)*g(y-320.3,6.81)
    d-=1.7*g(v-13.6,7.25)*g(y-321,5.1)
    d-=1.54*g(v-34.31,3.11)*g(y-307.5,8.04)
    d+=1.48*g(v-28.96,4.62)*g(y-309.2,6.73)
    # Bring the short septum into the upper lip. Define the returning
    # curve and the small divergence of the two edges of the philtrum.
    d+=4.06*g(l,12.79)*g(y-331.3,7.21)
    d+=1.17*g(v-6.31,3.48)*g(y-333.1,6.67)
    d-=1.75*g(v-12.47,5.97)*g(y-296.52,8.24)
    d+=1.84*g(u,9.53)*g(y-313.7,4.57)
    # Roll from the lateral wall to the alar groove.
    d-=2.81*g(v-24.03,6.64)*g(y-297.42,7.94)
    d+=2.27*g(v-28.19,6.28)*g(y-309.6,6.93)
    d-=3.27*g(v-32.61,5.82)*g(y-317.15+.53*(v-31),4.47)
    d-=1.55*g(v-37.3,3.47)*g(y-309.41,6.77)
    points[select,2]+=d*support*smooth((48-v)/10)
    return points

def finish_nose(points,tri,part,target):
    from dense import render,light,blur,sample,L
    # A separate support mask keeps both eyelids, the mouth and its recess
    # fixed. Move the small nostril backing surfaces with their rims.
    x,y,z=points.T
    allowed=((part==1)|((part==3)&(y>300)&(y<337)))&(z>142)&(x>155)&(x<253)&(y>177)&(y<342)
    ids=np.flatnonzero(allowed)
    points[ids]=adjust(points[ids])
    # Reconcile small diffuse shading changes with the frontal image.
    # Keep the bridge and the tip on the profile trace as the sides settle.
    active=(x>110)&(x<298)&(y>107)&(y<374)&(z>67)
    ix=np.full(len(part),-1)
    ix[active]=np.arange(active.sum())
    t=ix[tri]
    t=t[t.min(1)>=0]
    p=points[active]-[108,105,0]
    labels=part[active]
    idx=ix[ids]
    uv=p[idx,:2]
    xx,yy,zz=points[ids].T
    distance=abs(xx-(206.7-6.23*g(yy-294,33)))
    weight=smooth((yy-184)/22)*smooth((341-yy)/15)*smooth((44-distance)/9)
    weight*=.08+.92*smooth((distance-3.8)/9.5)
    weight*=smooth((zz-147)/14)*(1-smooth((distance-9)/6)*smooth((252-yy)/14))
    base=p[idx,2].copy()
    lift=np.zeros(len(ids))
    for r in [5,4,3,3,2,2,2,2,2,1,1,1,1,1,1,1]+[2,1,1,1]*6:
        buf=render(p,t,labels,190,270)
        z,x,y,n,mat=buf
        diff=x*L[0]+y*L[1]+n*L[2]
        error=blur(target[105:375,108:298]-light(buf),1).clip(-57,57)
        error*=(mat==1)*smooth((n-.08)/.42)*smooth((diff+.06)/.21)
        dx=(L[0]-x*diff)*n*error
        dy=(L[1]-y*diff)*n*error
        slope=np.gradient(dx,axis=1)+np.gradient(dy,axis=0)
        dz=blur(slope,r)*r*r*.014
        lift+=sample(blur(np.tanh(dz),1),uv)
        p[idx,2]=base+weight*lift.clip(-4.61,4.61)
    # The front photographic solver has little signal in the shadow
    # under the nose. Interpolate between septum and upper lip there.
    v=abs(xx-203.7)
    level=profile(yy,[[314,200],[317,191.5],[320,186.3],[324,182.45],
                      [329,181.14],[334,181.48],[338,181.83],[342,181.93]])[0]
    level=level-.043*v*v+1.18*g(v-5,2.91)*g(yy-333.41,5.97)
    m=smooth((yy-316)/8)*smooth((341.7-yy)/5)*smooth((15.53-v)/8.97)*smooth((zz-162)/8)
    points[ids,2]=p[idx,2]*(1-m)+level*m
