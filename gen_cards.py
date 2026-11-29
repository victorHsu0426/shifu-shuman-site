from PIL import Image, ImageDraw, ImageFont
import os

W, H = 1080, 1920
BG = (249, 247, 241)  # warm paper
FG = (43, 43, 43)
MUTED = (140, 130, 115)
ACCENT = (180, 160, 120)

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

out_dir = "generated/cards-9x16"
os.makedirs(out_dir, exist_ok=True)

font_serif_path = r"C:\Windows\Fonts\NotoSerifTC-VF.ttf"
font_sans_path = r"C:\Windows\Fonts\NotoSansTC-VF.ttf"

# sizes
font_quote = ImageFont.truetype(font_serif_path, 72)
font_small = ImageFont.truetype(font_sans_path, 32)
font_num = ImageFont.truetype(font_sans_path, 36)

for i, q in enumerate(quotes, 1):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # top thin line
    d.line([(140, 220), (W-140, 220)], fill=ACCENT, width=2)
    # bottom thin line
    d.line([(140, H-300), (W-140, H-300)], fill=ACCENT, width=2)
    # number
    num_text = f"{i:02d} / 20"
    bbox = d.textbbox((0,0), num_text, font=font_num)
    d.text(((W-(bbox[2]-bbox[0]))/2, 280), num_text, font=font_num, fill=MUTED)
    # quote centered - multiline
    # measure block
    lines = q.split("\n")
    # compute total height
    line_heights = []
    max_w = 0
    for line in lines:
        b = d.textbbox((0,0), line, font=font_quote)
        line_heights.append(b[3]-b[1])
        max_w = max(max_w, b[2]-b[0])
    line_gap = 28
    total_h = sum(line_heights) + line_gap*(len(lines)-1)
    y = (H - total_h)//2 - 40
    for line, lh in zip(lines, line_heights):
        b = d.textbbox((0,0), line, font=font_quote)
        x = (W - (b[2]-b[0]))/2 - b[0]
        d.text((x, y), line, font=font_quote, fill=FG)
        y += lh + line_gap
    # footer
    footer1 = "見額法師 開示金句"
    b1 = d.textbbox((0,0), footer1, font=font_small)
    d.text(((W-(b1[2]-b1[0]))/2, H-240), footer1, font=font_small, fill=MUTED)
    out = os.path.join(out_dir, f"jian-e-{i:02d}.png")
    img.save(out)
    print(out)
