import cv2, numpy as np, sys
from PIL import Image
def lineart(path, thr=24):
    a=np.array(Image.open(path).convert('RGBA'))
    rgb=a[...,:3].astype(np.float32); al=a[...,3]
    lum=0.299*rgb[...,0]+0.587*rgb[...,1]+0.114*rgb[...,2]
    lines=((lum<thr)&(al>128)).astype(np.uint8)
    # region boundaries from color
    comp=(rgb*(al[...,None]/255.0)+255*(1-al[...,None]/255.0)).astype(np.uint8)
    sm=cv2.bilateralFilter(comp,9,80,80)
    ed=cv2.Canny(sm,90,200)
    ed=cv2.dilate(ed,np.ones((2,2),np.uint8))
    # silhouette edge
    m=np.maximum(lines*255,ed)
    # remove tiny specks
    n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
    keep=np.zeros_like(m)
    for i in range(1,n):
        if st[i,4]>=80: keep[lab==i]=255
    # smooth: close tiny gaps, upscale, blur, re-threshold, downscale -> clean anti-aliased strokes
    keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    up=cv2.resize(keep,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    up=cv2.GaussianBlur(up,(9,9),0)
    _,up=cv2.threshold(up,100,255,cv2.THRESH_BINARY)
    up=cv2.GaussianBlur(up,(5,5),0)
    keep=cv2.resize(up,(keep.shape[1],keep.shape[0]),interpolation=cv2.INTER_AREA)
    out=255-keep
    return Image.fromarray(out).convert('L')
if __name__=='__main__':
    lineart(sys.argv[1]).save(sys.argv[2])
