import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT='D:/gc/007_에브리띵오어낫띵/'
# (texture index in frontend restxtrs, [(y0,y1,x_text,korean)])
JOBS={340:[(125,141,'록온'),(158,174,'이동'),(187,203,'무기 발사'),(213,229,'다음 무기'),(240,255,'하이 펀치')],
      343:[(10,27,'벽 붙기/웅크리기'),(37,53,'사용 / 액션'),(64,79,'로우 펀치'),(98,115,'시점 이동'),(146,161,'일시정지'),(170,186,'본드 센스'),(196,210,'라펠')]}
def relabel(im,bands,x0=40):
    a=np.asarray(im.convert('RGB'),float).copy();h,w,_=a.shape
    gray=np.asarray(im.convert('L'),float)
    out=Image.fromarray(a.astype(np.uint8))
    font=ImageFont.truetype(ROOT+'NanumSquareNeo-bRg.ttf',14)
    for y0,y1,txt in bands:
        bgc=np.median(gray[y0:y1,200:],axis=1).mean()
        dark=gray[y0:y1,x0:]<bgc-30
        cols=np.where(dark.any(0))[0];xe=min(w,x0+cols.max()+3)
        col=a[y0:y1,x0:][dark];tc=tuple(int(v) for v in np.percentile(col,15,axis=0))
        ya=max(0,y0-2);yb=min(h-1,y1+1)
        for yy in range(y0-1,min(h,y1+1)):
            t=(yy-ya)/max(1,(yb-ya))
            a[yy,x0-1:xe]=a[ya,x0-1:xe]*(1-t)+a[yb,x0-1:xe]*t
        out=Image.fromarray(np.clip(a,0,255).astype(np.uint8));d=ImageDraw.Draw(out)
        asc=font.getmetrics()[0];top=font.getbbox('한')[1]
        d.text((x0+2,(y0+y1)//2-7-top),txt,font=font,fill=tc)
        a=np.asarray(out,float).copy()
    return out
