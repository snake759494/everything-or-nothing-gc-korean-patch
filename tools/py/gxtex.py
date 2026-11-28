from PIL import Image
def dec_i4(b,w,h):
    im=Image.new('L',(w,h));px=im.load();i=0
    for ty in range(0,h,8):
        for tx in range(0,w,8):
            for y in range(8):
                for x in range(0,8,2):
                    v=b[i];i+=1
                    px[tx+x,ty+y]=(v>>4)*17; px[tx+x+1,ty+y]=(v&15)*17
    return im
def enc_i4(im):
    w,h=im.size;px=im.load();out=bytearray()
    for ty in range(0,h,8):
        for tx in range(0,w,8):
            for y in range(8):
                for x in range(0,8,2):
                    out.append(((px[tx+x,ty+y]*15+127)//255)<<4 | ((px[tx+x+1,ty+y]*15+127)//255))
    return bytes(out)
def dec_i8(b,w,h):
    im=Image.new('L',(w,h));px=im.load();i=0
    for ty in range(0,h,4):
        for tx in range(0,w,8):
            for y in range(4):
                for x in range(8):
                    px[tx+x,ty+y]=b[i];i+=1
    return im
