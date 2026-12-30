from r5 import *
samples=[
 ('H01','Q56-BN-F',-13054.,14061.,.25,11.17),
 ('H01','Q56-BN-R',-13048.,14043.,-6.73,14.51),
 ('H03','Q56-TF-F',-13773.5,15630.95,162.,9.49),
 ('H03','Q56-TF-R',-13746.74,15639.20,162.,9.49),
 ('C09','Q55-KA-F',-1308.5,6706.5,-122.,14.),
 ('C09','Q55-KA-R',-1301.,6707.,-122.,16.)]
def make():
    out={}
    for c,r,x,y,a,b in samples:
        v=read(A/'evidence-extra.json')[c][0].copy()
        v.update(id='Audit_'+r.replace('-','_'),reference=r,kind='estimate05',eye=[x,y,2.36],target=[x+50*math.cos(math.radians(a)),y+50*math.sin(math.radians(a)),2.36+50*math.tan(math.radians(b))])
        out.setdefault(c,[]).append(v)
    save(A/'late.json',out)
if __name__=='__main__':make()
