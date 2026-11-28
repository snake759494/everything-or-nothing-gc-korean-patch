import numpy as np
from numba import njit
@njit(cache=True)
def _comp(src, out, depth):
    n=src.shape[0]
    HB=1<<16
    head=np.full(HB,-1,np.int64)
    prev=np.full(n,-1,np.int64)
    o=0;i=0;lit_start=0
    while i<n:
        bl=0;bo=0
        if i+3<=n:
            h=((src[i]<<8)^(src[i+1]<<4)^src[i+2])&(HB-1)
            j=head[h];d=0
            while j>=0 and d<depth:
                off=i-j
                if off>131072: break
                if src[j]==src[i] and src[j+bl]==src[i+bl] if j+bl<n and i+bl<n else False:
                    l=0;mx=min(1028,n-i)
                    while l<mx and src[j+l]==src[i+l]: l+=1
                    ok=False
                    if l>=3 and off<=1024: ok=True
                    elif l>=4 and off<=16384: ok=True
                    elif l>=5: ok=True
                    if ok and l>bl: bl=l;bo=off
                    if bl==mx: break
                j=prev[j];d+=1
        if bl>=3:
            # flush literals so that remainder <=3
            lit=i-lit_start
            while lit>3:
                k=min(112,lit&~3)
                out[o]=0xE0|((k>>2)-1);o+=1
                for t in range(k): out[o+t]=src[lit_start+t]
                o+=k;lit_start+=k;lit-=k
            off=bo-1;l=bl
            if l<=10 and bo<=1024:
                out[o]=((off>>3)&0x60)|((l-3)<<2)|lit;out[o+1]=off&0xff;o+=2
            elif l<=67 and bo<=16384:
                out[o]=0x80|(l-4);out[o+1]=(lit<<6)|(off>>8);out[o+2]=off&0xff;o+=3
            else:
                out[o]=0xC0|((off>>16)<<4)|(((l-5)>>8)<<2)|lit;out[o+1]=(off>>8)&0xff;out[o+2]=off&0xff;out[o+3]=(l-5)&0xff;o+=4
            for t in range(lit): out[o+t]=src[lit_start+t]
            o+=lit
            # insert hashes
            e=i+bl
            while i<e:
                if i+3<=n:
                    h=((src[i]<<8)^(src[i+1]<<4)^src[i+2])&(HB-1)
                    prev[i]=head[h];head[h]=i
                i+=1
            lit_start=i
        else:
            if i+3<=n:
                h=((src[i]<<8)^(src[i+1]<<4)^src[i+2])&(HB-1)
                prev[i]=head[h];head[h]=i
            i+=1
    lit=n-lit_start
    while lit>3:
        k=min(112,lit&~3)
        out[o]=0xE0|((k>>2)-1);o+=1
        for t in range(k): out[o+t]=src[lit_start+t]
        o+=k;lit_start+=k;lit-=k
    out[o]=0xFC|lit;o+=1
    for t in range(lit): out[o+t]=src[lit_start+t]
    o+=lit
    return o
def compress(data, depth=48):
    src=np.frombuffer(bytes(data),np.uint8).astype(np.int64)
    out=np.zeros(len(data)+len(data)//50+1024,np.uint8)
    o=_comp(src,out,depth)
    n=len(data)
    hdr=bytes([0x10,0xfb])+n.to_bytes(3,'big') if n<(1<<24) else bytes([0x90,0xfb])+n.to_bytes(4,'big')
    return hdr+out[:o].tobytes()
