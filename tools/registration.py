"""Sparse, regularized image-space fitting. All mesh inputs are in centimetres.
Uses coordinates, not projected photo textures. Results measure fit to training points only.
"""
import json
from pathlib import Path
from PIL import Image
from angles import views as extra_views
import numpy as np
from numpy import sin,cos
def axes(theta,elev,roll):
    X=np.array([cos(theta),0,-sin(theta)])
    V=np.array([sin(theta)*cos(elev),sin(elev),cos(theta)*cos(elev)])
    Y=np.cross(X,V) # pixel coordinates increase down
    return np.array([cos(roll)*X-sin(roll)*Y,sin(roll)*X+cos(roll)*Y])
def camera(src,dst,prior,tol):
    p=np.array(prior,float);tol=np.asarray(tol)
    def project(a):return src@axes(*a[:3]).T*a[3]+a[4:]
    def residual(a):return np.r_[(project(a)-dst).ravel(),(a-prior)/tol*6]
    for i in range(14):
        b=residual(p)
        J=np.array([(residual(p+eps)-b)/1.e-5 for eps in np.eye(6)*1.e-5]).T
        p-=np.linalg.lstsq(J,b,rcond=None)[0]*.74
    A=axes(*p[:3])*p[3]
    return A,p[4:],p.tolist()
def kernel(a,b,sigma):
    d=(a*a).sum(1)[:,None]+(b*b).sum(1)[None,:]-2*(a@b.T)
    return np.exp(-d/(2*sigma*sigma))
def tune(points,images,sigma,limit):
    # Solve all views together, then apply the same smooth field to every
    # surface in the region. Regularization and a displacement cap limit overfit.
    K=kernel(points,points,sigma)
    mats=[];res=[];views=[]
    for name,index,xy,prior,tol in images:
        A,b,c=camera(points[index],xy,prior,tol)
        r=xy-points[index]@A.T-b
        weight={"Prins":1.75,"Side":.85,"Turn":.9,"Detail":.77,"Low":1.06,"MuseumAbove":.73}.get(name,1.)
        mats.append(np.kron(K[index],A)*weight/c[3])
        res.append(r.ravel()*weight/c[3])
        views.append((name,index,xy,A,b,c))
    M=np.vstack(mats)
    coeff=np.linalg.solve(M.T@M+.056*np.kron(K+.06*np.eye(len(K)),np.eye(3)),M.T@np.concatenate(res)).reshape(-1,3)
    def warp(q):
        w=kernel(q,points,sigma)@coeff
        return q+w/np.sqrt(1+np.sum(w*w,axis=1,keepdims=True)/limit**2)
    report={}
    for name,index,target,A,b,c in views:
        pre=points[index]@A.T+b
        post=warp(points[index])@A.T+b
        def err(p):return round(float(np.sqrt(((p-target)**2).sum(1).mean())),3)
        report[name]=dict(camera=c,beforeRMS=err(pre),afterRMS=err(post),observed=target.tolist(),initial=pre.round(2).tolist(),fit=post.round(2).tolist())
    return warp,report
def nearest(p,q):
    return np.array([p[((p-t)**2).sum(1).argmin()] for t in q])
