"""Factor 5 VID1 container (007 EoN GC): parse / rebuild."""
import struct
def chunks(d):
    """yield top-level chunks after HEAD: (tag, off, size)"""
    hoff=struct.unpack('>I',d[4:8])[0];hsz=struct.unpack('>I',d[hoff+4:hoff+8])[0]
    p=hoff+hsz;out=[]
    while p+8<=len(d):
        tag=d[p:p+4];sz=struct.unpack('>I',d[p+4:p+8])[0]
        if sz==0: break
        out.append((tag,p,sz));p+=sz
    return hoff,hsz,out
def fram_children(d,p,sz):
    """FRAM: 8 hdr + 24 bytes? then children"""
    q=p+0x20;res=[]
    while q<p+sz:
        tag=d[q:q+4];s=struct.unpack('>I',d[q+4:q+8])[0]
        if s==0: break
        res.append((tag,q,s));q+=s
    return res
class BR:
    def __init__(s,b,pos=0): s.b=b;s.p=pos
    def r(s,n):
        v=0
        for _ in range(n):
            v=(v<<1)|((s.b[s.p>>3]>>(7-(s.p&7)))&1);s.p+=1
        return v
def parse_hdr(pkt):
    """pkt = VIDD body after 4-byte prefix. returns dict incl. header bit length (before align) and payload byte offset"""
    b=BR(pkt);h={}
    h['ign']=b.r(16);h['type']=b.r(2);h['ext']=b.r(1);e=[]
    if h['ext']:
        sp=b.r(1);e.append((1,sp))
        if sp: e.append((4,b.r(4)))
        eq=b.r(1);e.append((1,eq))
        assert not eq
        e.append((2,b.r(2)))
    h['extbits']=e
    h['round']=b.r(1);h['dc']=b.r(3);h['q']=b.r(5)
    if h['type']!=0: h['fwd']=b.r(3)
    if h['type']==2: h['bwd']=b.r(3)
    h['tc']=b.r(32)
    h['hdrbits']=b.p
    if h['type']==3: h['payload']=None
    else: h['payload']=(b.p+7)//8
    return h
