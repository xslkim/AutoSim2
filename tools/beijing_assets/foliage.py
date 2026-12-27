"""Street trees and verge planting in metres, rooted at the supplied scope.

All foliage is geometry. The caller owns the bark, twig and leaf materials
and supplies a seeded random.Random. No global coordinates or image inputs.
"""
from math import cos, sin, tau
from random import Random


def _offset(p, a, length, rise):
    return p[0]+length*cos(a), p[1]+length*sin(a), p[2]+rise


class _Sprigs:
    """Batched tapered stems and folded blades, attached to their parent branch."""
    def __init__(self, rng, twig, leaves=()):
        self.rng = rng
        self.twig = twig
        self.leaves = leaves
        self.v, self.f, self.m = [], [], []

    def flush(self, scope):
        if self.f:
            scope.mesh(self.v, self.f, self.m)

    def twig_to(self, p, q, width):
        # Cross two taper planes through the axis. Neither follows the camera.
        x, y, z = p
        angle = self.rng.random()*tau
        u, v = width*cos(angle), width*sin(angle)
        i = len(self.v)
        self.v.extend(((x-u,y-v,z), (x+u,y+v,z), (x-v,y+u,z-width),
                       (x+v,y-u,z+width), q))
        self.f.extend(((i,i+1,i+4), (i+2,i+3,i+4)))
        self.m.extend((self.twig, self.twig))

    def plume(self, centre, radius, angle, count=11, *, n=6, up=0., floor=0., blade=1.):
        """Alternate leaves on a varied fan, with younger tips facing the light."""
        r = self.rng.uniform
        x, y, z = centre
        for j in range(count):
            a = angle + j*2.4 + r(-.27,.27)
            d = radius*r(.43,1.03)
            dx, dy = d*cos(a)+.2*radius*cos(angle), d*sin(a)+.2*radius*sin(angle)
            dz = max(floor+.12*radius-z, radius*(up+r(-.5,.62)))
            self.twig_to(centre, (x+dx,y+dy,z+dz), min(.014,.022*radius))
            sun = (dz > .12*radius) + r(-.5,.7)
            for k in range(n):
                t = (k+r(.12,.97))/n
                px, py, pz = x+t*dx, y+t*dy, z+t*dz
                b = a + (-1 if k%2 else 1)*r(.32,1.32)
                size = radius*r(.28,.52) * (7/n)**.45 * blade
                ux, uy = size*cos(b), size*sin(b)
                twist = r(-.74,.72)
                tilt = max((floor-pz)/size+.22, r(-.94,.64)+up*.48)
                i = len(self.v)
                for reach, side, bend in ((0,0,0),(.37,-.31,.08),(.56,.32,.11),
                                          (.78,-.18,.14),(1.,.04,-.13)):
                    self.v.append((px+reach*ux-side*uy, py+reach*uy+side*ux,
                                   pz+size*(reach*tilt+side*twist+bend)))
                self.f.extend(((i,i+1,i+2), (i+1,i+3,i+2), (i+2,i+3,i+4)))
                tone = min(len(self.leaves)-1, max(0, int(r(.2,1.8)+t+sun)))
                face = self.leaves[tone]
                self.m.extend((face,face,self.leaves[min(tone+1,len(self.leaves)-1)]))


def _stem_mesh(scope, rings, sides, bark):
    """Continuous cambium through bends, with a material break for limewash."""
    verts, faces, mats = [], [], []
    for i, ((x, y, z), radius, mat) in enumerate(rings):
        for j in range(sides):
            a = tau*j/sides
            r = radius*(1+.038*sin(5*a+.27*i)+.022*cos(3*a))
            verts.append((x+r*cos(a), y+r*sin(a), z))
            if i:
                k = (i-1)*sides
                u, v = k+j, k+(j+1)%sides
                faces.append((u, v, v+sides, u+sides))
                mats.append(mat)
    faces.append(tuple(range(len(verts)-sides, len(verts))))
    mats.append(bark)
    scope.mesh(verts, faces, mats, smooth=[True]*(len(faces)-1)+[False])


