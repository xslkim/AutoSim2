"""Local preview horizon beyond the actual G6 road end. No cross-tile merge."""


def build_context(ir, root):
    tar = ir.mat("G6B_CTX_Road", "#494b51", kind="asphalt", rough=.85)
    wall = ir.mat("G6B_CTX_Wall", "#99968e", rough=.82)
    sky = ir.mat("G6B_CTX_Window", "#68747d", kind="facade_glass", rough=.32)
    root.box((3.65,230.,-1.33),(31.3,48.,2.66),tar)
    for x in (-11.7,5.9,18.97):
        root.box((x,230.,.39),(.34,48.,.78),wall)
    for x, y, h in ((-37.,220.,13.),(-46.,234.,17.),(41.,224.,23.)):
        root.box((x,y,h*.5-2.6),(17.,13.,h),wall)
        for i in range(1,int(h/3.)):
            root.box((x,y-6.55,3.*i-2.6),(15.,.13,1.44),sky)
    root.box((3.,230.,-2.78),(116.,44.,.36),wall)