def register(groups,headspace,quality,lids,forelocks):
    photo=np.asarray(Image.open('site/assets/prins.jpg').convert('L'))
    def edge(x,y0,y1,upper):
        y=np.where(photo[y0:y1,x]<15)[0]+y0
        return [x,float(y.min() if upper else y.max())]
    def mid(x):
        y=np.where(photo[347:369,x]<15)[0]+347
        return [x,float(y.mean())]
    # Seed correspondences on the authored surface. Refine the target eye and
    # mouth boundaries with dark-interval extrema from the CC0 473 x 600 image.
    face=[
      [-6.15,16.01,8.81],[-3.91,17.27,9.85],[-3.9,15.6,9.6],[-1.96,16.43,9.5],
      [1.95,16.43,9.5],[3.79,17.27,9.85],[4.11,15.61,9.6],[6.11,16,8.62],
      [-2.82,7.21,10.9],[-1.26,7.69,12.42],[0,7.57,12.66],[1.22,7.69,12.42],[2.82,7.21,10.9],
      [-2.1,11,11.9],[0,11.43,14.66],[2.12,11,11.95],
      [0,2.99,11.48],[0,.12,7.4],[-7.82,6.22,3.2],[7.82,6.22,3.2],[-9.51,12,0],[9.51,12,0],
      [-4.14,18.48,11.36],[4.14,18.48,11.36],[0,21.67,10.6],
      [-3.31,23.58,10],[3.31,23.58,10],[-14,17,2],[14,17,2],[0,27.3,10.7],
      [9.97,10.55,0],[9.02,4.1,-1.4],[-9.97,10.55,0],[-9.02,4.1,-1.4],[-2.68,22.38,10.57],[2.68,22.38,10.57],[9.85,11.83,4.25]]
    dst=np.array([[126,234],edge(154,210,242,True),edge(154,210,242,False),[184,229],
        [244,230],edge(269,211,244,True),edge(272,211,244,False),[303,236],
        [165,359],mid(188),mid(205),mid(222),[244,360],
        [172,313],[202,296],[238,312],[203,407],[209,454],[102,376],[314,378],[83,280],[350,274],
        [152,187],[270,190],[211,147],[164,124],[257,125],[30,226],[430,219],[219,61]],float)
    meshes={k:p for k,p,n,f in groups}
    q=headspace(np.array(face,float))
    landmarks=np.vstack([nearest(meshes['Head'],q[:25]),nearest(meshes['Hair'],q[25:30]),nearest(meshes['Ear'],q[30:31]),nearest(meshes['Hair'],q[31:32]),nearest(meshes['Ear'],q[32:33]),nearest(meshes['Hair'],q[33:])])
    for index,rim in lids.items():landmarks[index]=rim
    # Track the edge of the actual lip instead of the supporting muzzle.
    landmarks[8:13]=nearest(meshes["Lip"],q[8:13])
    # Museum photograph 4 in the head gallery, facing to screen left.
    # Screen positions measured again with the museum viewer at 1680 x 954.
    profile=np.array([[967,427],[970,469],[1015,506],[935,568],[987,580],[973,618],[984,669],[1022,700],[1149,590],[1167,666],[976,367]])
    reverse=np.array([[1137,407],[1124,450],[1101,489],[1172,549],[1129,558],[1132,595],[1126,642],[1063,677],[969,581],[926,670],[1121,347]])
    oblique=np.array([[877,471],[888,451],[896,479],[908,457],[974,472],[997,456],[1007,482],[1041,474],
                      [898,606],[920,604],[967,610],[884,548],[900,534],[950,562],[919,650],[952,707],
                      [879,434],[1002,432],[898,367],[974,365],[1163,578]])
    frontal=np.array([[986,502],[1014,484],[1010,506],[1038,496],[1087,497],[1111,486],[1110,506],[1135,499],
                      [1024,605],[1058,602],[1092,604],[1035,565],[1061,556],[1086,568],[1056,647],[1053,686],
                      [1004,469],[1109,466],[1048,398],[1008,418],[1091,419],[865,493],[1234,492],[1058,351]])
    center=np.array([1.4,200.7,2])
    views=[
      ('Prins',np.arange(30),dst,[-.07,-.05,.04,14.3,229,453],[.08,.08,.035,.53,8,10]),
      ('MuseumProfile',np.array([24,23,7,14,15,10,16,17,30,31,29]),profile,[1.36,.08,.03,14.44,1151,706],[.055,.08,.05,.65,10,10]),
      ('MuseumReverse',np.array([24,22,0,14,13,10,16,17,32,33,29]),reverse,[-1.78,.08,-.03,14.35,960,696],[.075,.08,.05,.65,10,10]),
      ('MuseumOblique',np.array([0,1,2,3,4,5,6,7,8,10,12,13,14,15,16,17,22,23,25,26,30]),oblique,[.32,.02,.04,15.6,1027,711],[.1,.09,.06,.67,16,14]),
      ('MuseumFront',np.array([0,1,2,3,4,5,6,7,8,10,12,13,14,15,16,17,22,23,24,25,26,27,28,29]),frontal,[-.24,0,0,12.8,1052,690],[.11,.1,.08,.52,14,12])]
    views.extend(extra_views())
    # These two observations are lateral silhouettes. Start from the visible
    # extremes at the measured heights in the initial camera, rather than a
    # buried vertex chosen by its nominal depth inside a wave.
    matrix,offset,_=camera(landmarks[:30]-center,dst,*views[0][3:])
    hair=(meshes['Hair']-center)@matrix.T+offset
    for index,sign in [(27,-1),(28,1)]:
        score=sign*hair[:,0]-.18*(hair[:,1]-dst[index,1])**2
        landmarks[index]=meshes['Hair'][score.argmax()]
    wf,report=tune(landmarks-center,views,2.55,.78)
    # British Museum hand gallery image 3. Fit the wrist, opposition, knuckles
    # and returned nail beds. Their depth is constrained by the grip design.
    palm=[[39.34,127,32],[48.84,127,32],[37.62,121,33],[37.25,110.48,33.6],
        [40.47,110,36.2],[43.09,111.6,36.8],[46.37,112.43,36.1],[49.58,113,35.7],
        [40.55,114.35,30.65],[43.24,115.1,30.1],[46.38,115.98,30.1],[50.24,119,37]]
    hp=nearest(meshes['Hand'],palm) if "Hand" in meshes else np.array(palm)
    targets=np.array([[926,650],[1148,650],[909,453],[967,229],[1091,208],[1143,278],[1189,335],[1230,366],
      [1047,376],[1098,419],[1164,414],[1240,427]],float)
    origin=np.array([44,127,32.4])
    wh,hand=tune(hp-origin,[('MuseumHand',np.arange(12),targets,[2.91,-.46,3.10,23,1040,640],[.33,.18,.15,1.6,35,27])],2.64,1.84)
    report.update(hand)

    result=[]
    for name,p,n,f in groups:
        if name in ['Head','Ear','Hair','Return','Lip','Void','Neck','Inlay','InlayIris','InlayCore','Hand','Grip','Fall']:
            warp,base=(wh,origin) if name in ('Hand','Grip','Fall') else (wf,center)
            for i in range(0,len(p),16384):
                batch=p[i:i+16384]
                batch[:]=base+warp(batch-base)
            faces=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
            norm=np.zeros_like(n)
            for i in range(3):np.add.at(norm,f[:,i],faces)
            length=np.linalg.norm(norm,axis=1)
            n=np.where((length>1.e-10)[:,None],norm/np.maximum(length[:,None],1.e-10),n)
        if name=='Hand':
            from right_hand import shape_left_arm
            p,n=shape_left_arm(p,f,n)
            # Marching cubes produces slivers at near-tangent cells. Smooth
            # their facet normals over the one-ring without moving the pads.
            for _ in range(3):
                sm=np.zeros_like(n)
                avg=n[f].sum(axis=1)
                for i in f.T:np.add.at(sm,i,avg)
                n=.14*n+.86*sm/np.maximum(np.linalg.norm(sm,axis=1,keepdims=True),1.e-10)
            n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-10)
        result.append((name,p,n,f))
    if 'Hand' in meshes and 'Right' in meshes:
        from hand_dimensions import match
        by_name={row[0]:i for i,row in enumerate(result)}
        i=by_name['Right']
        result[i]=('Right',*match(quality,result[by_name['Hand']][1:],result[i][1:]))
    from dense import refine,REPORTS
    colour=refine(result,report,quality,wf(landmarks-center),axes,{v[0]:v[1] for v in views},landmarks-center,forelocks)
    if quality=='web':(REPORTS/'registration.json').write_text(json.dumps(report,indent=2))
    for name,r in report.items():print(name,r['beforeRMS'],'->',r['afterRMS'],'px RMS')
    return result,colour
