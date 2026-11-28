import struct
from PIL import Image
import gcf
PAL=[0x00,0x03,0x07,0x0b,0x0f,0x17,0x1f,0x3f,0x5f,0x7f,0x9f,0xbf,0xdf,0xf7,0xfb,0xff]
def parse(g):
    n=struct.unpack('>H',g[0xa:0xc])[0]
    return {r[0]:list(r[1:]) for r in (struct.unpack('>HBBHHBbbB',g[0x80+i*12:0x8c+i*12]) for i in range(n))}
def tex(g):
    th=struct.unpack('>I',g[0x30:0x34])[0];to=struct.unpack('>I',g[0x1c:0x20])[0]
    w,h=struct.unpack('>HH',g[to+4:to+8]);b=g[to+0x10:to+0x10+w*h//2]
    im=Image.new('L',(w,h));px=im.load();i=0
    for ty in range(0,h,8):
        for tx in range(0,w,8):
            for y in range(8):
                for x in range(0,8,2):
                    v=b[i];i+=1;px[tx+x,ty+y]=PAL[v>>4];px[tx+x+1,ty+y]=PAL[v&15]
    return im
def enc(im):
    w,h=im.size;px=im.load();out=bytearray()
    near=[min(range(16),key=lambda k:abs(PAL[k]-a)) for a in range(256)]
    for ty in range(0,h,8):
        for tx in range(0,w,8):
            for y in range(8):
                for x in range(0,8,2):
                    out.append(near[px[tx+x,ty+y]]<<4|near[px[tx+x+1,ty+y]])
    return bytes(out)
def make(orig, chars, fontfile, size, base, W, H, italic=0.0, keep_layout=False):
    O=parse(orig);T=tex(orig)
    # reuse gcf.make_font packing by converting O to gcf-like recs
    font=gcf.ImageFont.truetype(fontfile,size)
    glyphs=[];meta={}
    keep=lambda c:c<0x100 or c==0xa9
    for c in sorted(set(ord(x) for x in chars)|{c for c in O if keep(c)}):
        if c in (10,13): continue
        if c in O and keep(c):
            w,h,x,y,adv,xo,yo,_=O[c];im=T.crop((x,y,x+w,y+h))
            meta[c]=(w,h,adv,xo,yo);glyphs.append((c,im));continue
        g,xo,yo,adv=gcf.render(chr(c),font,base,italic)
        if g is None: g=Image.new('L',(0,0));meta[c]=(0,0,adv,0,0);glyphs.append((c,Image.new('L',(1,1))));continue
        meta[c]=(g.size[0],g.size[1],adv,xo,yo);glyphs.append((c,g))
    pos,used=gcf.pack(glyphs,W,H)
    im=Image.new('L',(W,H))
    recs=b''
    for c in sorted(meta):
        x,y=pos[c];w,h,adv,xo,yo=meta[c]
        im.paste(dict(glyphs)[c],(x,y)) if w else None
        recs+=struct.pack('>HBBHHBbbB',c,w,h,x,y,adv,xo,yo,0)
    th0=struct.unpack('>I',orig[0x30:0x34])[0];to0=struct.unpack('>I',orig[0x1c:0x20])[0]
    w0,h0=struct.unpack('>HH',orig[to0+4:to0+8])
    thdr=bytearray(orig[th0:to0+0x10]);tail=orig[to0+0x10+w0*h0//2:]
    data=enc(im)
    hdr=bytearray(orig[:0x80])
    th=(0x80+len(recs)+0x1f)&~0x1f
    if th-(0x80+len(recs))<8: th+=0x20
    if keep_layout:  # driving.dol 내장 사본은 텍스처 위치가 고정 -> 원본과 같은 오프셋 유지
        assert th<=th0,(hex(th),hex(th0));th=th0
    pad=bytearray(th-0x80-len(recs));pad[:8]=b'Buy ERTS'
    to=th+(to0-th0)
    struct.pack_into('>H',hdr,0xa,len(meta));struct.pack_into('>I',hdr,0x1c,to);struct.pack_into('>I',hdr,0x30,th)
    struct.pack_into('>ff',hdr,0x40,1.0/W,1.0/H)
    blk=len(thdr)+len(data)+0x20
    struct.pack_into('>I',thdr,4,len(data)+0x40)
    struct.pack_into('>I',thdr,0xc,len(data));struct.pack_into('>II',thdr,0x18,W,H)
    sh=to0-th0
    thdr[sh+1:sh+4]=(len(data)+0x40).to_bytes(3,'big');struct.pack_into('>HH',thdr,sh+4,W,H)
    out=bytes(hdr)+recs+bytes(pad)+bytes(thdr)+data+tail
    return out,im,used,len(meta)