def _trunk(scope, rng, bark, scale, height, *, sides=9, lime=None, rings=None):
    if sides < 3:
        raise ValueError("A trunk requires at least three sides")
    foot = (0.,0.,.23*scale)
    waist = (rng.uniform(-.06,.06),rng.uniform(-.05,.05),1.46*scale)
    fork = (rng.uniform(-.23,.23),rng.uniform(-.2,.2),height)
    base = bark if lime is None else lime
    if rings is None:
        scope.cylinder((0,0,0), foot, .252*scale, bark, sides, r2=.196*scale)
        scope.cylinder(foot, waist, .20*scale, bark, sides, r2=.163*scale)
        scope.cylinder(waist, fork, .165*scale, bark, sides, r2=.135*scale)
    else:
        rings.extend([((0.,0.,0.),.252*scale,base), (foot,.196*scale,base)])
        if lime is not None:
            t = min(.96, max(.04, (1.07-foot[2])/(waist[2]-foot[2])))
            cut = tuple(a+t*(b-a) for a,b in zip(foot,waist))
            rings.append((cut, (.196-.033*t)*scale, lime))
        rings.extend([(waist,.163*scale,bark), (fork,.135*scale,bark)])
    for i in range(5):
        a = i*tau/5+rng.random()*.38
        toe = _offset((0,0,0), a, rng.uniform(.31,.55)*scale, .022*scale)
        scope.cylinder(toe, foot, .021*scale, base, 5, r2=.095*scale)
    return fork


def summer_sophora(scope, rng, bark, twig, leaf_mats, scale=1., overhang_se=False,
                   *, distant=False):
    """Spreading summer crown. Optional high limb reaches toward local +X, -Y."""
    rand = rng.uniform
    last = _trunk(scope, rng, bark, scale, rand(2.77,3.23)*scale)
    origin = last
    sprigs = _Sprigs(Random(rng.getrandbits(32)), twig, leaf_mats)
    phase = rng.random()*tau
    # A slightly eccentric crown leaves occasional daylight between neighbours.
    shape = .96+.19*sin(phase*3)
    tilt = .24*cos(phase*2)
    limbs = 7 if distant else 10
    for i in range(limbs):
        a = phase+2.40*i+rand(-.29,.29)
        h = (i+.5)/limbs
        joint = _offset(origin, .38*a, .27*scale, scale*(.08+(3.8+tilt*2.9)*h))
        joint = (joint[0]+.78*h*sin(phase),joint[1]+.49*h*cos(phase),joint[2])
        scope.cylinder(last, joint, (.13-.085*h)*scale, bark, 7, r2=(.119-.086*h)*scale)
        last = joint
        extent = shape*scale*(1.91-.97*h)*rand(.77,1.15)
        elbow = _offset(joint, a+.36, extent*.51, scale*rand(.46,.89))
        fork = _offset(elbow, a-.26, extent*.54, scale*rand(.07,.52))
        scope.cylinder(joint, elbow, (.10-.05*h)*scale, bark, 6, r2=.057*scale)
        scope.cylinder(elbow, fork, .058*scale, twig, 5, r2=.042*scale)
        sprigs.plume(fork, scale*rand(.82,1.23), a, 7 if distant else 13,
                     n=4 if distant else 6, floor=2.7)
        for s in ((-1,1) if distant else (-1,0,1)):
            b = a+s*rand(.52,1.21)
            tip = _offset(fork,b,extent*rand(.47,.92),scale*rand(-.2,1.05))
            scope.cylinder(fork,tip,.038*scale,twig,5,r2=.012*scale)
            sprigs.plume(tip, scale*rand(.88,1.29), b, 6 if distant else 12,
                         n=4 if distant else 6, floor=2.7)
    if overhang_se:
        # Broad old limbs above a road. Distinct offsets keep the outer
        # forks off the trunk silhouette when seen from the carriageway.
        for dx, dy, z in ((6.4,-3.6,5.7),(5.3,-5.0,6.2),(4.9,-7.15,6.0),(3.2,-5.9,5.52)):
            p = origin
            for j, f in enumerate((.31,.60,.82,1.)):
                q = (dx*f+.39*sin(f*5),dy*f+.19*cos(f*6),z-(1.-f)*1.12)
                scope.cylinder(p,q,.119-.024*j,bark,7,r2=.095-.024*j)
                p = q
                if not j:
                    continue
                for k in range(4):
                    a = k*1.66+rand(-.32,.32)
                    tip = _offset(p,a,rand(.52,1.21),rand(-.28,.60))
                    scope.cylinder(p,tip,.033,twig,5,r2=.009)
                    sprigs.plume(tip, rand(.53,.82), a, 22, n=11, floor=4.69, blade=.58)
                    # Feathery sunlit tips break up the edge of the nearest bough.
                    if k in (0,2):
                        tuft = _offset(tip,a,.57,-.26)
                        sprigs.twig_to(tip,tuft,.012)
                        sprigs.plume(tuft,.38,a,12,n=8,floor=4.60,blade=.74)
    sprigs.flush(scope)


