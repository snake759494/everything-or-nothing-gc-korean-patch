import struct,os,re,shutil,sys
ROOT='D:/gc/007_에브리띵오어낫띵/'
DISC=1459978240
def build(orig, repl, out):
    """repl: {fst_path: local_file}"""
    f=open(orig,'rb');boot=f.read(0x440)
    fo,fs=struct.unpack('>II',boot[0x424:0x42c]);f.seek(fo);fst=bytearray(f.read(fs))
    n=struct.unpack_from('>I',fst,8)[0];strt=n*12
    def name(i):
        o=struct.unpack_from('>I',fst,i*12)[0]&0xffffff;e=fst.index(b'\0',strt+o);return fst[strt+o:e].decode('latin1')
    ent={}
    def walk(i,end,pre):
        while i<end:
            if fst[i*12]==1:
                nx=struct.unpack_from('>I',fst,i*12+8)[0];walk(i+1,nx,pre+name(i)+'/');i=nx
            else: ent[pre+name(i)]=(i,)+struct.unpack_from('>II',fst,i*12+4);i+=1
    walk(1,n,'')
    order=sorted(ent.items(),key=lambda kv:kv[1][1])
    pos=order[0][1][1];plan=[];newoff={}
    for p,(i,off,sz) in order:
        src=repl.get(p);nsz=os.path.getsize(src) if src else sz
        struct.pack_into('>II',fst,i*12+4,pos,nsz);plan.append((pos,p,src,off,nsz));newoff[p]=pos
        pos=(pos+nsz+3)&~3
    end=pos
    assert end<=DISC,('too big',hex(end),hex(end-DISC))
    # DLF
    dl=repl.get('boot.dlf') or None
    dlf=bytearray(open(ROOT+'work/ext/files/boot.dlf','rb').read())
    txt=dlf.decode('latin1')
    def sub(m):
        B=chr(92);p=m.group(2).replace('C:'+B+'BOND09'+B+'Assets'+B,'').replace(B,'/')
        if p in newoff: return '0x%08x,"%s"'%(newoff[p],m.group(2))
        return m.group(0)
    txt2=re.sub(r'0x([0-9a-f]{8}),"(C:[^"]+)"',sub,txt)
    txt2=txt2.replace('0x57057fec,""','0x%08x,""'%end)
    dlf2=txt2.encode('latin1');assert len(dlf2)==len(dlf)
    o=open(out,'wb')
    f.seek(0);o.write(f.read(order[0][1][1]))
    o.seek(fo);o.write(fst)
    for pos,p,src,off,sz in plan:
        o.seek(pos)
        if p=='boot.dlf': o.write(dlf2)
        elif src:
            with open(src,'rb') as g: shutil.copyfileobj(g,o,16<<20)
        else:
            f.seek(off);rem=sz
            while rem:
                c=f.read(min(rem,16<<20));o.write(c);rem-=len(c)
    o.truncate(DISC);o.close()
    print('iso end',hex(end),'free',DISC-end)
if __name__=='__main__':
    import glob
    repl={}
    for x in glob.glob(ROOT+'work/out/**/*',recursive=True):
        if os.path.isfile(x): repl[os.path.relpath(x,ROOT+'work/out').replace(chr(92),'/')]=x
    print(len(repl),'replaced')
    build(ROOT+'work/orig.iso',repl,sys.argv[1])
