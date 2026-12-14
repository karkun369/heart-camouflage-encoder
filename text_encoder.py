#!/usr/bin/env python3
"""
デコイ柄を任意の文字ロゴ(例: SAMPLE)のタイルに変えた透過PNGエンコーダー。
仕組みはハート版と同じ: 白背景では文字柄だけ、黒背景では漫画が見える。
使い方: python3 text_encoder.py input.png output.png [--text SAMPLE] [--font-size 56] [--angle -8] [--gray 205]
"""
import argparse, math
from PIL import Image, ImageDraw, ImageFont, ImageOps

FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

def make_text_decoy(size, text="SAMPLE", font_size=56, angle=-8, gray=205, stroke_w=2):
    Wd,Ht=size
    font=ImageFont.truetype(FONT, font_size)
    # 1タイル作る
    tmp=Image.new("RGBA",(10,10)); td=ImageDraw.Draw(tmp)
    bbox=td.textbbox((0,0), text, font=font, stroke_width=stroke_w)
    tw=bbox[2]-bbox[0]; th=bbox[3]-bbox[1]
    pad_x=int(tw*0.18); pad_y=int(th*0.55)
    tile=Image.new("L",(tw+pad_x, th+pad_y),255)
    d=ImageDraw.Draw(tile)
    d.text((pad_x//2-bbox[0], pad_y//2-bbox[1]), text, font=font, fill=255, stroke_width=stroke_w, stroke_fill=gray)
    if angle:
        tile=tile.rotate(angle, expand=True, fillcolor=255)
    im=Image.new("L",(Wd,Ht),255)
    step_x, step_y = tile.width, tile.height
    row=0; y=-step_y//3
    while y < Ht+step_y:
        x=-step_x//3 + (step_x//2 if row%2 else 0)
        while x < Wd+step_x:
            im.paste(tile,(x,y))
            x+=step_x
        y+=step_y; row+=1
    return im

def encode(hidden_path, out_path, width=523, hidden_max=128, decoy=None):
    src=Image.open(hidden_path).convert("RGB")
    if width and src.width!=width:
        src=src.resize((width, round(src.height*width/src.width)), Image.LANCZOS)
    g=ImageOps.grayscale(src)
    B=g.point(lambda v: v*hidden_max//255)
    W=decoy
    bp=B.load(); wp=W.load()
    out=Image.new("RGBA", src.size); op=out.load()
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
    for name,bg in [("_check_onwhite",255),("_check_onblack",0)]:
        base=Image.new("RGBA", src.size, (bg,bg,bg,255)); base.alpha_composite(out)
        base.convert("RGB").save(out_path.replace(".png", name+".png"))
    print("saved", out_path, out.size)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("input"); ap.add_argument("output")
    ap.add_argument("--text",default="SAMPLE"); ap.add_argument("--font-size",type=int,default=56)
    ap.add_argument("--angle",type=float,default=-8); ap.add_argument("--gray",type=int,default=205)
    ap.add_argument("--width",type=int,default=523); ap.add_argument("--hidden-max",type=int,default=128)
    a=ap.parse_args()
    # デコイは出力サイズが決まってから作るため、先に幅だけ合わせた仮サイズで生成
    src=Image.open(a.input); w=a.width; h=round(src.height*w/src.width)
    decoy=make_text_decoy((w,h), a.text, a.font_size, a.angle, a.gray)
    encode(a.input, a.output, a.width, a.hidden_max, decoy)
