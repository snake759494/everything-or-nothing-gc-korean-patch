import struct
from PIL import Image
def _c565(c): return ((c>>11)*255//31,((c>>5)&63)*255//63,(c&31)*255//31)
def dec_block(b):
    c0,c1=struct.unpack('>HH',b[:4]);p0,p1=_c565(c0),_c565(c1)
    if c0>c1: pal=[p0+(255,),p1+(255,),tuple((2*a+b_)//3 for a,b_ in zip(p0,p1))+(255,),tuple((a+2*b_)//3 for a,b_ in zip(p0,p1))+(255,)]
    else: pal=[p0+(255,),p1+(255,),tuple((a+b_)//2 for a,b_ in zip(p0,p1))+(255,),(0,0,0,0)]
    px=[]
    for r in range(4):
        v=b[4+r]
        px.append([pal[(v>>(6-2*i))&3] for i in range(4)])
    return px
def decode(d,w,h):
    im=Image.new('RGBA',(w,h));P=im.load();o=0
    for ty in range(0,h,8):
        for tx in range(0,w,8):
            for sb in range(4):
                bx=tx+(sb&1)*4;by=ty+(sb>>1)*4
                px=dec_block(d[o:o+8]);o+=8
                for y in range(4):
                    for x in range(4):
                        if bx+x<w and by+y<h: P[bx+x,by+y]=px[y][x]
    return im
import struct as _s
FMT={0:'I4',1:'I8',2:'IA4',3:'IA8',4:'RGB565',5:'RGB5A3',6:'RGBA8',14:'CMPR'}
import numpy as _np
def _to565(c): 
    r,g,b=[int(round(x)) for x in c]
    return ((r*31+127)//255)<<11|((g*63+127)//255)<<5|((b*31+127)//255)
def enc_block(px):
    """px: 16x3 float array -> 8 bytes (4-color opaque)"""
    m=px.mean(0);d=px-m
    if (d**2).sum()<1e-6:
        c=_to565(m);return _s.pack('>HH',c,c)+b'\0\0\0\0'
    u,s,vt=_np.linalg.svd(d,full_matrices=False);ax=vt[0]
    t=d@ax;lo=m+ax*t.min();hi=m+ax*t.max()
    c0=_to565(_np.clip(hi,0,255));c1=_to565(_np.clip(lo,0,255))
    if c0<c1: c0,c1=c1,c0
    if c0==c1:
        return _s.pack('>HH',c0,c1)+b'\0\0\0\0'
    p0=_np.array(_c565(c0),float);p1=_np.array(_c565(c1),float)
    pal=_np.array([p0,p1,(2*p0+p1)/3,(p0+2*p1)/3])
    idx=((px[:,None,:]-pal[None])**2).sum(2).argmin(1)
    out=_s.pack('>HH',c0,c1)
    for r in range(4):
        v=0
        for i in range(4): v=(v<<2)|int(idx[r*4+i])
        out+=bytes([v])
    return out
def encode(im):
    a=_np.asarray(im.convert('RGB'),float);h,w,_=a.shape;out=bytearray()
    for ty in range(0,h,8):
        for tx in range(0,w,8):
            for sb in range(4):
                bx=tx+(sb&1)*4;by=ty+(sb>>1)*4
                out+=enc_block(a[by:by+4,bx:bx+4].reshape(16,3))
    return bytes(out)
