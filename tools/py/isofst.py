import struct
def read_fst(isof):
    iso=open(isof,'rb')
    boot=iso.read(0x440);fo,fs=struct.unpack('>II',boot[0x424:0x42c]);iso.seek(fo);fst=iso.read(fs)
    n=struct.unpack_from('>I',fst,8)[0];strt=n*12
    def name(i):
        o=struct.unpack_from('>I',fst,i*12)[0]&0xffffff;e=fst.index(b'\0',strt+o);return fst[strt+o:e].decode('latin1')
    paths={}
    def walk(i,end,pre):
        while i<end:
            if fst[i*12]==1:
                nx=struct.unpack_from('>I',fst,i*12+8)[0];walk(i+1,nx,pre+name(i)+'/');i=nx
            else: paths[pre+name(i)]=struct.unpack_from('>II',fst,i*12+4);i+=1
    walk(1,n,'')
    return paths,boot
