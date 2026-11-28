import struct
def parse(b):
    n=struct.unpack('>I',b[0x24:0x28])[0];keys=struct.unpack('>I',b[0x2c:0x30])[0]
    p=0x30;out=[]
    for i in range(n):
        k=None
        if keys:
            e=b.index(b'\0',p);k=b[p:e];p=e+1
        h=b[p:p+4];e=b.index(b'\0',p+4);out.append([k,h,b[p+4:e].decode('utf8')]);p=e+1
    return b[:0x30],out,b[p:]
def build(hdr,ents,tail):
    o=bytearray(hdr)
    for k,h,v in ents:
        if k is not None: o+=k+b'\0'
        o+=h+v.encode('utf8')+b'\0'
    return bytes(o)+tail
