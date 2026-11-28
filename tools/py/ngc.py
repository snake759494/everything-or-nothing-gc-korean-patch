import struct
from refpack import decompress
class NGC:
    def __init__(s,d):
        s.d=d
        s.hdr=struct.unpack('>6I',d[:24])
        ng=s.hdr[3]
        s.groups=[list(struct.unpack('>6I',d[24+g*24:48+g*24])) for g in range(ng)]
        s.secs=[]
        p=0x60
        for g in s.groups:
            for i in range(g[1]):
                q=g[0]+i*24 if False else None
        # section entries contiguous from hdr[4], count hdr[5]
        for i in range(s.hdr[5]):
            o=s.hdr[4]+i*24
            nm=d[o:o+8][::-1].rstrip(b'\0').decode()
            sc,sz,off,asz=struct.unpack('>fIII',d[o+8:o+24])
            s.secs.append([nm,sc,sz,off,asz])
        # group data
        pos=(s.hdr[4]+s.hdr[5]*24+0x7ff)&~0x7ff
        s.gdata=[];s.gpos=[]
        for g in s.groups:
            s.gpos.append(pos)
            if g[5]==0 or g[5]==0x20000 and d[pos+1]!=0xfb:
                raw=d[pos:pos+g[2]];clen=g[3]
            else:
                raw,_,e=decompress(d,pos);clen=e-pos
            s.gdata.append(bytearray(raw))
            pos=(pos+clen+0x7ff)&~0x7ff
        s.end=pos
    def group_secs(s):
        r=[];i=0
        for gi,g in enumerate(s.groups):
            idx=(g[0]-s.hdr[4])//24
            r.append(list(range(idx,idx+g[1])))
        return r
    def sec(s,name):
        gs=s.group_secs()
        for gi,l in enumerate(gs):
            for i in l:
                if s.secs[i][0]==name: return gi,i

def _al(x,a): return (x+a-1)&~(a-1)
def write(n, newsecs, compress):
    """newsecs: {section_index: bytes} replacements. returns new file bytes"""
    d=n.d
    hdr=bytearray(d[:(n.hdr[4]+n.hdr[5]*24)])
    gs=n.group_secs()
    blobs=[]
    for gi,(g,idxs) in enumerate(zip(n.groups,gs)):
        changed=any(i in newsecs for i in idxs)
        if not changed:
            pos=n.gpos[gi]
            clen=g[3] if True else 0
            raw_len=g[3]
            blobs.append((g[:],d[pos:pos+g[3]]))
            continue
        data=bytearray();off=0
        for i in idxs:
            nm,sc,sz,o,asz=n.secs[i]
            b=newsecs[i] if i in newsecs else bytes(n.gdata[gi][o:o+sz])
            nsz=len(b);nasz=_al(nsz,0x20)
            data+=b+bytes(nasz-nsz)
            n.secs[i]=[nm,sc,nsz,off,nasz];off+=nasz
        g2=g[:]
        g2[2]=_al(len(data),0x800)
        if g[5] in (0,0x20000) and d[n.gpos[gi]+1]!=0xfb:
            payload=bytes(data);g2[3]=len(data)
        else:
            payload=compress(bytes(data));g2[3]=len(payload)
        blobs.append((g2,payload))
    # write tables
    for gi,(g2,_) in enumerate(blobs):
        struct.pack_into('>6I',hdr,24+gi*24,*g2)
    for i,(nm,sc,sz,o,asz) in enumerate(n.secs):
        struct.pack_into('>fIII',hdr,n.hdr[4]+i*24+8,sc,sz,o,asz)
    out=bytearray(hdr);out+=bytes(_al(len(out),0x800)-len(out))
    for g2,p in blobs:
        out+=p;out+=bytes(_al(len(out),0x800)-len(out))
    return bytes(out)
