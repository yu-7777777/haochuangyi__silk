from pathlib import Path
import re
import fitz


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT.parent / "东方设计" / "outputs" / "silk-road-dream-fine-brush.png"
OUTPUT = ROOT / "outputs" / "丝路织梦_作品说明.pdf"
PREVIEW = ROOT / "work" / "work-statement-preview.png"
FONT_DIR = Path("C:/Windows/Fonts")

SECTIONS = [
    (
        "作品简介",
        "《丝路织梦》以锦缎的旅程表现丝路交流与数字传承。长安织女起梭，素锦随商旅穿过河西走廊，在敦煌染上壁画的色彩。到了市集，不同地域的商旅共同托起锦缎，花卉、联珠与几何星纹在布面交汇。卷尾，古代织女与现代青年伸手接向同一根金线。丝线从布边延伸至星空，化为连接陆地与海洋的数字航路。",
    ),
    (
        "创作理念与艺术表达",
        "作品以「织、染、汇、续」四处竖题串联故事。锦缎从素色起笔，每经过一处便添入新的色彩与纹样。市集中的联珠八角星纹将圆形珠圈与几何星形织在一起，让观众从一处具体的图案看见不同文化如何相遇、交融。\n\n"
        "画面从敦煌岩彩中汲取配色灵感，以暖赭铺陈织坊与石窟，用青绿突出锦缎，以深靛托出卷尾的星空。翻卷处露出的米白布背，让锦缎在繁密的建筑、器物与衣纹之间保持清晰的轮廓。细金线起初勾勒织边，最终化作星空中的航线。两位隔着时代的人伸手接线，为这匹锦缎的旅程留下一个仍可续写的结尾。",
    ),
    (
        "创作工具、模型与技术应用",
        "使用 OpenAI 图像生成模型（ImageGen）构建长卷、局部改绘并生成毛笔字形。通过多轮对照调整色彩、布边与场景衔接，再用 PowerShell 和 .NET 绘图组件完成局部合成、笔画细化与竖题排版。",
    ),
]


def wrap(text, font, size, width):
    lines, line = [], ""
    for char in re.findall(r"\.?[A-Za-z]+|.", text):
        if line and font.text_length(line + char, fontsize=size) > width:
            if char in "。，、；：？！）」》":
                lines.append(line[:-1])
                line = line[-1] + char
            else:
                lines.append(line)
                line = char
        else:
            line += char
    if line:
        lines.append(line)
    return lines


def main():
    character_count = sum(len(title) + len("".join(text.split())) for title, text in SECTIONS)
    assert character_count <= 500
    OUTPUT.parent.mkdir(exist_ok=True)
    doc = fitz.open()
    page = doc.new_page(width=842, height=595)
    paper = (0.986, 0.971, 0.936)
    ink = (0.15, 0.22, 0.24)
    accent = (0.55, 0.30, 0.23)
    rule = (0.82, 0.75, 0.64)
    heading_path = FONT_DIR / "simhei.ttf"
    body_path = FONT_DIR / "Deng.ttf"
    body = fitz.Font(fontfile=str(body_path))
    page.insert_font(fontname="WorkHeading", fontfile=str(heading_path))
    page.insert_font(fontname="WorkBody", fontfile=str(body_path))

    def put(x, y, content, name, size, color):
        page.insert_text((x, y), content, fontname=name, fontsize=size, color=color)

    page.draw_rect(page.rect, color=None, fill=paper)
    put(42, 51, "丝路织梦", "WorkHeading", 31, ink)
    put(43, 75, "作品说明  /  丝路图景·数字漫插创意类", "WorkBody", 12, accent)
    theme = "筑梦丝路·数启华章"
    put(800 - body.text_length(theme, fontsize=12), 75, theme, "WorkBody", 12, ink)

    page.insert_image(fitz.Rect(42, 99, 800, 99 + 758 / 3), filename=str(ART))
    page.draw_line((42, 374), (800, 374), color=rule, width=0.7)
    for (x, width), (title, text) in zip(((42, 216), (278, 317), (615, 185)), SECTIONS):
        put(x, 397, title, "WorkHeading", 13.5, accent)
        y = 423
        for paragraph in text.split("\n\n"):
            for line in wrap(paragraph, body, 11.5, width):
                assert y < 575
                put(x, y, line, "WorkBody", 11.5, ink)
                y += 16
            y += 5

    doc.set_metadata({"title": "丝路织梦｜作品说明", "subject": "丝路图景·数字漫插创意类"})
    doc.subset_fonts()
    doc.save(str(OUTPUT), deflate=True, garbage=4)
    doc.close()

    with fitz.open(str(OUTPUT)) as check:
        assert len(check) == 1
        extracted = "".join(check[0].get_text().split())
        for title, text in SECTIONS:
            assert title in extracted, repr(extracted)
            assert "".join(text.split()) in extracted, repr(extracted)
        assert len(check[0].get_images()) == 1
        check[0].get_pixmap(matrix=fitz.Matrix(1.6, 1.6), alpha=False).save(str(PREVIEW))
    assert OUTPUT.stat().st_size < 50_000_000
    print(f"Text including section titles: {character_count} characters; PDF: {OUTPUT.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
