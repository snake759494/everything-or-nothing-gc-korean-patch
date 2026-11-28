def decompress(d, p=0):
    flags=d[p]; assert d[p+1]==0xfb, hex(d[p+1])
    p+=2
    if flags&0x80: size=int.from_bytes(d[p:p+4],'big'); p+=4
    else: size=int.from_bytes(d[p:p+3],'big'); p+=3
    if flags&1: p+= 4 if flags&0x80 else 3
    out=bytearray()
    while True:
        b0=d[p]
        if b0<0x80:
            b1=d[p+1];p+=2;lit=b0&3;cl=((b0>>2)&7)+3;off=((b0&0x60)<<3)+b1+1
        elif b0<0xc0:
            b1,b2=d[p+1],d[p+2];p+=3;lit=b1>>6;cl=(b0&0x3f)+4;off=((b1&0x3f)<<8)+b2+1
        elif b0<0xe0:
            b1,b2,b3=d[p+1],d[p+2],d[p+3];p+=4;lit=b0&3;cl=((b0&0x0c)<<6)+b3+5;off=((b0&0x10)<<12)+(b1<<8)+b2+1
        elif b0<0xfc:
            lit=((b0&0x1f)<<2)+4;p+=1;out+=d[p:p+lit];p+=lit;continue
        else:
            lit=b0&3;p+=1;out+=d[p:p+lit];p+=lit;break
        out+=d[p:p+lit];p+=lit
        s=len(out)-off
        for i in range(cl): out.append(out[s+i])
    return bytes(out),size,p
