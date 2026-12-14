#!/usr/bin/env python3
"""
元投稿の本当の仕組み: 白背景ではハート柄だけ、黒背景(タップ後のビューア)では漫画が見える
RGBA透過PNGエンコーダー。
  白背景表示W と 黒背景表示B から: a = 1-(W-B)/255, RGB = B/a
使い方: python3 heart_encoder.py input.png output.png [--width 523] [--hidden-max 128] [--heart-size 88] [--heart-gray 210] [--solid-gray 190]
"""
import argparse, math
from PIL import Image, ImageDraw, ImageOps

def heart_pts(cx, cy, s, n=60):
    pts=[]
    for i in range(n+1):
        t=2*math.pi*i/n
        x=16*math.sin(t)**3; y=13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)
        pts.append((cx+x*s/34, cy-y*s/34))
    return pts

def make_decoy(size, heart_size=88, heart_gray=210, solid_gray=190, solids=()):
    Wd,Ht=size
    im=Image.new("L",(Wd,Ht),255); d=ImageDraw.Draw(im)
    step=heart_size; row=0; y=-step//2
    while y < Ht+step:
        x=-step//2 + (step//2 if row%2 else 0)
        while x < Wd+step:
            pts=heart_pts(x,y,step*0.92); d.line(pts+[pts[0]], fill=heart_gray, width=4)
            x+=step
        y+=int(step*0.92); row+=1
    for (x,y,s) in solids:
        d.polygon(heart_pts(x,y,s), fill=solid_gray)
    return im

def encode(hidden_path, out_path, width=523, hidden_max=128, heart_size=88, heart_gray=210, solid_gray=190, solids=()):
    src=Image.open(hidden_path).convert("RGB")
    if width and src.width!=width:
        src=src.resize((width, round(src.height*width/src.width)), Image.LANCZOS)
    g=ImageOps.grayscale(src)
    # 黒背景表示B: 0..hidden_max に圧縮
    B=g.point(lambda v: v*hidden_max//255)
    # 白背景表示W: ハート柄デコイ
    W=make_decoy(src.size, heart_size, heart_gray, solid_gray, solids)
    bp=B.load(); wp=W.load()
    out=Image.new("RGBA", src.size)
    op=out.load()
    for yy in range(src.height):
        for xx in range(src.width):
            b=bp[xx,yy]; w=wp[xx,yy]
            if w<b: w=b
            a=1-(w-b)/255.0
            if a<=0.004: a=0.004
            rgb=int(round(b/a)) if b>0 else 0
            if rgb>255: rgb=255
            op[xx,yy]=(rgb,rgb,rgb,int(round(a*255)))
    out.save(out_path)
    # 確認用合成
    for name,bg in [("_check_onwhite",255),("_check_onblack",0)]:
        base=Image.new("RGBA", src.size, (bg,bg,bg,255)); base.alpha_composite(out)
        base.convert("RGB").save(out_path.replace(".png", name+".png"))
    print("saved", out_path, out.size)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("input"); ap.add_argument("output")
    ap.add_argument("--width",type=int,default=523); ap.add_argument("--hidden-max",type=int,default=128)
    ap.add_argument("--heart-size",type=int,default=88); ap.add_argument("--heart-gray",type=int,default=210); ap.add_argument("--solid-gray",type=int,default=190)
    a=ap.parse_args()
    encode(a.input,a.output,a.width,a.hidden_max,a.heart_size,a.heart_gray,a.solid_gray)
