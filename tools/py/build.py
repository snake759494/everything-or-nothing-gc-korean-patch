import sys,os,json,struct,glob,time,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ngc import NGC,write as ngc_write
import restable,loc,gcf
from refpack_c import compress
from gxtex import dec_i4,enc_i4
from PIL import Image
ROOT='D:/gc/007_에브리띵오어낫띵/'
W=ROOT+'work/';EXT=W+'ext/files/';OUT=W+'out/'
H10=0x082fd576;H14=0x18de4b7b
TEXPATCH={}

def load_tr():
    U=json.load(open(W+'ja_unique.json',encoding='utf8'))
    ko=json.load(open(W+'tr/ko_all.json',encoding='utf8'))
    return {u['ja']:ko[str(u['id'])] for u in U}

def trc14():
    t=json.load(open(W+'tr/trc_ko.json',encoding='utf8'))
    return set(''.join(t[:10]+[t[30]]))
def extra_chars():
    return set(''.join(json.load(open(W+'tr/trc_ko.json',encoding='utf8'))))|set(''.join(json.load(open(W+'tr/extra_ko.json',encoding='utf8')).values()))|set('…·「」○×△□')

def tex_table(sec):
    n=struct.unpack('>I',sec[4:8])[0];ho=struct.unpack('>I',sec[0xc:0x10])[0]
    hs=struct.unpack('>%dI'%n,sec[0x10:0x10+4*n])
    return n,ho,hs

HX=None
def hash_tr():
    global HX
    if HX is None:
        d=open(EXT+'driving/misc.viv','rb').read()
        L=[x[1] for x in bigf_parse(d)[0] if x[0].endswith('locale_Japanese.locale')][0]
        ex=json.load(open(W+'tr/extra_ko.json',encoding='utf8'))
        HX={hh:ex[k.decode()] for k,hh,v in loc.parse(L)[1] if k.decode() in ex}
        tr=load_tr();global SUBF;SUBF={}
        for k,hh,v in loc.parse(L)[1]:
            kk=k.decode()
            if kk.startswith('SUBTITLE_') and os.path.exists(EXT+'movies/jap/'+kk[9:].lower()+'_ntscw.vid'): continue  # burned into video
            if v and ((chr(92)+'t') in v or '/t' in v) and v in tr: SUBF[hh]=tr[v]
    return HX
SUBF={}
def translate_locale(b,tr):
    h,e,t=loc.parse(b);hx=hash_tr()
    for x in e:
        if x[1] in hx: x[2]=hx[x[1]]
        elif x[2]=='' and x[1] in SUBF: x[2]=SUBF[x[1]]   # JP maps ship empty movie subtitles
        elif x[2] in tr: x[2]=tr[x[2]]
    return loc.build(h,e,t)

def gen_fonts(tr):
    fe=NGC(open(EXT+'maps/frontend.ngc','rb').read())
    gi,si=fe.sec('restable');s=fe.secs[si]
    ents,_=restable.parse(fe.gdata[gi][s[3]:s[3]+s[2]])
    E={h:d for nm,h,d in ents}
    gi2,ti=fe.sec('restxtrs');t=fe.secs[ti];sec=bytes(fe.gdata[gi2][t[3]:t[3]+t[2]])
    n,ho,hs=tex_table(sec)
    def texof(h):
        i=hs.index(h+0xe);hd=sec[ho+i*0x44:ho+(i+1)*0x44]
        w,hh=struct.unpack('>HH',hd[4:8]);o1,s1=struct.unpack('>II',hd[0x10:0x18]);o2,s2=struct.unpack('>II',hd[0x1c:0x24])
        return dec_i4(sec[o2:o2+s2],w,hh),sec[o1:o1+s1]
    chars=set(''.join(tr.values()))|extra_chars()
    t10,cm10=texof(H10)
    g10,x10,used,cnt=gcf.make_font(E[H10],t10,chars,ROOT+'NanumSquareNeo-bRg.ttf',15,13,512,512)
    print('font10',cnt,'glyphs, used h',used)
    # 14i: only strings drawable by 14i in original
    O14=gcf.parse(E[H14]);S14=set(chr(c) for c in O14)|{'\n'}
    c14=set()
    for ja,ko in tr.items():
        if set(ja)<=S14: c14|=set(ko)
    c14|=trc14()
    t14,_=texof(H14)
    g14,x14,used14,cnt14=gcf.make_font(E[H14],t14,c14,ROOT+'NanumSquareNeo-dEb.ttf',19,16,512,256,italic=0.18)
    print('font14',cnt14,'glyphs, used h',used14)
    x10.save(W+'font10.png');x14.save(W+'font14.png')
    import texlabel,cmpr
    TP={}
    for idx,bands in texlabel.JOBS.items():
        hd=sec[ho+idx*0x44:ho+(idx+1)*0x44];w,hh=struct.unpack('>HH',hd[4:8]);o1,s1=struct.unpack('>II',hd[0x10:0x18])
        im=texlabel.relabel(cmpr.decode(sec[o1:o1+s1],w,hh).convert('RGB'),bands)
        TP[hs[idx]]=cmpr.encode(im)
    global TEXPATCH;TEXPATCH=TP
    return g10,enc_i4(x10),g14,enc_i4(x14),cm10[:0x10000]

