"""Local geometric calibration only. No image exports. No inference about scene depth."""
import math
import cv2 as cv
import numpy as np
from scipy.optimize import least_squares
import beijing_polish as p

def rmat(h, a):
    h, a = map(math.radians, (h, a))
    return np.array([[np.cos(h), -np.sin(h), 0],
                     [np.sin(h)*np.sin(a), np.cos(h)*np.sin(a), -np.cos(a)],
                     [np.sin(h)*np.cos(a), np.cos(h)*np.cos(a), np.sin(a)]])

def features(c):
    data = cv.imdecode(np.fromfile(p.refs()[c['reference']]['src'], np.uint8), cv.IMREAD_GRAYSCALE)
    assert data.shape[::-1] == tuple(c['frame_wh'])
    pts, d = cv.SIFT_create(contrastThreshold=.016).detectAndCompute(data, None)
    return np.array([k.pt for k in pts]), d

def cal(code, wide=None):
    cv.setRNGSeed(26)
    cams = [c for c in p.cameras(code) if c['id'].endswith(('axis','facade') if wide is None else ('facade','detail_03'))]
    assert cams[0]['eye'] == cams[1]['eye']
    a, b = map(features, cams)
    pairs = []
    for m, n in cv.BFMatcher().knnMatch(a[1], b[1], k=2):
        u, v = a[0][m.queryIdx], b[0][m.trainIdx]
        if m.distance >= n.distance*(.81 if wide is None else .77):
            continue
        if wide is None and (u[0]-v[0])*(1 if code=='H01' else -1) <= 200:
            continue
        if any(x[1] < 80 or x[1] > .805*c['frame_wh'][1] for c,x in zip(cams,(u,v))):
            continue
        pairs.append((u,v))
    pts = np.array(pairs)
    wh = np.array([c['frame_wh'] for c in cams])
    _, inliers = cv.findHomography(pts[:,0], pts[:,1], cv.RANSAC, 3.)
    # Spatial split of consistent correspondences. Estimate on 3/4 of the cells.
    uv = pts[inliers.ravel().astype(bool)]
    hold = ((uv[:,0,0]//83 + 2*(uv[:,0,1]//83)) % 4 == 1)
    m = uv - wh/2
    pars = []
    for c in cams:
        x,y,z = np.subtract(c['target'], c['eye'])
        pars.extend([math.degrees(math.atan2(x,y)), math.degrees(math.atan2(z,math.hypot(x,y)))])
    def err(v, reg=False):
        deg,y,p1,p2 = v
        h1 = deg if wide is None else (86. if reg else wide)
        f, g = wh[:,0]/2/np.tan(np.deg2rad([h1,deg])/2)
        out = np.c_[m[:,0], np.full(len(m),f)]@rmat(0,p1)@rmat(y,p2).T
        return out[:,:2]/out[:,2:]*g-m[:,1]
    init = np.array([cams[1]['hfov'], pars[2]-pars[0], pars[1], pars[3]])
    spread = np.array([20,5,5,5] if wide is None else [16,2,.04,2])
    sol = least_squares(lambda v:err(v)[~hold].ravel(), init, loss='soft_l1',
                        bounds=(init-spread,init+spread))
    if hold.sum()<20 or not sol.success:
        raise ValueError('Insufficient agreement for '+code)
    def med(e):
        return float(np.median(np.linalg.norm(e[hold],axis=1)))
    locked = init.copy()
    locked[0] = round(sol.x[0],1)
    result = dict(images=[c['reference'] for c in cams], matches=len(pts), inliers=len(m),
                  held_matches=int(hold.sum()), fields=['hfov2','delta_heading','pitch1','pitch2'],
                  registered=init.tolist(), estimate=sol.x.tolist(), hfov1=wide or locked[0],
                  test_fov=locked[0], median_px_registered=med(err(init,True)), median_px_locked_angles=med(err(locked)),
                  median_px_fit=med(err(sol.x)))
    print(result)
    return result

if __name__=='__main__':
    results={k:cal(k) for k in p.JOBS}
    results['detail']=cal('H03',results['H03']['test_fov'])
    p.save(p.QA/'building-study/lens.json',results)

