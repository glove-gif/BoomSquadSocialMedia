import cv2, numpy as np
from PIL import Image
def lineart3(path, thr=22, mina=120):
    """Ink-only line art: keep the sprite's own black ink strokes (lum<thr), drop color-edge detection
    (which made doubled/noisy lines along the dark suit). Smoothed at 3x."""
    a=np.array(Image.open(path).convert('RGBA'))
    rgb=a[...,:3].astype(np.float32); al=a[...,3]
    lum=rgb.mean(axis=2)
    ink=((lum<thr)&(al>128)).astype(np.uint8)*255
    n,lab,st,_=cv2.connectedComponentsWithStats(ink,8)
    keep=np.zeros_like(ink)
    for i in range(1,n):
        if st[i,4]>=mina: keep[lab==i]=255
    up=cv2.resize(keep,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    _,up=cv2.threshold(up,128,255,cv2.THRESH_BINARY)
    up=cv2.medianBlur(up,9)
    up=cv2.morphologyEx(up,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    up=cv2.dilate(up,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    up=cv2.GaussianBlur(up,(7,7),0); _,up=cv2.threshold(up,120,255,cv2.THRESH_BINARY)
    up=cv2.GaussianBlur(up,(5,5),0)
    keep=cv2.resize(up,(keep.shape[1],keep.shape[0]),interpolation=cv2.INTER_AREA)
    return Image.fromarray(255-keep).convert('L')
