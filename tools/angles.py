"""Additional, independently photographed views with coordinates in bundled image pixels.
All four Yerevan images by Yerevantsi, CC BY 4.0. See site/NOTICE.txt.
"""
import numpy as np
from PIL import Image

def views():
    def make(name,pts,prior):
        return name,np.array(list(pts)),np.array(list(pts.values()),float),prior,[.15,.15,.12,prior[3]*.095,52,52]
    return [
        make('Low',{
            0:[214,350],1:[256,323],2:[256,365],3:[296,358],
            4:[377,379],5:[416,358],6:[416,400],7:[451,401],
            8:[235,531],9:[268,527],10:[292,534],11:[316,536],12:[350,548],
            13:[265,461],14:[313,450],15:[352,481],16:[273,607],17:[282,676],
            22:[248,283],23:[416,318],25:[301,198],26:[425,222],29:[387,153],
            30:[474,546],31:[448,649],34:[306,229],35:[399,251],
        },[-.16,-.14,.22,18.6,294,698]),
        make('Turn',{
            0:[102,379],1:[122,353],2:[121,395],4:[239,398],5:[274,383],6:[278,420],7:[322,415],
            8:[96,563],9:[115,558],10:[132,561],11:[154,564],12:[198,578],
            14:[103,478],15:[189,506],16:[111,641],17:[197,710],
            22:[112,318],23:[262,334],25:[161,216],26:[274,222],29:[244,154],
            30:[437,574],31:[400,704],34:[153,253],35:[231,262],36:[410,543],
        },[.47,-.06,.16,20.8,251,733]),
        make('Side',{
            4:[177,300],5:[201,296],6:[207,323],7:[236,317],10:[92,447],
            12:[146,457],14:[61,379],15:[134,400],16:[89,513],17:[196,581],
            23:[172,254],24:[102,207],26:[188,144],29:[167,104],
            30:[392,455],31:[357,581],35:[158,197],36:[337,426],
        },[.94,-.05,.22,18.7,224,597]),
        make('Detail',{
            0:[248,260],1:[270,222],2:[269,275],4:[416,272],5:[463,254],6:[468,303],7:[522,294],
            8:[238,500],9:[256,494],10:[276,499],11:[307,501],12:[362,517],14:[240,381],15:[349,423],
            16:[243,601],22:[257,167],23:[450,195],30:[717,514],34:[307,95],35:[399,103],36:[655,470],
        },[.53,-.11,.16,28,423,725]),
        # British Museum image 7, measured in a 1680 x 954 window.
        make('MuseumAbove',{
            0:[940,525],1:[972,510],2:[972,534],3:[1007,529],4:[1068,534],5:[1103,518],6:[1103,542],7:[1139,531],
            8:[983,667],10:[1026,674],12:[1071,670],13:[996,628],14:[1030,629],15:[1063,629],
            16:[1029,716],17:[1025,751],22:[965,485],23:[1104,493],25:[995,409],26:[1090,414],
            29:[1049,343],34:[996,443],35:[1065,448],
        },[-.12,.37,.04,16.7,1047,704])
    ]

def projection(camera,axes):
    a,b,c,s,x,y=camera
    r=axes(a,b,c)
    return np.array([*r,-np.cross(*r)])*s,np.array([x,y,0])

def photo(name):
    return Image.open('site/assets/views/'+name+'.jpg')

# Evaluation windows in the resized photographs, independent of the render.
# Keep the masks constant between the two passes, including shadowed areas.
FACE={
    'Low':[(159,341),(188,293),(232,230),(294,206),(362,190),(407,225),(467,284),(502,347),(500,434),(465,525),(406,605),(325,659),(279,673),(218,647),(174,592),(139,515),(139,410)],
    'Turn':[(87,319),(118,271),(161,232),(222,202),(313,250),(385,316),(423,405),(431,479),(390,558),(351,621),(255,683),(198,702),(118,677),(83,649),(73,544),(77,425),(100,401),(99,340)],
    'Side':[(102,235),(128,185),(165,151),(245,200),(298,258),(347,353),(327,437),(344,472),(283,531),(202,573),(102,539),(85,514),(92,466),(91,398),(58,383),(109,275)],
    'Detail':[(224,169),(286,99),(372,26),(464,77),(577,146),(653,244),(692,362),(627,481),(670,512),(557,639),(230,639),(212,550),(211,395),(248,279),(253,217)]}