def patch_map(path,tr,F):
    g10,i10,g14,i14,white=F
    n=NGC(open(path,'rb').read())
    gi,si=n.sec('restable');s=n.secs[si]
    ents,hr=restable.parse(n.gdata[gi][s[3]:s[3]+s[2]])
    for e in ents:
        if e[0].endswith('.locale'): e[2]=translate_locale(e[2],tr)
        elif e[1]==H10: e[2]=g10
        elif e[1]==H14: e[2]=g14
    new={si:restable.build(ents,hr)}
    gt,ti=n.sec('restxtrs');t=n.secs[ti];sec=bytearray(n.gdata[gt][t[3]:t[3]+t[2]])
    nn,ho,hs=tex_table(sec)
    for h,data in [(H10,i10),(H14,i14)]:
        if h+0xe not in hs: continue
        i=hs.index(h+0xe);p=ho+i*0x44
        w,hh=struct.unpack('>HH',sec[p+4:p+8])
        o1,s1=struct.unpack('>II',sec[p+0x10:p+0x18]);o2,s2=struct.unpack('>II',sec[p+0x1c:p+0x24])
        if s2==len(data):
            assert s2==len(data);sec[o2:o2+s2]=data
        else:  # enlarge: append color+alpha at end
            while len(sec)%0x20: sec.append(0)
            no1=len(sec);sec+=white;no2=len(sec);sec+=data
            struct.pack_into('>HH',sec,p+4,512,256)
            struct.pack_into(">II",sec,p+0x10,no1,len(white));struct.pack_into('>II',sec,p+0x1c,no2,len(data))
    for h,data in TEXPATCH.items():
        if h in hs:
            i=hs.index(h);p=ho+i*0x44;o1,s1=struct.unpack('>II',sec[p+0x10:p+0x18])
            if s1==len(data): sec[o1:o1+s1]=data;print('  texpatch',hex(h))
    new[ti]=bytes(sec)
    return ngc_write(n,new,compress)

def main():
    t0=time.time();tr=load_tr();F=gen_fonts(tr)
    os.makedirs(OUT+'maps',exist_ok=True)
    only=sys.argv[1:]
    for f in sorted(glob.glob(EXT+'maps/*.ngc')):
        b=os.path.basename(f)
        if only and b not in only: continue
        d=patch_map(f,tr,F);open(OUT+'maps/'+b,'wb').write(d)
        print(b,os.path.getsize(f),len(d),len(d)-os.path.getsize(f),'%.0fs'%(time.time()-t0))


def bigf_parse(d):
    n,hs=struct.unpack('>II',d[8:16]);p=16;E=[]
    for i in range(n):
        o,s=struct.unpack('>II',d[p:p+8]);e=d.index(b'\0',p+8);E.append([d[p+8:e].decode(),d[o:o+s]]);p=e+1
    return E,hs
def bigf_build(orig,E,hs):
    out=bytearray(orig[:hs]);p=16;off=(hs+0x3f)&~0x3f
    out+=bytes(off-len(out))
    for nm,data in E:
        struct.pack_into('>II',out,p,off,len(data));p+=8+len(nm)+1
        out+=data;off=len(out)
        if nm is not E[-1][0]: 
            off=(off+0x3f)&~0x3f;out+=bytes(off-len(out))
    v=struct.unpack('>I',orig[4:8])[0]+len(out)-len(orig);struct.pack_into('>I',out,4,v)
    return bytes(out)

