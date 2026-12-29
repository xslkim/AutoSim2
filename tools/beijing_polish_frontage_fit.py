"""Rough station fit from hand-picked architectural features, not survey positions."""
import math,numpy as np
from scipy.optimize import least_squares
from beijing_polish_lens import rmat
rad=math.radians
yaw=math.atan2(54.87,177.94)
def xy(s,v):
 return np.array([-13866.44+s*math.cos(yaw)-v*math.sin(yaw),15596.41+s*math.sin(yaw)+v*math.cos(yaw)])
def fit(code,h,a,start,obs,off=0.):
 east=code.startswith('H03')
 readings=[]
 def calc(par,details=False):
  z,x,f=par
  if east:cam=xy(z,x)
  else:cam=np.array([-13055.055-72.29/160.49*(z-14000.)+x,z])
  result=[]
  for pt,aim in obs:
   xyz=[*(xy(*pt[:2]) if east else pt[:2]),pt[2]]
   u=rmat(h,a)@(np.array(xyz)-[*cam,2.15])
   pix=[512,320]+f*u[:2]/u[2]
   if details: readings.append(dict(point=pt,read=aim,projected=pix.round(1).tolist()))
   result.extend((pix[i]-v)/6 for i,v in enumerate(aim) if v!=None)
  if details: return cam
  return result+[(x-off)/2,(f-418)/12]
 opt=least_squares(calc,[start,off,418],loss='soft_l1')
 eye=[*calc(opt.x,True),2.15]
 h0=math.radians(h)
 target=np.add(eye,[50*math.sin(h0),50*math.cos(h0),50*math.tan(rad(a))])
 return dict(code='H03' if east else 'H01',image=code,eye=eye,target=target.tolist(),heading=h,pitch=a,
             hfov=round(math.degrees(2*math.atan(512/opt.x[2])),2),anchors=readings)

def cameras():
 return [
  fit('N01-SC-F',8.44,4.87,13918,[((-13012.55,14035.1,44.6),[489,213]),((-12958.2,14036.1,45.2),[655,209]),((-12973.,14000.,7),[652,327]),((-12994,14022,46.3),[540,188])],-4),
  fit('N01-SC-R',105.77,5,14005,[((-13012.5,14035.1,8.32),[82,276]),((-13010.,14030.7,8.32),[201,294]),((-12995.,14023.,8.32),[277,304]),((-12973.,14001.,7.55),[432,320])],-4),
  fit('N01-SJ-R',133.41,2.8,14093,[((-13012.55,14035.1,45.1),[326,88]),((-13009.,14030.,45.),[381,122]),((-12972.38,14062.83,44.),[151,87])],-4),
  fit('H03-SJ-F',53.84,4.52,22,[((59.5,21.5,4.),[254,326]),((157.,23.3,64.3),[549,153]),((157.,39.2,64.3),[505,161]),((131.,57.,65.8),[405,119]),((148.,47.,65.8),[460,135]),((67.,16.,.18),[470,388])],-5.),
  fit('H03-SJ-R',285.72,4.49,109,[((89.5,17.5,1.12),[954,355]),((59.5,21.5,4.),[520,329]),((74.,33.,4.2),[746,315]),((75.2,16.,.15),[455,382])],-4.),
 ]
def entry_cam():
    from PIL import Image
    from pathlib import Path
    image=Path('E:/AutoSim2-input/BJ03/polish/01/Q01-H01-F.png')
    wh=Image.open(image).size
    print('size',wh)
    # Roof, corner, hinge, edge of pierced brick wing and entrance canopy.
    coords=[((-13012.55,14035.10,44.25),(261,178)),((-12997.,14022.,46.36),(360,125)),
            ((-12976.,14028.4,44.95),(582,220)),((-12958.2,14036.1,45.3),(663,249)),
            ((-12921.6,14047.6,45.),(795,320)),((-12976.2,13999.45,7.20),(701,471)),
            ((-12978.,14028.,8.4),(568,469)),((-13010.,14030.7,8.32),(286,489))]
    def err(v):
        y,offset,h,a,f=v
        x=-13035.745-69.71/160.75*(y-14000)+offset
        eye=[x,y,2.15]
        result=[]
        for pt,target in coords:
            u=rmat(h,a)@np.subtract(pt,eye)
            px=np.array(wh)/2*1100/wh[0]+f*u[:2]/u[2]
            result.extend((px-target)/9)
        return result+[offset/3,(f-663)/12]
    fit=least_squares(err,[13958.,0.,39.,6.,663.],loss='soft_l1')
    y,offset,h,a,f=fit.x
    eye=[-13035.745-69.71/160.75*(y-14000)+offset,y,2.15]
    target=np.add(eye,[50*math.sin(rad(h)),50*math.cos(rad(h)),50*math.tan(rad(a))])
    print(fit.x,eye,np.round(np.array(err(fit.x))*9,1))
    return dict(code='H01',image='Q01-H01-F',eye=eye,target=target.tolist(),heading=h,pitch=a,
                hfov=round(math.degrees(2*math.atan(550/f)),2),frame_wh=list(wh),estimated=True,
                pano_orientation=[26.18,4.33],
                landmarks=coords,errors_px=(np.array(err(fit.x)[:-2])*9).round(1).tolist())

def reverse_cam():
    # Lane vanishing point, and the sign's horizontal center. The pano heading
    # is recorded separately because street and model bearings differ.
    f=507.5/math.tan(rad(79.21/2))
    a=math.degrees(math.atan((510.-469.)/f))
    h=180.-math.degrees(math.atan(69.71/160.75)+math.atan((855.-507.5)/f))
    def project(y):
        x=-13035.745-69.71/160.75*(y-14000)+3.8
        u=rmat(h,a)@np.subtract([-12975.56,13998.73,7.4],[x,y,2.15])
        return np.array([507.5,469.])+f*u[:2]/u[2]
    y=least_squares(lambda t:[project(t[0])[0]-326],[14031.]).x[0]
    eye=[-13035.745-69.71/160.75*(y-14000)+3.8,y,2.15]
    target=np.add(eye,[50*math.sin(rad(h)),50*math.cos(rad(h)),50*math.tan(rad(a))])
    return dict(code='H01',image='Q01-H01-R',eye=eye,target=target.tolist(),heading=h,pitch=a,
                hfov=79.21,frame_wh=[1015,938],estimated=True,anchor='sign center x=326',
                pano_orientation=[132.26,4.56],vanishing_point=[855,510],
                projected_sign=project(y).round(1).tolist())

def entrance_stone(front,reverse):
    """Horizontal rays, annotated on the two original 1015 px-wide images.

    These intersections depend on both inferred poses. They are modelling aids.
    """
    def direction(v,u):
        f=507.5/math.tan(rad(v['hfov']/2))
        h=rad(v['heading'])+math.atan((u-507.5)/f)
        return np.array([math.sin(h),math.cos(h)])
    a,b=[np.array(v['eye'][:2]) for v in (front,reverse)]
    intersections=[]
    for u,v in [(164,584),(133,615),(200,550)]:
        s,t=direction(front,u),direction(reverse,v)
        r1,r2=np.linalg.solve(np.array([s,-t]).T,b-a)
        if min(r1,r2)<=0:raise ValueError('behind camera')
        intersections.append(dict(pixels=[u,v],xy=(a+r1*s).round(3).tolist()))
    return dict(views=[front['image'],reverse['image']],assumption='horizontal bearing only',
                stone=intersections,model_center=[-13016.43,13998.32])
