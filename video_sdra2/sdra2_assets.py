# -*- coding: utf-8 -*-
"""
SDRA2 原生实机风 × V3 打击感 1080p 视频专用资产生成器
- 100% 基于 G:\SDRA2_GPT_MOD\game\Graphics\Pictures 原版素材 + 银发龙娘 GPT 专属超清原画；
- 严禁加载任何《异病侦探》素材；
- 全部使用全字库微软雅黑粗体 (msyhbd.ttc) + 黑体 (simhei.ttf)，彻底杜绝豆腐块。
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageOps, ImageDraw

sys.path.insert(0, r"C:\Users\admin\Documents\Codex\2026-12-22\f-03-galgame-umineko-project-cn\work\lib")
import skia

PIC_DIR = r"G:\SDRA2_GPT_MOD\game\Graphics\Pictures"
V3_ART_DIR = r"G:\SDRA2_GPT_MOD\video_v3\art"
OUT_DIR = r"G:\SDRA2_GPT_MOD\video_sdra2\art"
os.makedirs(OUT_DIR, exist_ok=True)

FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_IMPACT = r"C:\Windows\Fonts\impact.ttf"

CHAR_FACE_FILES = {
    "gpt": "학급재판ITF-얼굴(GPT).png",
    "mc":  "학급재판ITF-얼굴(모노크로우).png",
    "mk":  "학급재판ITF-얼굴(산노지).png",
    "sh":  "학급재판ITF-얼굴(하시모토).png",
    "yu":  "학급재판ITF-얼굴(마에다).png",
    "yo":  "학급재판ITF-얼굴(카부야).png",
    "ka":  "학급재판ITF-얼굴(카나데).png",
    "hi":  "학급재판ITF-얼굴(히비키).png",
    "so":  "학급재판ITF-얼굴(소라).png",
    "ni":  "학급재판ITF-얼굴(요미우리).png",
    "ks":  "학급재판ITF-얼굴(카사이).png",
    "ot":  "학급재판ITF-얼굴(오오토리).png",
    "ir":  "학급재판ITF-얼굴(니지우에).png",
}


def crop_nonzero(im: Image.Image, pad: int = 2) -> Image.Image:
    im = im.convert("RGBA")
    arr = np.array(im)
    ys, xs = np.where(arr[:, :, 3] > 8)
    if len(xs) == 0:
        return im
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(im.width, int(xs.max()) + 1 + pad)
    y1 = min(im.height, int(ys.max()) + 1 + pad)
    return im.crop((x0, y0, x1, y1))


def crisp_upscale(im: Image.Image, scale: float) -> Image.Image:
    nw = max(1, int(round(im.width * scale)))
    nh = max(1, int(round(im.height * scale)))
    out = im.resize((nw, nh), Image.Resampling.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(radius=1.1, percent=115, threshold=2))


def build_native_faces_and_badges():
    """精准裁剪 13 位角色原版左上斜纹大头贴框 + CASE 03 徽章 + 准星 + 弹巢。"""
    for ch, fname in CHAR_FACE_FILES.items():
        src = Image.open(os.path.join(PIC_DIR, fname)).convert("RGBA")
        cropped = crop_nonzero(src, pad=0)
        # 统一等比缩放至宽 250px 左右（高约 580px 原比例，实机渲染时再精准裁贴左上框）
        up = crisp_upscale(cropped, 2.25)
        up.save(os.path.join(OUT_DIR, f"face_{ch}.png"))

    # CASE 03 徽章
    c3 = crop_nonzero(Image.open(os.path.join(PIC_DIR, "학급재판ITF-챕터3.png")), pad=0)
    crisp_upscale(c3, 2.6).save(os.path.join(OUT_DIR, "case03_badge.png"))

    # 左轮六孔红弹巢
    drum = crop_nonzero(Image.open(os.path.join(PIC_DIR, "학급재판(논스톱회의)-탄창.png")), pad=4)
    crisp_upscale(drum, 1.35).save(os.path.join(OUT_DIR, "revolver_drum.png"))

    # 原版准星 + 电青赛博准环叠加
    ch_src = crop_nonzero(Image.open(os.path.join(PIC_DIR, "CHAR-재판크로스헤어.png")), pad=2)
    # 制作 220x220 居中高精准星
    surf = skia.Surface(220, 220)
    cv = surf.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    cx, cy = 110.0, 110.0
    # 外圈青白双环
    p_glow = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8,
                        Color=skia.Color(0, 230, 255, 110),
                        MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6))
    cv.drawCircle(cx, cy, 78, p_glow)
    p_ring = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5,
                        Color=skia.Color(150, 245, 255, 240))
    cv.drawCircle(cx, cy, 78, p_ring)
    p_ring2 = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.0,
                         Color=skia.Color(255, 70, 110, 220))
    cv.drawCircle(cx, cy, 52, p_ring2)
    # 十字刻度线
    for ang in (0, 90, 180, 270):
        rad = math.radians(ang)
        cv.drawLine(cx + math.cos(rad)*30, cy + math.sin(rad)*30,
                    cx + math.cos(rad)*96, cy + math.sin(rad)*96, p_ring)
    # 居中贴原版 SDRA2 准星心
    ch_up = crisp_upscale(ch_src, 1.8)
    sk_img = skia.Image.fromarray(np.array(ch_up), colorType=skia.ColorType.kRGBA_8888_ColorType)
    cv.drawImage(sk_img, cx - ch_up.width / 2, cy - ch_up.height / 2)
    surf.makeImageSnapshot().save(os.path.join(OUT_DIR, "crosshair_sdra2.png"), skia.kPNG)

    # 裁剪原版反论对决里的奏 Q 版像素头像（位于 반론쇼다운-카나데.png 顶栏中间偏左约 x=244..280, y=2..34）
    rb = Image.open(os.path.join(PIC_DIR, "반론쇼다운-카나데.png")).convert("RGBA")
    ka_chibi = rb.crop((244, 2, 280, 34))
    crisp_upscale(ka_chibi, 2.4).save(os.path.join(OUT_DIR, "chibi_kanade.png"))
    print("Native faces, badges, revolver drum, crosshair, chibi_kanade built!")


def build_scrum_gpt_left():
    """
    结合原版 논의스크럼-재판석.png (800x1100) 与高清银发龙娘 gpt_hd_04_point.png，
    合成与原版 53 张对立辩论立绘 100% 透视统一的 800x1100 侧身讲台立绘！
    """
    podium = Image.open(os.path.join(PIC_DIR, "논의스크럼-재판석.png")).convert("RGBA")
    ref_sora = Image.open(os.path.join(PIC_DIR, "논의스크럼-소라(좌),발언.png")).convert("RGBA")
    gpt = Image.open(os.path.join(V3_ART_DIR, "gpt_hd_04_point.png")).convert("RGBA")

    canvas = Image.new("RGBA", (800, 1100), (0, 0, 0, 0))
    # 缩放 GPT 并对准原版讲台后方（裁剪掉讲台底边以下裙摆，100% 与原版 53 张伏讲台构图一致！）
    gpt_s = gpt.resize((int(gpt.width * 0.92), int(gpt.height * 0.92)), Image.Resampling.LANCZOS)
    canvas.alpha_composite(gpt_s, (150, 95))
    # 叠加原版侧身讲台前景
    canvas.alpha_composite(podium, (0, 0))
    canvas.save(os.path.join(OUT_DIR, "scrum_gpt_left.png"))
    print("Built scrum_gpt_left.png (800x1100)!")


def build_consent_cutin_gpt_sora():
    """
    100% 复刻 SDRA2 原版 찬론논파 (赞同论破) 的双人斜切高速集中线 Cut-in (1920x1080)！
    左上方：银发龙娘 GPT；右下方：SDRA2 原版空（从 찬론논파-하시모토쇼바이.png 无损提取右下角空！）
    """
    W, H = 1920, 1080
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    cv.clear(skia.Color(8, 16, 36, 255))

    # 高速青金斜向集中线背景
    grad = skia.GradientShader.MakeLinear(
        [(0, 0), (W, H)],
        [skia.Color(0, 145, 255, 255), skia.Color(0, 75, 185, 255), skia.Color(20, 195, 240, 255)],
        [0.0, 0.5, 1.0]
    )
    cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=grad))

    rng = np.random.default_rng(202603)
    for i in range(95):
        x0 = rng.uniform(-400, W + 400)
        y0 = rng.uniform(-200, H + 200)
        w_line = rng.uniform(2, 14)
        alpha = int(rng.uniform(40, 175))
        p = skia.Paint(AntiAlias=True, StrokeWidth=w_line, Color=skia.Color(180, 245, 255, alpha))
        cv.drawLine(x0, y0, x0 + 900, y0 - 520, p)

    # 定义左上方 GPT 平行四边形带 & 右下方 Sora 平行四边形带（完全复刻原版斜角！）
    p_top = skia.Path()
    p_top.moveTo(0, 0); p_top.lineTo(1480, 0); p_top.lineTo(0, 860); p_top.close()
    p_bot = skia.Path()
    p_bot.moveTo(W, H); p_bot.lineTo(440, H); p_bot.lineTo(W, 220); p_bot.close()

    # 左上角裁切放银发龙娘 GPT 近景特写（头部与手势完整居于左上三角区）
    cv.save()
    cv.clipPath(p_top, doAntiAlias=True)
    gpt_im = Image.open(os.path.join(V3_ART_DIR, "gpt_hd_05_smile.png")).convert("RGBA")
    gpt_big = gpt_im.resize((int(gpt_im.width * 1.25), int(gpt_im.height * 1.25)), Image.Resampling.LANCZOS)
    sk_gpt = skia.Image.fromarray(np.array(gpt_big), colorType=skia.ColorType.kRGBA_8888_ColorType)
    cv.drawImage(sk_gpt, 65, -45)
    cv.restore()

    # 右下角裁切放原版空特写（下移至 y=430 确保空的整张脸与手势 100% 居于右下角蓝区，绝不被斜带遮挡！）
    cv.save()
    cv.clipPath(p_bot, doAntiAlias=True)
    cv.drawPath(p_bot, skia.Paint(Color=skia.Color(15, 130, 235, 140)))
    sora_im = Image.open(os.path.join(PIC_DIR, "스탠딩-소라,명추리.png")).convert("RGBA")
    sora_big = crisp_upscale(sora_im, 1.55)
    sk_sora = skia.Image.fromarray(np.array(sora_big), colorType=skia.ColorType.kRGBA_8888_ColorType)
    cv.drawImage(sk_sora, 1280, 425)
    cv.restore()

    # 两条极锐利的黑白闪光斜切分隔条（100% 复刻原版 찬론논파 的中轴白色闪光带！）
    p_mid = skia.Path()
    p_mid.moveTo(1480, 0); p_mid.lineTo(W, 0); p_mid.lineTo(W, 220)
    p_mid.lineTo(440, H); p_mid.lineTo(0, H); p_mid.lineTo(0, 860); p_mid.close()
    cv.drawPath(p_mid, skia.Paint(AntiAlias=True, Color=skia.Color(245, 252, 255, 255)))

    p_blk = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10, Color=skia.Color(10, 16, 30, 255))
    cv.drawLine(1480, 0, 0, 860, p_blk)
    cv.drawLine(W, 220, 440, H, p_blk)
    p_cyan = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=skia.Color(0, 235, 255, 255))
    cv.drawLine(1468, 0, 0, 853, p_cyan)
    cv.drawLine(W, 232, 452, H, p_cyan)

    surf.makeImageSnapshot().save(os.path.join(OUT_DIR, "consent_cutin_gpt_sora.png"), skia.kPNG)
    print("Built consent_cutin_gpt_sora.png (1920x1080)!")


def build_calligraphy_stamps():
    """
    使用全字库微软雅黑粗体 + Skia 粗豪斜切描边 + 飞白溅墨粒子，
    生成 6 张绝对零豆腐块、纯透明底的高清弹丸冲击大字贴图！
    """
    tf = skia.Typeface.MakeFromFile(FONT_BOLD)
    specs = [
        ("calli_refute.png",   "论 破！", (255, 255, 255), (0, 225, 255),  (8, 28, 70)),
        ("calli_consent.png",  "赞 同！", (255, 255, 255), (30, 210, 255), (0, 60, 145)),
        ("calli_slash.png",    "斩 断！", (255, 250, 220), (0, 240, 255),  (180, 20, 60)),
        ("calli_scrum.png",    "全论破！", (255, 248, 200), (255, 195, 30), (185, 25, 55)),
        ("calli_break.png",    "驳 倒！", (255, 255, 255), (255, 45, 120), (45, 5, 35)),
        ("calli_guilty.png",   "双真凶！", (255, 235, 120), (255, 50, 85),  (30, 5, 15)),
    ]
    W, H = 1480, 480
    rng = np.random.default_rng(777)

    for fname, txt, fg, glow, stroke in specs:
        surf = skia.Surface(W, H)
        cv = surf.getCanvas()
        cv.clear(skia.Color4f(0, 0, 0, 0))

        font = skia.Font(tf, 245 if len(txt) <= 4 else 215)
        font.setEmbolden(True)
        font.setSkewX(-0.22)

        # 飞溅墨点与高速斜线装饰
        for _ in range(45):
            px = rng.uniform(120, W - 120)
            py = rng.uniform(70, H - 70)
            r = rng.uniform(4, 24)
            col = glow if rng.random() > 0.35 else stroke
            cv.drawCircle(px, py, r, skia.Paint(AntiAlias=True, Color=skia.Color(col[0], col[1], col[2], int(rng.uniform(110, 220)))))

        bounds = font.measureText(txt)
        tx = (W - bounds) / 2.0
        ty = H * 0.70

        # 1. 外层强烈霓虹辉光
        p_g = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=44,
                         StrokeJoin=skia.Paint.kRound_Join,
                         Color=skia.Color(glow[0], glow[1], glow[2], 195),
                         MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18))
        cv.drawSimpleText(txt, tx, ty, font, p_g)

        # 2. 厚重立体阴影偏移
        p_sh = skia.Paint(AntiAlias=True, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=26,
                          StrokeJoin=skia.Paint.kRound_Join,
                          Color=skia.Color(0, 0, 0, 235))
        cv.drawSimpleText(txt, tx + 14, ty + 14, font, p_sh)

        # 3. 锐利主题粗描边
        p_st = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=24,
                          StrokeJoin=skia.Paint.kRound_Join,
                          Color=skia.Color(stroke[0], stroke[1], stroke[2], 255))
        cv.drawSimpleText(txt, tx, ty, font, p_st)

        # 4. 金属渐变主字面
        grad = skia.GradientShader.MakeLinear(
            [(0, ty - 220), (0, ty + 20)],
            [skia.Color(255, 255, 255, 255), skia.Color(fg[0], fg[1], fg[2], 255), skia.Color(glow[0], glow[1], glow[2], 255)],
            [0.0, 0.55, 1.0]
        )
        p_fill = skia.Paint(AntiAlias=True, Shader=grad)
        cv.drawSimpleText(txt, tx, ty, font, p_fill)

        # 5. 一道穿透文字的高速电光刀痕白闪线
        p_cut = skia.Paint(AntiAlias=True, StrokeWidth=7, Color=skia.Color(255, 255, 255, 215))
        cv.drawLine(tx - 60, ty - 75, tx + bounds + 80, ty - 115, p_cut)

        surf.makeImageSnapshot().save(os.path.join(OUT_DIR, fname), skia.kPNG)
    print("Built all 6 crisp zero-tofu calligraphy stamps!")


def build_gpt_round_icon():
    """制作反论对决顶部血槽右侧专用的银发龙娘 GPT 圆形光环头像 (112x112)。"""
    gpt = Image.open(os.path.join(V3_ART_DIR, "gpt_hd_03_sharp.png")).convert("RGBA")
    # 精准裁取头面部 (宽 667~706, 高 1080 -> 头部在 y=40..360)
    cx = gpt.width // 2
    crop = gpt.crop((cx - 175, 45, cx + 175, 395)).resize((96, 96), Image.Resampling.LANCZOS)
    surf = skia.Surface(112, 112)
    cv = surf.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    cv.drawCircle(56, 56, 52, skia.Paint(AntiAlias=True, Color=skia.Color(15, 35, 70, 255)))
    p = skia.Path(); p.addCircle(56, 56, 46)
    cv.save(); cv.clipPath(p, doAntiAlias=True)
    sk_c = skia.Image.fromarray(np.array(crop), colorType=skia.ColorType.kRGBA_8888_ColorType)
    cv.drawImage(sk_c, 8, 8)
    cv.restore()
    cv.drawCircle(56, 56, 48, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=skia.Color(0, 230, 255, 255)))
    cv.drawCircle(56, 56, 52, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=skia.Color(255, 255, 255, 220)))
    surf.makeImageSnapshot().save(os.path.join(OUT_DIR, "icon_gpt_round.png"), skia.kPNG)
    print("Built icon_gpt_round.png!")


if __name__ == "__main__":
    build_native_faces_and_badges()
    build_scrum_gpt_left()
    build_consent_cutin_gpt_sora()
    build_calligraphy_stamps()
    build_gpt_round_icon()
    print("ALL SDRA2 NATIVE ENHANCED ASSETS READY!")