def winter_street_tree(scope, rng, bark, twig, scale=1., *, fine_branches=False,
                       trunk_sides=9, lime=None):
    """Pollarded broadleaf: staggered leaders with open fine tracery."""
    r = rng.uniform
    rings = [] if trunk_sides != 9 or lime is not None else None
    fork = _trunk(scope,rng,bark,scale,r(2.63,3.18)*scale, sides=trunk_sides, lime=lime, rings=rings)
    seed = rng.getrandbits(32)
    shoots = _Sprigs(Random(seed),twig)
    fine = _Sprigs(Random(seed+1), twig) if fine_branches else None
    a0 = rng.random()*tau
    last = fork
    for i in range(7):
        a = a0+2.4*i+r(-.25,.25)
        joint = _offset(fork,a*.13,.12*scale,(.15+.34*i)*scale)
        if rings is None:
            scope.cylinder(last,joint,.132-.012*i,bark,7,r2=.116-.011*i)
        else:
            rings.append((joint,(.123-.012*i)*scale,bark))
        last = joint
        upper = joint
        for j in range(3):
            b = a+r(-.47,.52)
            mid = _offset(upper,b,r(.40,1.04)*scale,r(.72,1.42)*scale)
            scope.cylinder(upper,mid,(.086-.025*j)*scale,bark,6,r2=(.06-.024*j)*scale)
            upper = mid
            for side in (-1,1):
                c = b+r(.46,1.46)*side
                bud = _offset(mid,c,r(.37,.97)*scale,r(.28,1.2)*scale)
                scope.cylinder(mid,bud,.031*scale,twig,5,r2=.011*scale)
                for k in range(3):
                    d = c+(k-1)*.92
                    tip = _offset(bud,d,r(.23,.69)*scale,r(.23,.86)*scale)
                    shoots.twig_to(bud,tip,.016*scale)
                    for sign in (-1,1):
                        end = _offset(tip,d+sign*.67,r(.13,.33)*scale,r(.16,.51)*scale)
                        shoots.twig_to(tip,end,.010*scale)
                        for e in (-.67,.71):
                            shoots.twig_to(end,_offset(end,d+e+sign*.91,
                                                       r(.12,.32),r(.13,.35)),.0058*scale)
                        if fine:
                            # Long unpruned tips for close winter views. Use a separate
                            # stream so distant and detailed trees share a silhouette.
                            rand = fine.rng.uniform
                            axis = d + sign*rand(.18, .83)
                            shoot = _offset(end, axis, rand(.21,.62)*scale, rand(.14,.47)*scale)
                            fine.twig_to(end, shoot, .012*scale)
                            for offset in (-1., 0., .87):
                                bud_tip = _offset(shoot, axis+offset, rand(.10,.32)*scale,
                                                  rand(.09,.33)*scale)
                                fine.twig_to(shoot, bud_tip, .006*scale)
    if rings is not None:
        _stem_mesh(scope, rings, trunk_sides, bark)
    shoots.flush(scope)
    if fine:
        fine.flush(scope)


