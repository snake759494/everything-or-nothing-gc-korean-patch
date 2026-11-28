import struct
from capstone import Cs,CS_ARCH_PPC,CS_MODE_32,CS_MODE_BIG_ENDIAN
class DOL:
    def __init__(s,d):
        s.d=d;s.secs=[]
        for i in range(18):
            off=struct.unpack('>I',d[i*4:i*4+4])[0];addr=struct.unpack('>I',d[0x48+i*4:0x4c+i*4])[0];sz=struct.unpack('>I',d[0x90+i*4:0x94+i*4])[0]
            if sz: s.secs.append((off,addr,sz,i<7))
    def a2o(s,a):
        for off,addr,sz,t in s.secs:
            if addr<=a<addr+sz: return off+a-addr
    def o2a(s,o):
        for off,addr,sz,t in s.secs:
            if off<=o<off+sz: return addr+o-off
    def text(s):
        return [(off,addr,sz) for off,addr,sz,t in s.secs if t]
    def refs(s,target):
        """find lis/addi or lis/ori pairs loading target (within 16 instr)"""
        hi=(target+0x8000)>>16;lo=target&0xffff;hi2=target>>16;res=[]
        for off,addr,sz in s.text():
            w=struct.unpack('>%dI'%(sz//4),s.d[off:off+sz])
            for i,x in enumerate(w):
                if x>>26==15 and (x>>16)&31==0:  # lis
                    imm=x&0xffff;r=(x>>21)&31
                    for j in range(i+1,min(i+24,len(w))):
                        y=w[j];op=y>>26
                        if op in (14,24,32,34,36,38,40,44,48,50,52,54) and (y>>16)&31==r and (y&0xffff)==lo:
                            if (op==24 and imm==hi2) or (op!=24 and imm==hi): res.append(addr+j*4)
        return res
def dis(d,addr,n=40):
    D=DOL(d);o=D.a2o(addr);md=Cs(CS_ARCH_PPC,CS_MODE_32|CS_MODE_BIG_ENDIAN)
    return [(i.address,i.mnemonic,i.op_str) for i in md.disasm(d[o:o+n*4],addr)]
