from PIL import Image, ImageDraw, ImageFont
import os, math

W, H = 1080, 1920
BG = (249, 247, 241)
FG = (43, 43, 43)
MUTED = (140, 130, 115)
LINE = (195, 180, 155)      # thin gold-brown
FAINT = (220, 210, 190)
FAINT2 = (228, 220, 203)

quotes = [
"不在乎，是放下；\n不要怕，是提起。",
"不在乎，是隨緣自在；\n不要怕，是積極盡分。",
"心能地獄，\n心能天堂。",
"起心動念可以是\n在地獄或天堂，\n未必要等來世。",
"天堂與地獄的區別，\n取決於心境。",
"心若淨，人生是彩色的；\n心若不淨，人生是黑白的。",
"生命中的一切，\n心為主人。",
"真正的不在乎：\n不戀棧，不執著，不抓取。",
"煩惱當下\n就是菩提。",
"只要心中充滿光明，\n身邊人個個盡是可愛的。",
"勇於直視傷害，\n看清它，接受它。",
"煩惱來，\n不理它。",
"修空觀除執著，\n修假觀得慈悲，\n修中觀心不動。",
"愈在乎愈害怕，\n愈害怕愈在乎。",
"痛苦結束往哪去？\n無來無去，無苦無樂。",
"一色一香\n無非中道。",
"花開是中道，\n花落也是中道。",
"心無固定相狀，\n其性本無生。",
"壓力當下就是三諦，\n當體即是。",
"活在當下，\n隨處皆自在，\n隨處皆彌陀。",
]

out_dir = "generated/cards-9x16-v2"
os.makedirs(out_dir, exist_ok=True)

font_serif_path = r"C:\Windows\Fonts\NotoSerifTC-VF.ttf"
font_sans_path = r"C:\Windows\Fonts\NotoSansTC-VF.ttf"
font_quote = ImageFont.truetype(font_serif_path, 72)
font_small = ImageFont.truetype(font_sans_path, 32)
font_num = ImageFont.truetype(font_sans_path, 36)

def draw_background(d):
    # top mist mountains - keep clear of number area
    pts_far = []
    for x in range(0, W+1, 20):
        y = 250 + 40*math.sin(x/220) + 20*math.sin(x/97+1.5)
        pts_far.append((x, y))
    d.line(pts_far, fill=FAINT2, width=1)
    pts_mid = []
    for x in range(0, W+1, 20):
        y = 295 + 45*math.sin(x/180+0.6) + 18*math.sin(x/83)
        pts_mid.append((x, y))
    d.line(pts_mid, fill=FAINT, width=1)
    # sun / moon circle thin - above number
    d.ellipse([W//2-45, 330-45, W//2+45, 330+45], outline=LINE, width=1)
    # side mist lines - below number
    for y in [530, 552, 574]:
        d.line([(140, y), (W-140, y)], fill=FAINT2, width=1)
    # bottom mountains
    pts_bot = []
    for x in range(0, W+1, 20):
        y = H-520 + 50*math.sin(x/200+2.0) + 20*math.sin(x/110)
        pts_bot.append((x, y))
    d.line(pts_bot, fill=FAINT, width=1)
    pts_bot2 = []
    for x in range(0, W+1, 20):
        y = H-460 + 45*math.sin(x/190+1.0)
        pts_bot2.append((x, y))
    d.line(pts_bot2, fill=FAINT2, width=1)

def draw_pagoda(d, cx, base_y, s=1.0):
    # very minimal pagoda line art, thin lines
    w = 160*s
    # base
    d.line([(cx-w//2, base_y), (cx+w//2, base_y)], fill=LINE, width=2)
    y = base_y
    for i in range(4):
        tier_w = w - i*28*s
        h = 28*s
        # roof
        d.line([(cx-tier_w//2-18*s, y-18*s), (cx, y-32*s), (cx+tier_w//2+18*s, y-18*s)], fill=LINE, width=1)
        # body
        d.rectangle([cx-tier_w//2, y-18*s, cx+tier_w//2, y], outline=LINE, width=1)
        y -= 32*s
    # spire
    d.line([(cx, y-32*s), (cx, y)], fill=LINE, width=1)
    d.ellipse([cx-6, y-52*s, cx+6, y-40*s], outline=LINE, width=1)

def draw_temple(d, cx, base_y, s=1.0):
    w = 220*s
    # roof
    d.line([(cx-w//2-20, base_y-70*s), (cx, base_y-95*s), (cx+w//2+20, base_y-70*s)], fill=LINE, width=1)
    d.line([(cx-w//2, base_y-70*s), (cx+w//2, base_y-70*s)], fill=LINE, width=1)
    # pillars
    d.line([(cx-w//2+20, base_y-70*s), (cx-w//2+20, base_y)], fill=LINE, width=1)
    d.line([(cx+w//2-20, base_y-70*s), (cx+w//2-20, base_y)], fill=LINE, width=1)
    d.line([(cx-10, base_y-70*s), (cx-10, base_y)], fill=LINE, width=1)
    d.line([(cx+10, base_y-70*s), (cx+10, base_y)], fill=LINE, width=1)
    d.line([(cx-w//2, base_y), (cx+w//2, base_y)], fill=LINE, width=2)

for i, q in enumerate(quotes, 1):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_background(d)
    # pagoda + temple faint at bottom, left/right of footer
    draw_pagoda(d, W//2-280, H-380, s=0.9)
    draw_temple(d, W//2+260, H-380, s=0.9)
    # top/bottom rules
    d.line([(140, 220), (W-140, 220)], fill=LINE, width=2)
    d.line([(140, H-300), (W-140, H-300)], fill=LINE, width=2)
    num_text = f"{i:02d} / 20"
    bbox = d.textbbox((0,0), num_text, font=font_num)
    d.text(((W-(bbox[2]-bbox[0]))/2, 400), num_text, font=font_num, fill=MUTED)
    lines = q.split("\n")
    line_heights = []
    for line in lines:
        b = d.textbbox((0,0), line, font=font_quote)
        line_heights.append(b[3]-b[1])
    line_gap = 28
    total_h = sum(line_heights) + line_gap*(len(lines)-1)
    y = (H - total_h)//2 - 40
    for line, lh in zip(lines, line_heights):
        b = d.textbbox((0,0), line, font=font_quote)
        x = (W - (b[2]-b[0]))/2 - b[0]
        d.text((x, y), line, font=font_quote, fill=FG)
        y += lh + line_gap
    footer1 = "見額法師  殊曼讀心"
    b1 = d.textbbox((0,0), footer1, font=font_small)
    d.text(((W-(b1[2]-b1[0]))/2, H-240), footer1, font=font_small, fill=MUTED)
    out = os.path.join(out_dir, f"jian-e-{i:02d}.png")
    img.save(out)
    print(out)
