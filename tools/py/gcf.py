"""EA Bond3 GCF font: header + hi-byte page table + 24-byte glyph records + runtime page area."""
import struct
from PIL import Image, ImageFont, ImageDraw
ROOT='D:/gc/007_에브리띵오어낫띵/'

def parse(g):
    a=struct.unpack('>I',g[0xc:0x10])[0];b=struct.unpack('>I',g[0x1c:0x20])[0]
    R={}
    for o in range(a,b,24):
        c=struct.unpack('<H',g[o:o+2])[0]
        R[c]=list(struct.unpack('>HHHhhHHHH',g[o+2:o+20]))
    return R

def build(orig, recs):
    """recs: {code:[w,h,adv,xoff,yoff,u0,v0,u1,v1]}"""
    hdr=bytearray(orig[:0x20])
    codes=sorted(recs)
    his=sorted(set(c>>8 for c in codes))
    table=bytearray(0x400)
    for i,h in enumerate(his): struct.pack_into('>I',table,h*4,(i*0x400)|4)
    rec_off=0x430
    body=bytearray()
    for c in codes:
        body+=struct.pack('<H',c)+struct.pack('>HHHhhHHHH',*recs[c])+b'\0'*4
    page_off=rec_off+len(body)
    total=page_off+len(his)*0x400+1
    struct.pack_into('>I',hdr,0x04,total-1)
    struct.pack_into('>I',hdr,0x08,(5<<16)|len(codes))
    struct.pack_into('>I',hdr,0x0c,rec_off)
    struct.pack_into('>I',hdr,0x1c,page_off)
    out=bytes(hdr)+bytes(table)+bytes(0x10)+bytes(body)+bytes(len(his)*0x400+1)
    assert len(out)==total
    return out

def render(ch, font, base, italic=0.0, bold=0):
    """returns (img L, xoff, yoff, adv) ; yoff relative to line top where baseline at `base`"""
    asc,desc=font.getmetrics()
    W=64;im=Image.new('L',(W,W),0);d=ImageDraw.Draw(im)
    ox,oy=16,16
    d.text((ox,oy),ch,font=font,fill=255)
    if bold:
        im2=im.copy();d2=ImageDraw.Draw(im2);d2.text((ox+1,oy),ch,font=font,fill=255)
        from PIL import ImageChops;im=ImageChops.lighter(im,im2)
    if italic:
        # shear around baseline: x' = x + italic*(baseline_y - y)
        by=oy+asc
        im=im.transform(im.size,Image.AFFINE,(1,italic,-italic*by,0,1,0),resample=Image.BICUBIC)
    bb=im.getbbox()
    adv=round(font.getlength(ch))+bold
    if not bb: return None,0,0,adv
    g=im.crop(bb)
    xoff=bb[0]-ox
    yoff=bb[1]-(oy+asc-base)
    return g,xoff,yoff,adv

def pack(glyphs, W, H, pad=1):
    """glyphs: list of (code, img). returns {code:(x,y)} shelf packing, tallest first"""
    order=sorted(glyphs,key=lambda t:(-t[1].size[1],-t[1].size[0]))
    pos={};x=pad;y=pad;sh=0
    for c,im in order:
        w,h=im.size
        if x+w+pad>W: x=pad;y+=sh+pad;sh=0
        if y+h+pad>H: raise Exception('texture full at %d glyphs'%len(pos))
        pos[c]=(x,y);x+=w+pad;sh=max(sh,h)
    return pos,y+sh

def make_font(orig_gcf, orig_tex, chars, fontfile, size, base, W, H, keep=lambda c:c<0x100 or c==0xa9, italic=0.0, bold=0, advpad=0):
    O=parse(orig_gcf)
    font=ImageFont.truetype(fontfile,size)
    glyphs=[];meta={}
    for c in sorted(set(ord(x) for x in chars)|{c for c in O if keep(c)}):
        if c in O and keep(c):
            w,h,adv,xo,yo,u0,v0,u1,v1=O[c]
            im=orig_tex.crop((u0//16,v0//16,u0//16+w,v0//16+h))
            meta[c]=(w,h,adv,xo,yo);glyphs.append((c,im));continue
        if c in (10,13): continue
        g,xo,yo,adv=render(chr(c),font,base,italic,bold)
        if g is None:
            meta[c]=(1,1,adv,0,0);glyphs.append((c,Image.new('L',(1,1),0)));continue
        adv+=advpad
        meta[c]=(g.size[0],g.size[1],adv,xo,yo);glyphs.append((c,g))
    pos,used=pack(glyphs,W,H)
    tex=Image.new('L',(W,H),0)
    recs={}
    for c,im in glyphs:
        x,y=pos[c];tex.paste(im,(x,y))
        w,h,adv,xo,yo=meta[c]
        recs[c]=[w,h,adv,xo,yo,x*16,y*16,(x+w)*16,(y+h)*16]
    return build(orig_gcf,recs),tex,used,len(recs)