def evergreen_cypress(scope, rng, bark, pine_mats, height=8.2, radius=1.55):
    """Layered dark windbreak, narrowing to an off-axis leader."""
    sprigs = _Sprigs(rng,bark,pine_mats)
    top = (rng.uniform(-.21,.21),rng.uniform(-.16,.16),height-.32)
    scope.cylinder((0.,0.,0.), (0.,0.,.85), .146,bark,8,r2=.109)
    scope.cylinder((0.,0.,.85),top,.11,bark,7,r2=.024)
    for i in range(11):
        t = i/11
        axis = (top[0]*t,top[1]*t,.85+(top[2]-.85)*t)
        width = radius*(1.-.69*t)*rng.uniform(.90,1.14)
        # The hanging inner fans carry the darker old growth. Fine shoots
        # remain fully open around them and brighter towards the branch ends.
        for sector in range(9):
            a = tau*sector/9 + i*2.4 + rng.uniform(-.13,.13)
            d = width*rng.uniform(.57,.91)
            tip = _offset(axis,a,d,rng.uniform(-.46,.26)*d)
            elbow = _offset(axis,a,.43*d,rng.uniform(.24,.50)*d)
            wing = rng.uniform(.34,.57)*d
            points = [axis, _offset(elbow,a-1.57,wing,-.18*d),elbow,
                      _offset(elbow,a+1.57,wing,-.09*d),tip]
            i0 = len(sprigs.v)
            sprigs.v.extend(points)
            sprigs.f.extend(tuple(i0+k for k in tri) for tri in
                            ((0,1,2),(0,2,3),(1,4,2),(2,4,3)))
            sprigs.m.extend(rng.choices(pine_mats,k=4))
        for j in range(5):
            a = 1.77*i+j*tau/5+rng.uniform(-.13,.13)
            end = _offset(axis,a,.53*width,rng.uniform(.04,.49))
            sprigs.twig_to(axis,end,.035)
            sprigs.plume(end,.61*width+.12,a,7,n=6,up=.42,blade=.70)
    sprigs.plume(top,.44,0.,8,n=5,up=.60)
    sprigs.flush(scope)


def hedge_fringe(scope, rng, twig, leaf_mats, length, depth, height):
    """Fine shoots growing out of a clipped hedge core centred on local Y=0."""
    sprigs = _Sprigs(rng,twig,leaf_mats)
    count = max(1,round(length/.18))
    for i in range(count):
        x = length*(i+rng.uniform(.28,.72))/count
        for y,z,a in ((-.46*depth,height*.53,-1.57),(-.43*depth,height*.93,-1.57),
                      (rng.uniform(-.24,.42)*depth,height*.97,1.57)):
            sprigs.plume((x,y,z),rng.uniform(.19,.30),a,4,n=4,up=.34)
    # Wrap both end faces as well as the long edge. The first end cap is
    # especially prominent when looking down the verge from the junction.
    for tip, a in ((.012,tau/2),(length-.012,0.)):
        for j in range(max(3,round(depth/.12))):
            y = rng.uniform(-.46,.46)*depth
            for k in range(max(2,round(height/.12))):
                z = rng.uniform(.12,.98)*height
                sprigs.plume((tip,y,z),rng.uniform(.17,.31),a,6,n=5,up=.27,floor=.02)
    sprigs.flush(scope)