HAIR={
    'Prins':[(36,250),(45,145),(104,83),(177,46),(227,41),(318,58),(383,106),(421,195),(415,270),(369,246),(341,168),(284,113),(220,81),(149,113),(83,157),(71,245)],
    'Side':[(153,112),(201,76),(274,80),(409,165),(529,263),(565,382),(543,456),(476,449),(385,388),(326,284),(276,214),(213,162),(161,136)],
    'Low':[(78,409),(102,275),(163,199),(265,136),(401,132),(512,189),(580,307),(583,421),(524,479),(524,335),(444,239),(363,171),(263,194),(160,280),(114,430)],
    'Turn':[(83,265),(149,176),(212,143),(292,130),(428,177),(547,283),(591,383),(590,517),(537,562),(461,513),(427,368),(367,283),(234,183),(144,218)],
    'Detail':[(384,0),(706,0),(860,136),(928,307),(917,437),(804,469),(745,416),(685,249),(591,135),(472,61)]}
def area(size,points):
    from PIL import ImageDraw
    im=Image.new('L',size)
    ImageDraw.Draw(im).polygon(points,fill=1)
    return np.asarray(im,bool)

# Direction of the case lighting in each camera. Approximate shadowing in
# the measured view. Use one set of coefficients for both mesh renders.
LIGHT={'Low':(-.57,-.69,.44),'Turn':(-.5,-.79,.35),'Detail':(-.55,-.74,.39),'Side':(-.76,-.47,.38)}
def basis(frame,name):
    z,nx,ny,nz,mat=frame
    lx,ly,lz=np.array(LIGHT[name])/np.linalg.norm(LIGHT[name])
    lum=np.maximum(0,nx*lx+ny*ly+nz*lz)
    shadow=np.ones_like(z)
    for d in range(3,63,4):
        gap=np.roll(z,(-round(d*ly),-round(d*lx)),axis=(0,1))-z-d*lz
        if ly<0:gap[:-round(d*ly)]=-1000
        if lx<0:gap[:,:-round(d*lx)]=-1000
        shadow=np.minimum(shadow,np.clip(1-(gap-2)/(3+.23*d),.05,1))
    spec=np.clip((lum+nz)/np.sqrt(2+2*lz),0,1)**31
    # A soft contact term gives the returning edges of the lid, ear and
    # fillet some depth even in strong museum fill.
    from dense import blur
    contact=np.zeros_like(z)
    for i in [4,7,11,16,23,31]:
        for x,y in [(0,i),(i,0),(-i,0),(0,-i)]:
            neighbor=np.roll(z,(y,x),axis=(0,1))
            if x>0:neighbor[:,:x]=-1000
            if x<0:neighbor[:,x:]=-1000
            if y>0:neighbor[:y]=-1000
            if y<0:neighbor[y:]=-1000
            contact+=np.clip((neighbor-z)/i-.3,0,1)/24
    fill=1-.96*blur(contact*(mat>0),4)
    return np.stack([fill,nz*fill,lum*shadow*fill,spec*shadow],axis=-1)

def render_pair(name,raw,final,target,roi):
    f0,f1=basis(raw,name),basis(final,name)
    def data(f,frame):
        ok=roi&(frame[-1]>0)&(frame[-1]!=3)
        return f[ok][::4],target[ok][::4]
    a0,b0=data(f0,raw)
    a1,b1=data(f1,final)
    A,b=np.vstack([a0,a1]),np.r_[b0,b1]
    # Bound the ambient term to preserve visible relief in dim exposures.
    coeff=np.linalg.lstsq(A,b,rcond=None)[0].clip([6,10,48,24],[125,95,210,180])
    coeff[0]=np.clip(np.mean(b-A[:,1:]@coeff[1:])/np.mean(A[:,0]),6,130)
    def project(f,frame):
        return np.where(frame[-1]==0,17,np.where(frame[-1]==3,6,(f@coeff).clip(0,255)))
    return project(f0,raw),project(f1,final),coeff.round(3).tolist()
