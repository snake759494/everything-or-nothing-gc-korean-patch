import struct
def parse(r):
    n=struct.unpack('>I',r[:4])[0]
    ents=[]
    for i in range(n):
        no,off,sz,h=struct.unpack('>IIII',r[0x10+i*16:0x20+i*16])
        nm=r[no:r.index(b'\0',no)].decode()
        ents.append([nm,h,bytes(r[off:off+sz])])
    return ents,bytes(r[4:0x10])
def build(ents,hdr_rest):
    n=len(ents)
    p=(0x10+n*16+0xf)&~0xf
    body=bytearray();offs=[]
    for nm,h,data in ents:
        offs.append(p+len(body));body+=data
        while (p+len(body))%0x10: body.append(0)
    # original aligns to 0x20? keep
    namebase=p+len(body)
    names=bytearray();noffs=[]
    for nm,h,data in ents: noffs.append(namebase+len(names));names+=nm.encode()+b'\0'
    out=bytearray(struct.pack('>I',n)+hdr_rest)
    for i,(nm,h,data) in enumerate(ents): out+=struct.pack('>IIII',noffs[i],offs[i],len(data),h)
    out+=bytes(p-len(out))+body
    out+=bytes(namebase-len(out))+names
    while len(out)%0x10: out.append(0)
    return bytes(out)