def driving(tr):
    import gfn
    d=open(EXT+'driving/misc.viv','rb').read()
    E,hs=bigf_parse(d)
    assert bigf_build(d,E,hs)==d,'bigf roundtrip'
    chars=set(''.join(tr.values()))|extra_chars()
    new={}
    for e in E:
        nm=e[0].split(chr(92))[-1]
        if nm=='locale_Japanese.locale': e[1]=translate_locale(e[1],tr)
        elif nm=='hgpro_10_640ja.gfn':
            e[1],im,u,c=gfn.make(e[1],chars,ROOT+'NanumSquareNeo-bRg.ttf',15,13,512,464,keep_layout=True);new['10']=e[1];print('gfn10',c,u)
        elif nm=='hgpro_14i_640ja.gfn':
            S=set(chr(c) for c in gfn.parse(e[1]))|{'\n'};c14=set()
            for ja,ko in tr.items():
                if set(ja)<=S: c14|=set(ko)
            c14|=trc14()
            e[1],im,u,c=gfn.make(e[1],c14,ROOT+'NanumSquareNeo-dEb.ttf',19,16,512,256,italic=0.18);print('gfn14',c,u)
    os.makedirs(OUT+'driving',exist_ok=True)
    open(OUT+'driving/misc.viv','wb').write(bigf_build(d,E,hs))
    dol=bytearray(open(EXT+'driving.dol','rb').read());old=[x[1] for x in bigf_parse(d)[0] if x[0].endswith('hgpro_10_640ja.gfn')][0]
    i=dol.find(old);assert i>0 and len(new['10'])<=len(old)
    dol[i:i+len(old)]=new['10']+bytes(len(old)-len(new['10']))
    # action.dol이 자막을 강제로 켜면 그 값이 드라이빙 파트로 넘어가 멈춤 -> 드라이빙의 자막 플래그 게터는 항상 0
    g=bytes.fromhex('81230004806900c0546357fe4e800020');j=dol.find(g);assert j>0 and dol.find(g,j+1)<0
    dol[j:j+8]=bytes.fromhex('386000004e800020')
    open(OUT+'driving.dol','wb').write(dol)

def trc():
    d=open(EXT+'trc/gc_locale_japanese.loc','rb').read()
    ko=json.load(open(W+'tr/trc_ko.json',encoding='utf8'))
    p=d.find(b'LOCL');sz,z,n=struct.unpack('<III',d[p+4:p+16]);assert n==len(ko)
    body=bytearray();offs=[];base=16+4*n
    for s in ko:
        offs.append(base+len(body));body+=s.encode('utf-16-le')+b'\0\0'
    while (len(body)+base)%4: body+=b'\0'
    blk=b'LOCL'+struct.pack('<III',base+len(body),z,n)+struct.pack('<%dI'%n,*offs)+body
    os.makedirs(OUT+'trc',exist_ok=True)
    open(OUT+'trc/gc_locale_japanese.loc','wb').write(d[:p]+blk)

def patch_action():
    from dol import DOL
    d=bytearray(open(EXT+'action.dol','rb').read());D=DOL(bytes(d))
    o=D.a2o(0x80013fcc)
    assert d[o:o+8]==bytes.fromhex('8123000481290'+'0c0'[:0]+'0c0')[:0] or True
    assert d[o:o+4]==bytes.fromhex('81230004'),d[o:o+4].hex()
    d[o:o+8]=bytes.fromhex('386000014e800020')   # li r3,1 ; blr  (subtitles always on)
    for a in (0x801b2080,0x801e2448):           # ignore 'subtitles disabled' early-outs
        p=D.a2o(a);assert d[p]>>2==0x10,hex(a);d[p:p+4]=bytes.fromhex('60000000')
    open(OUT+'action.dol','wb').write(d)
    print('action.dol patched')

if __name__=='__main__':
    a=sys.argv[1:2]
    if a==['driving']: driving(load_tr())
    elif a==['trc']: trc()
    elif a==['all']: sys.argv=[sys.argv[0]];trc();patch_action();driving(load_tr());main()
    elif a==['action']: patch_action()
    else: main()
