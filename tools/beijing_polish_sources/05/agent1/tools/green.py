"""Narrow replacements on top of the recovered fourth-pass scripts."""
def changes(job,name):
    if job=='shangdi-five':
        return [
        ('mh_sc.box((0.0, 0.0, 0.38), (seg_len, w_h, 0.76), shrub_mats[1])','''# LT: retain granite radius and keep planting strictly inside the previous rectangle.
        rr = Random(int(y_seg0))
        for k in range(6):
            r=w_h*.5-.06
            th=k*math.pi/12
            inset=r*(1-math.cos(th))
            dz=r*(1-math.sin(th))
            mh_sc.box((0.,0.,.315),(seg_len-2*dz,w_h-2*inset,.63),shrub_mats[0])
        # One irregular, connected crown. No repeating transverse box seams.
        vv=[];ff=[];mm=[]
        n=int(seg_len/.29);m=int(w_h/.26)
        for j in range(n+1):
            u=(j/n-.5)*(seg_len-.04)
            r=.5*w_h-.026
            v=math.sqrt(max(.03,r*r-max(0,abs(u)-seg_len*.5+r+.015)**2))
            for l in range(m+1):
                q=2*l/m-1
                shift=rr.uniform(-.055,.055) if 0<l<m and 0<j<n else 0.
                z=rr.uniform(.652,.721)-.033*q**6
                vv.append((u+shift,q*v+shift*.48,max(.637,z)))
                i=len(vv)-1
                if j and l:
                    ff.extend(((i-m-2,i-1,i),(i-m-2,i,i-m-1)))
                    mm.extend([shrub_mats[rr.choice((0,0,0,0,0,1))]]*2)
            for idx05 in (0,m):
                if j:
                    i=j*(m+1)+idx05
                    a,b=vv[i-m-1],vv[i]
                    if idx05==m:a,b=b,a
                    mh_sc.quad((*a[:2],.018),(*b[:2],.018),b,a,shrub_mats[rr.choice((0,0,0,1))])
        mh_sc.mesh(vv,ff,mm)'''),
        ('tip_sc.box((0.0, 0.0, 0.28), (3.10, 3.20, 0.56), shrub_mats[0])','''tip_sc.box((0.,0.,.246),(2.88,3.00,.492),shrub_mats[0])
        rr=Random(int(wy_tip))
        for j in range(10):
            for q in range(10):
                u,v=(j-4.5)*.298,(q-4.5)*.303
                tip_sc.cylinder((u,v,.41),(u,v,rr.uniform(.50,.59)),.203,shrub_mats[rr.choice((0,0,1,1,2))],7,r2=.151)'''),
        ('scale=1.53 if near else 1.36','scale=(1.56 if near else 1.41)+.045*(idx%4)'),
        ('scale=1.24 if near else 1.12','scale=(1.28 if near else 1.18)+.05*(idx%4)'),
        ('scale=0.96, fine_branches=True, trunk_sides=12','scale=1.32+.09*(idx%3), fine_branches=True, trunk_sides=12'),
        *[('Random(%s + idx), bark, twig, scale=0.98, fine_branches=near_seam'%n,'Random(%s + idx), bark, twig, scale=(1.29+.06*(idx%%4)) if 14480<wy_i<14710 else .98, fine_branches=near_seam or 14480<wy_i<14710'%n) for n in (62500,62600)]]
    if job=='shangdi-hub':
        return [('                            scale=scale,','                            scale=1.26+.085*(idx%4) if seed0==66400 and 287.<d<461. else scale,')]
    if job=='nanyuan-brt':
        return [('scale=sc_e,','scale=sc_e*(1.36 if -10674<wy_f<-10480 else 1.),'),
        ('scale=scale_cycle[(idx + 2) % 5], lime=lime','scale=scale_cycle[(idx + 2) % 5]*(1.26 if -10432<wy_f<-10322 else 1.), fine_branches=fine,lime=lime')]
    return []
