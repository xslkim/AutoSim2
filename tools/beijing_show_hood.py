"""Camera-car bonnet, in real units. Only visible for the 1.45 m driver views."""
from beijing_show import *
from beijing_pack import DistrictIR
from math import exp,atan2
def hood(v):
    ir=DistrictIR('D_camera')
    plate=ir.mat('BonnetInk','#283542','paint',.18,.54)
    rim=ir.mat('Trim','#10161c','metal',.28,.32)
    x,y,_=v['eye']
    a=atan2(v['target'][0]-x,v['target'][1]-y)
    root=ir.batch('CameraCar').child((x,y,0),-a)
    def pt(u,t):
        f=1.04+.91*t
        w=.942-.11*t**6
        z=.917-.115*t-.044*t**5-.044*u*u-.09*u**10+.021*exp(-((abs(u)-.66)/.071)**2)
        return (.17+w*u,f-.15*t*u**4,z)
    n,k=96,30
    points=[pt(i/n*2-1,j/k) for j in range(k+1) for i in range(n+1)]
    faces=[];mats=[]
    for j in range(k):
        for i in range(n):
            a=j*(n+1)+i
            faces.append((a,a+1,a+n+2,a+n+1))
            mats.append(rim if i in (3,n-4) or j==k-1 else plate)
    root.mesh(points,faces,mats,smooth=True)
    ir.write_section(OUT/'ego'/v['job'])
if __name__=='__main__':
    for v in shots():
        if v['id'].startswith('D'):hood(v)
