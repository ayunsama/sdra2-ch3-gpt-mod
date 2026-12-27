# -*- coding: utf-8 -*-
"""
《超级弹丸论破 Another 2》第三章 × 如月机关希望 AI（银发龙娘 GPT）
100% 血统纯正 SDRA2 (A2) 原版实机画风 × 弹丸 V3 极致音效与打击感 1080p OpenGL GPU 渲染器 (sdra2_render.py)

全面重构升级清单：
1. 严格还原原版 CommonEvent 53 半身特写机位 + 实心绒布背板讲台 (a2_podium_solid.png)，
   彻底杜绝任何腿部从木栏杆缝隙漏出的滑稽穿帮！
2. 彻底消灭不间断讨论与反论对决的傻瓜矩形框：100% 复刻 SDRA2 原版无框粗黑立体 3D 飞字
   （白字黑边 / 炽橙亮金脉冲弱点字 / 电冰蓝赞同字），叠加原版「瞄准发射！」飞字 +
   纯黑底 Screen 高精赛博狙击瞄准镜 (vfx_crosshair_v3.png) + 玻璃爆裂蛛网 VFX (vfx_glass_shatter.png)！
3. 赞同共鸣 Cut-in 100% 复刻 A2 原版双人斜切高速集中线 + 原版毛笔电蓝「同意」特效 (찬론논파 이펙트.png)！
4. 反论对决·真打 100% 融入 A2 原版黑黄警戒推拉边界 (결계1) + 蓝红高速斩击线条 + Codex 定制剑气 VFX +
   无框大字沿刀痕活生生物理斜切双半翻飞 + 2 帧 Hit-Stop 震颤！
5. 对立辩论 100% 还原 A2 原版黑白波普立体深井大厅 (a2_scrum_bg_hd) + 火焰黄金王座黑白鸦 +
   原版晶体 VS 图标 + 4v4 800x1100 侧身讲台立绘 + 原版橘白漫画 HIT 爆裂特效 + 原版第三章全论破！
6. 恐慌论战/节奏对决 100% 启用 SDRA2 第三章原版【五阶段爆甲重金属摇滚魔女音之小路奏】(챕터3 TTS 2-1..2-完) +
   原版第三章摇滚舞台 + 上下原版同款眼神菱格水晶条 (OTONOKOUJI KANADE vs KISARAGI GPT) + 霓虹节奏光轨！
7. 投票裁决启用原版裁判室王座霓虹转盘舞台 (v3_vote_stage.png)，全员 100% 纯正动漫日语配音（[JA VOICE]）！
"""
from __future__ import annotations
import os, sys, math, json, time, subprocess, argparse
from pathlib import Path
from functools import lru_cache

sys.path.insert(0, r"C:\Users\admin\Documents\Codex\2026-12-22\f-03-galgame-umineko-project-cn\work\lib")
sys.path.insert(0, r"G:\SDRA2_GPT_MOD\tools")
sys.path.insert(0, r"G:\SDRA2_GPT_MOD\video_sdra2")

import numpy as np
from PIL import Image
import skia
import glfw

from ch3_gpt_script import CHARS
from sdra2_story_data import CHAR_META, GPT_HD_MAP

ROOT = Path(r"G:\SDRA2_GPT_MOD\video_sdra2")
LOCAL_DIR = Path(__file__).resolve().parent
ORIG_CG_DIR = LOCAL_DIR / "orig_cgs"
ART_DIR = ROOT / "art"
V3_ART = Path(r"G:\SDRA2_GPT_MOD\video_v3\art")
PIC_DIR = Path(r"G:\SDRA2_GPT_MOD\game\Graphics\Pictures")
CACHE_DIR = ROOT / "cache"
PREV_DIR = ROOT / "previews"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
PREV_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1920, 1080
FPS = 30
FONT_BOLD_PATH = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_IMPACT_PATH = r"C:\Windows\Fonts\impact.ttf"
FONT_KAI_PATH = r"C:\Windows\Fonts\simkai.ttf"

TF_BOLD = skia.Typeface.MakeFromFile(FONT_BOLD_PATH)
TF_IMP = skia.Typeface.MakeFromFile(FONT_IMPACT_PATH)
TF_KAI = skia.Typeface.MakeFromFile(FONT_KAI_PATH) if os.path.exists(FONT_KAI_PATH) else TF_BOLD

# 原版 SDRA2 不间断讨论左上角人物眼神条精准文件名映射（100% 原版中文 PNG！）
A2_EYE_MAP = {
    "so": "학급재판(논스톱회의)-(인물)소라.png",
    "yo": "학급재판(논스톱회의)-(인물)카부야.png",
    "ka": "학급재판(논스톱회의)-(인물)카나데.png",
    "hi": "학급재판(논스톱회의)-(인물)히비키.png",
    "ir": "학급재판(논스톱회의)-(인물)니지우에.png",
    "sh": "학급재판(논스톱회의)-(인물)하시모토.png",
    "mk": "학급재판(논스톱회의)-(인물)산노지.png",
    "yu": "학급재판(논스톱회의)-(인물)마에다.png",
    "ni": "학급재판(논스톱회의)-(인물)요미우리.png",
    "ks": "학급재판(논스톱회의)-(인물)카사이.png",
    "ot": "학급재판(논스톱회의)-(인물)오오토리.png",
}


def clamp(v: float, a: float = 0.0, b: float = 1.0) -> float:
    return a if v < a else (b if v > b else v)


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_out_back(t: float) -> float:
    t = clamp(t)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


@lru_cache(512)
def load_skimg(path_str: str, flip_x: bool = False) -> skia.Image | None:
    if not path_str or not os.path.exists(path_str):
        return None
    im = Image.open(path_str).convert("RGBA")
    if flip_x:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    arr = np.ascontiguousarray(np.array(im, dtype=np.uint8))
    return skia.Image.fromarray(arr, colorType=skia.ColorType.kRGBA_8888_ColorType)


def load_sprite(sp_name: str) -> skia.Image | None:
    if sp_name in GPT_HD_MAP:
        return load_skimg(str(V3_ART / GPT_HD_MAP[sp_name]))
    if sp_name.startswith("스탠딩-GPT"):
        return load_skimg(str(V3_ART / "gpt_hd_01_calm.png"))
    p = PIC_DIR / f"{sp_name}.png"
    if p.exists():
        return load_skimg(str(p))
    return None


def load_pic(name: str, flip_x: bool = False) -> skia.Image | None:
    if name.startswith("CUSTOM:"):
        return load_skimg(str(ART_DIR / name[7:]), flip_x=flip_x)
    p1 = ART_DIR / name
    if p1.exists():
        return load_skimg(str(p1), flip_x=flip_x)
    p2 = V3_ART / name
    if p2.exists():
        return load_skimg(str(p2), flip_x=flip_x)
    p_cg = ORIG_CG_DIR / (name if name.endswith(".png") else f"{name}.png")
    if p_cg.exists():
        return load_skimg(str(p_cg), flip_x=flip_x)
    p3 = PIC_DIR / (name if name.endswith(".png") else f"{name}.png")
    if p3.exists():
        return load_skimg(str(p3), flip_x=flip_x)
    return None


def draw_img_cover(cv: skia.Canvas, img: skia.Image, rect: skia.Rect, paint: skia.Paint | None = None):
    iw, ih = img.width(), img.height()
    rw, rh = rect.width(), rect.height()
    sc = max(rw / iw, rh / ih)
    sw, sh = rw / sc, rh / sc
    sx = (iw - sw) * 0.5
    sy = (ih - sh) * 0.5
    cv.drawImageRect(img, skia.Rect.MakeXYWH(sx, sy, sw, sh), rect,
                     skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint)


def draw_img_fit(cv: skia.Canvas, img: skia.Image, rect: skia.Rect, paint: skia.Paint | None = None):
    iw, ih = img.width(), img.height()
    rw, rh = rect.width(), rect.height()
    sc = min(rw / iw, rh / ih)
    dw, dh = iw * sc, ih * sc
    dx = rect.x() + (rw - dw) * 0.5
    dy = rect.y() + (rh - dh) * 0.5
    cv.drawImageRect(img, skia.Rect.MakeWH(iw, ih), skia.Rect.MakeXYWH(dx, dy, dw, dh),
                     skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint)


def draw_screen_vfx(cv: skia.Canvas, img: skia.Image | None, rect: skia.Rect, alpha: float = 1.0):
    """以 BlendMode.kScreen 叠加纯黑底高级 VFX（彻底透明去黑底，保留全部光效火花与裂纹！）。"""
    if img is None or alpha <= 0.01:
        return
    p = skia.Paint(AntiAlias=True, Alphaf=clamp(alpha), BlendMode=skia.BlendMode.kScreen)
    cv.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()), rect,
                     skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)


def draw_text_outlined(cv: skia.Canvas, text: str, x: float, y: float, font: skia.Font,
                       fg: int, stroke: int = skia.Color(0, 0, 0, 240), stroke_w: float = 6.0):
    if stroke_w > 0:
        ps = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=stroke_w,
                        StrokeJoin=skia.Paint.kRound_Join, Color=stroke)
        cv.drawSimpleText(text, x, y, font, ps)
    cv.drawSimpleText(text, x, y, font, skia.Paint(AntiAlias=True, Color=fg))


def draw_a2_floating_word(cv: skia.Canvas, text: str, x: float, y: float, font: skia.Font,
                          style: str = "white", alpha: int = 255):
    """
    100% 复刻 SDRA2 (A2) 原版无框粗黑立体飞字（绝对没有傻瓜矩形方框！！）：
    - style='white'  ：原版 챕터3 논스톱P1-1 同款，纯白渐变 + 3D 粗黑立体阴影挤出 + 锐利黑描边；
    - style='weak'   ：原版 챕터3 TTS1-발언1 同款，亮金橙渐变 + 暖橙外发光 + 厚重 3D 粗黑描边；
    - style='consent'：电光冰蓝渐变 + 冰蓝外发光 + 厚重 3D 粗黑描边；
    - style='rebuttal_weak'：原版 챕터1 반론1-반박1 同款，高饱和荧光翡翠青渐变 + 粗黑描边！
    """
    if alpha <= 4:
        return
    # 1. 外发光（仅弱点/赞同弹）
    if style in ("weak", "consent", "rebuttal_weak"):
        gcol = (skia.Color(255, 110, 10, int(alpha * 0.85)) if style == "weak" else
                skia.Color(0, 215, 255, int(alpha * 0.85)) if style == "consent" else
                skia.Color(30, 255, 190, int(alpha * 0.85)))
        pg = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=26,
                        StrokeJoin=skia.Paint.kRound_Join, Color=gcol,
                        MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12))
        cv.drawSimpleText(text, x, y, font, pg)

    # 2. 3D 立体阴影挤出（偏移 +9,+10 营造漫画飞字厚重实体感！）
    psh = skia.Paint(AntiAlias=True, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=18,
                     StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(6, 8, 16, int(alpha * 0.88)))
    cv.drawSimpleText(text, x + 8, y + 9, font, psh)

    # 3. 极锐利原版粗黑漫画描边
    pst = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=16,
                     StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(0, 0, 0, alpha))
    cv.drawSimpleText(text, x, y, font, pst)

    # 4. 鲜艳金属动漫字面渐变填充
    if style == "weak":
        c_top, c_bot = skia.Color(255, 245, 140, alpha), skia.Color(255, 132, 10, alpha)
    elif style == "consent":
        c_top, c_bot = skia.Color(235, 255, 255, alpha), skia.Color(0, 200, 255, alpha)
    elif style == "rebuttal_weak":
        c_top, c_bot = skia.Color(225, 255, 245, alpha), skia.Color(15, 240, 175, alpha)
    else:
        c_top, c_bot = skia.Color(255, 255, 255, alpha), skia.Color(218, 226, 240, alpha)
    grad = skia.GradientShader.MakeLinear([(0, y - 62), (0, y + 12)], [c_top, c_bot])
    cv.drawSimpleText(text, x, y, font, skia.Paint(AntiAlias=True, Shader=grad))


def wrap_cn_lines(text: str, font: skia.Font, max_w: float, max_lines: int = 3) -> list[str]:
    no_head = set("，。！？、；：”’）】》—…")
    lines = []
    cur = ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        if font.measureText(cur + ch) > max_w and cur:
            if ch in no_head:
                cur += ch
                lines.append(cur)
                cur = ""
                continue
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[: max_lines - 1] + ["".join(lines[max_lines - 1 :])]
    return lines


def draw_highlighted_wrapped_text(cv: skia.Canvas, text: str, highlights: list[str],
                                  x: float, y: float, font: skia.Font, max_w: float,
                                  line_h: float = 48.0, max_lines: int = 3):
    lines = wrap_cn_lines(text, font, max_w, max_lines=max_lines)
    hl_mask = [False] * len(text)
    for kw in highlights:
        idx = text.find(kw)
        while idx != -1:
            for k in range(idx, min(len(text), idx + len(kw))):
                hl_mask[k] = True
            idx = text.find(kw, idx + max(1, len(kw)))

    cursor_idx = 0
    for li, line in enumerate(lines):
        ly = y + li * line_h
        segs = []
        cur_seg = ""
        cur_hl = False
        for c in line:
            pos = text.find(c, cursor_idx)
            is_h = hl_mask[pos] if (0 <= pos < len(hl_mask)) else False
            if pos != -1:
                cursor_idx = pos + 1
            if cur_seg and is_h != cur_hl:
                segs.append((cur_seg, cur_hl))
                cur_seg = c
                cur_hl = is_h
            else:
                if not cur_seg:
                    cur_hl = is_h
                cur_seg += c
        if cur_seg:
            segs.append((cur_seg, cur_hl))

        cx = x
        for seg_txt, is_h in segs:
            col = skia.Color(255, 222, 85, 255) if is_h else skia.Color(248, 252, 255, 255)
            draw_text_outlined(cv, seg_txt, cx, ly, font, col, skia.Color(6, 10, 22, 240), 5.5)
            cx += font.measureText(seg_txt)


class SDRA2Renderer:
    """100% 血统纯正 SDRA2 (A2) 实机画风 × 弹丸 V3 打击感 1080p GPU 渲染引擎。"""

    def __init__(self, tl: dict, voice_manifest: dict):
        self.tl = tl
        self.vman = voice_manifest
        self.shots = tl["shots"]
        self.total_frames = tl["total_frames"]

        # 原版 SDRA2 高清素材
        self.bg_hall = load_pic("챕터3 학급재판장.png")
        self.bg_mc = load_pic("챕터3 학급재판장(모노크로우).png")
        self.bg_flashback = load_pic("회상배경-학급재판장(챕터3).png")
        self.podium_solid = load_pic("CUSTOM:a2_podium_solid.png")
        self.case03_badge = load_pic("CUSTOM:case03_badge.png")
        self.revolver_drum = load_pic("CUSTOM:revolver_drum.png")
        self.a2_fire_fx = load_pic("학급재판(논스톱회의)-발사.png")
        self.a2_consent_fx = load_pic("찬론논파 이펙트.png")
        self.ka_rebuttal_cut = load_pic("반론-오토노코지카나데.png")
        self.a2_rb_border = load_pic("학급재판(반론쇼다운)-결계1.png")
        self.a2_rb_cutframe = load_pic("학급재판(반론쇼다운)-반박컷신.png")
        self.a2_rb_cyan_lines = [load_pic(f"CUSTOM:a2_rebuttal_cyan_line{i}.png") for i in (1, 2, 3)]
        self.a2_rb_red_lines = [load_pic(f"학급재판(반론쇼다운)-라인{i}.png") for i in (1, 2, 3)]
        self.chibi_ka = load_pic("CUSTOM:chibi_kanade.png")
        self.icon_gpt = load_pic("CUSTOM:icon_gpt_round.png")

        # 原版 A2 对立辩论 & 第三章恐慌论战素材
        self.a2_scrum_bg = load_pic("CUSTOM:a2_scrum_bg_hd.png")
        self.a2_scrum_mc = load_pic("논의스크럼-모노크로우.png")
        self.a2_scrum_vs = load_pic("학급재판(논의스크럼)-VS.png")
        self.a2_scrum_hit = load_pic("학급재판(논의스크럼)-HIT이펙트.png")
        self.scrum_all_break = load_pic("CUSTOM:scrum_all_break_gpt_1080p.png") or load_pic("학급재판(논의스크럼)-전논파(챕터3).png")

        self.tts_stage_bg = load_pic("챕터3 TTS-배경.png")
        self.a2_tts_hud = load_pic("CUSTOM:a2_tts_hud_gpt_vs_ka.png")
        # 五阶段原版 A2 重金属摇滚魔女音之小路奏爆甲立绘！！
        self.kanade_rock_stages = [
            load_pic("챕터3 TTS 2-1.png"),
            load_pic("챕터3 TTS 2-2.png"),
            load_pic("챕터3 TTS 2-3.png"),
            load_pic("챕터3 TTS 2-4.png"),
            load_pic("챕터3 TTS 2-完.png"),
        ]

        # 原版 A2 不间断讨论全套实机 HUD 散件 PNG（100% 照抄原版！）
        self.a2_ns_prog_bg = load_pic("학급재판(논스톱회의)-진행률.png")
        self.a2_ns_prog_dot = load_pic("학급재판(논스톱회의)-진행률 바.png")
        self.a2_ns_status = load_pic("학급재판(논스톱회의)-스테이터스.png")
        self.a2_ns_hp = load_pic("학급재판(논스톱회의)-스테이터스,HP7개.png")
        self.a2_ns_star = load_pic("학급재판(논스톱회의)-스테이터스,발언5개.png")
        self.a2_ns_drum_red = load_pic("학급재판(논스톱회의)-탄창.png")
        self.a2_ns_drum_blue = load_pic("학급재판(찬론리프레시)-탄창.png")
        self.a2_ns_skip = load_pic("학급재판(논스톱회의)-페이즈스킵.png")
        self.a2_ns_crosshair = load_pic("CHAR-재판크로스헤어.png")
        self.a2_ns_ring = load_pic("학급재판(논스톱회의)-이펙트1.png")
        self.a2_ns_eyes = {k: load_pic(v) for k, v in A2_EYE_MAP.items()}
        self.gpt_side_clean = load_pic("CUSTOM:gpt_side_clean_nobg.png")
        self.gpt_fullbody_clean = load_pic("CUSTOM:gpt_fullbody_clean.png")
        # Codex 新绘 GPT 特化风格重磅资产（高空俯视 A2 裁判庭 / 4 张暴力泼墨书法 / GPT 银龙多发言弹左轮！）
        self.v3_overhead_court = load_pic("CUSTOM:v3_overhead_court_gpt.png")
        self.calli_refute_codex = load_pic("CUSTOM:calli_refute_burst_clean.png")
        self.calli_consent_codex = load_pic("CUSTOM:calli_consent_burst_clean.png")
        self.calli_slash_codex = load_pic("CUSTOM:calli_slash_burst_clean.png")
        self.calli_break_codex = load_pic("CUSTOM:calli_break_burst_clean.png")
        self.calli_allbreak_codex = load_pic("CUSTOM:calli_allbreak_burst_clean.png")
        self.gpt_revolver_custom = load_pic("CUSTOM:gpt_revolver_hud_clean.png")
        self.gpt_revolver_frame = load_pic("CUSTOM:gpt_revolver_frame_only.png")
        self.gpt_revolver_cyl = load_pic("CUSTOM:gpt_revolver_cylinder.png")
        self.gpt_bullet_mid = load_pic("CUSTOM:gpt_bullet_mid.png")
        # Codex 定制 V3 级对立辩论专属 UI 套件（蓝红金属尖弹条 / 粉蓝发光六边形核心 / 蓝红终极推力火箭 / 同画风 VS&GPT 徽章！）
        self.scrum_ui_bul_blue = load_pic("CUSTOM:scrum_ui_bullet_blue_clean.png")
        self.scrum_ui_bul_red = load_pic("CUSTOM:scrum_ui_bullet_red_clean.png")
        self.scrum_ui_hex = load_pic("CUSTOM:scrum_ui_center_hex_clean.png")
        self.scrum_ui_rocket_blue = load_pic("CUSTOM:scrum_ui_rocket_blue_clean.png")
        self.scrum_ui_rocket_red = load_pic("CUSTOM:scrum_ui_rocket_red_clean.png")
        self.scrum_badge_vs = load_pic("CUSTOM:scrum_badge_vs_clean.png")
        self.scrum_badge_gpt = load_pic("CUSTOM:scrum_badge_gpt_clean.png")
        # Codex 定制恐慌论战赛博判定准星环 & 三色摇滚晶体音符核！
        self.arm_cursor_ring = load_pic("CUSTOM:arm_cursor_ring_clean.png")
        self.arm_note_sprites = [
            load_pic("CUSTOM:arm_note_cyan_clean.png"),
            load_pic("CUSTOM:arm_note_pink_clean.png"),
            load_pic("CUSTOM:arm_note_gold_clean.png"),
            load_pic("CUSTOM:arm_note_cyan_clean.png"),
        ]

        # 高清 AI 生成商业级纯黑底 Screen VFX 与舞台（自动挂载 Codex 新生图！）
        self.vfx_crosshair = load_pic("CUSTOM:vfx_crosshair_v3.png")
        self.vfx_shatter = load_pic("CUSTOM:vfx_glass_shatter.png")
        self.vfx_blade_slash = load_pic("CUSTOM:a2_blade_slash_vfx.png")
        self.vfx_sword_flash = load_pic("CUSTOM:a2_sword_flash_vfx.png")
        self.gpt_slash_cutin = load_pic("CUSTOM:a2_gpt_slash_cutin.png")
        self.duel_bg = load_pic("v3_duel_stage_bg.png")
        self.vote_stage_bg = load_pic("v3_vote_stage.png")
        self.climax_reveal_img = load_pic("챕터3 클라이맥스 결말-범인정체.png")
        self.climax_bg_img = load_pic("챕터3 클라이맥스 결말-배경.png")

        self.faces = {ch: load_pic(f"CUSTOM:face_{ch}.png") for ch in CHAR_META}

        # 全字库高锐度字体
        self.f_name = skia.Font(TF_BOLD, 34); self.f_name.setEmbolden(True)
        self.f_en = skia.Font(TF_IMP, 18)
        self.f_sub = skia.Font(TF_BOLD, 34)
        self.f_sub_sm = skia.Font(TF_BOLD, 28)
        # 底部实机对话框专属大号高锐度字体（48px 大字 + 42px 角色名，大屏/窗口清晰饱满！）
        self.f_dialog_name = skia.Font(TF_BOLD, 42); self.f_dialog_name.setEmbolden(True)
        self.f_dialog_en = skia.Font(TF_IMP, 22)
        self.f_dialog_lg = skia.Font(TF_BOLD, 48); self.f_dialog_lg.setEmbolden(True)
        self.f_dialog_md = skia.Font(TF_BOLD, 42); self.f_dialog_md.setEmbolden(True)
        self.f_dialog_sm = skia.Font(TF_BOLD, 38); self.f_dialog_sm.setEmbolden(True)
        self.f_hud = skia.Font(TF_IMP, 24)
        self.f_badge = skia.Font(TF_BOLD, 22); self.f_badge.setEmbolden(True)
        self.f_timer = skia.Font(TF_IMP, 46)
        self.f_title = skia.Font(TF_BOLD, 56); self.f_title.setEmbolden(True)
        self.f_float = skia.Font(TF_BOLD, 88); self.f_float.setEmbolden(True)
        self.f_float_md = skia.Font(TF_BOLD, 68); self.f_float_md.setEmbolden(True)
        self.f_kw = skia.Font(TF_BOLD, 50); self.f_kw.setEmbolden(True)
        self.f_imp_big = skia.Font(TF_IMP, 118)
        self.f_calli_a = skia.Font(TF_KAI, 232); self.f_calli_a.setEmbolden(True); self.f_calli_a.setSkewX(-0.14)
        self.f_calli_b = skia.Font(TF_KAI, 250); self.f_calli_b.setEmbolden(True); self.f_calli_b.setSkewX(-0.14)

        self._shot_starts = [s["f"] for s in self.shots]
        self._face_crop_cache: dict[tuple[str, str], skia.Image | None] = {}
        self._init_dynamic_shot_state()

    def _init_dynamic_shot_state(self):
        """Precompute dynamic flanking expressions and consecutive CG run indices across shots."""
        # Map sprite prefix (e.g. "스탠딩-카나데") -> character id ("ka")
        prefix_to_ch: dict[str, str] = {}
        for cid, cinfo in CHARS.items():
            dsp = cinfo.get("default", "")
            if "," in dsp:
                prefix_to_ch[dsp.split(",")[0]] = cid

        last_sp_by_ch: dict[str, str] = {cid: cinfo.get("default", "") for cid, cinfo in CHARS.items()}
        self._flank_sp_map: dict[int, tuple[str, str]] = {}
        self._cg_run_map: dict[int, int] = {}

        prev_cg = ""
        cg_run_idx = 0
        for idx, s in enumerate(self.shots):
            styp = s.get("typ", "")
            if styp in ("court", "nonstop_stmt"):
                ch = s.get("ch", "")
                sp = s.get("sp", "")
                if ch in CHARS and sp:
                    last_sp_by_ch[ch] = sp
                if styp == "court" and ch in CHARS and ch != "mc":
                    info = CHARS[ch]
                    l_def = info["left"]
                    r_def = info["right"]
                    l_ch = prefix_to_ch.get(l_def.split(",")[0], "") if "," in l_def else ""
                    r_ch = prefix_to_ch.get(r_def.split(",")[0], "") if "," in r_def else ""
                    l_sp = s.get("left_sp") or (last_sp_by_ch.get(l_ch) if l_ch else None) or l_def
                    r_sp = s.get("right_sp") or (last_sp_by_ch.get(r_ch) if r_ch else None) or r_def
                    self._flank_sp_map[idx] = (l_sp, r_sp)
            if styp == "court":
                cg_nm = s.get("cg") or ""
                if cg_nm and cg_nm == prev_cg:
                    cg_run_idx += 1
                else:
                    cg_run_idx = 0
                prev_cg = cg_nm
                self._cg_run_map[idx] = cg_run_idx
            else:
                prev_cg = ""
                cg_run_idx = 0

    def get_dynamic_face(self, ch: str, sp_name: str | None) -> skia.Image | None:
        """Crop the upper head/expression region from the current sprite, falling back to static face."""
        if not sp_name:
            return self.faces.get(ch)
        key = (ch, sp_name)
        if key in self._face_crop_cache:
            return self._face_crop_cache[key]
        img = load_sprite(sp_name)
        if img is None:
            fb = self.faces.get(ch)
            self._face_crop_cache[key] = fb
            return fb
        iw, ih = img.width(), img.height()
        # Tight upper-body portrait crop tuned for A2 standing sprites and GPT HD sprites
        if ch == "gpt":
            cw = int(iw * 0.56)
            ch_h = int(ih * 0.34)
            cx = (iw - cw) // 2
            cy = int(ih * 0.02)
        elif ch == "mc":
            cw = int(iw * 0.72)
            ch_h = int(ih * 0.62)
            cx = (iw - cw) // 2
            cy = int(ih * 0.04)
        else:
            cw = int(iw * 0.46)
            ch_h = int(ih * 0.30)
            cx = (iw - cw) // 2
            cy = int(ih * 0.03)
        subset = img.makeSubset(skia.IRect.MakeXYWH(max(0, cx), max(0, cy), max(1, min(cw, iw - cx)), max(1, min(ch_h, ih - cy))))
        if subset is None:
            subset = self.faces.get(ch)
        self._face_crop_cache[key] = subset
        return subset

    def voice_amp(self, vkey: str | None, local_f: int, offset_f: int = 3) -> float:
        if not vkey or vkey not in self.vman:
            return 0.0
        idx = local_f - offset_f
        env = self.vman[vkey]["env"]
        if 0 <= idx < len(env):
            return float(env[idx])
        return 0.0

    def find_shot(self, gf: int) -> tuple[dict, int]:
        lo, hi = 0, len(self._shot_starts) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if self._shot_starts[mid] <= gf:
                lo = mid + 1
            else:
                hi = mid - 1
        idx = max(0, hi)
        s = self.shots[idx]
        self._cur_shot_idx = idx
        return s, gf - s["f"]

    # ------------------------------------------------------------------
    # 原版 SDRA2 公共实机图层（360° 环景 + 半身特写机位 + 实心绒布顶檐讲台！）
    # ------------------------------------------------------------------
    def draw_hall_panorama(self, cv: skia.Canvas, ang_deg: float, is_mc: bool = False,
                           zoom: float = 1.0, epilogue_glow: bool = False, flashback: bool = False):
        cv.save()
        if zoom != 1.0:
            cv.translate(W * 0.5, H * 0.42)
            cv.scale(zoom, zoom)
            cv.translate(-W * 0.5, -H * 0.42)
        if flashback and self.bg_flashback is not None:
            draw_img_cover(cv, self.bg_flashback, skia.Rect.MakeWH(W, H))
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(12, 16, 26, 130)))
            fb_vig = skia.GradientShader.MakeRadial(
                center=(W * 0.5, H * 0.44), radius=W * 0.60,
                colors=[skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 175)], positions=[0.45, 1.0]
            )
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=fb_vig))
        elif is_mc and self.bg_mc is not None:
            draw_img_cover(cv, self.bg_mc, skia.Rect.MakeWH(W, H))
        elif self.bg_hall is not None:
            scale = H / float(self.bg_hall.height())
            pw = self.bg_hall.width() * scale
            off = ((ang_deg % 360.0) / 360.0) * pw
            samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
            for k in (-1, 0, 1):
                dx = -off + k * pw
                if dx + pw >= -10 and dx <= W + 10:
                    cv.drawImageRect(self.bg_hall,
                                     skia.Rect.MakeWH(self.bg_hall.width(), self.bg_hall.height()),
                                     skia.Rect.MakeXYWH(dx, 0, pw, H), samp, None)
        if epilogue_glow:
            g = skia.GradientShader.MakeLinear(
                [(0, 0), (0, H)],
                [skia.Color(40, 145, 255, 85), skia.Color(180, 235, 255, 40), skia.Color(10, 25, 65, 110)],
                [0.0, 0.55, 1.0]
            )
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
        cv.restore()

    def draw_a2_podium(self, cv: skia.Canvas, ang_deg: float, y_top: float = 702.0):
        """
        严格对齐原版 CommonEvent 53：讲台顶檐位于 y=702，带深暗实心背板完全封死栏杆缝隙，
        只露优雅雕花红木上檐，人物稳稳立于讲台之后绝不漏出小腿穿帮！
        """
        if self.podium_solid is None:
            return
        scale = 1.15
        pw = self.podium_solid.width() * scale
        ph = self.podium_solid.height() * scale
        off = (((ang_deg * 1.18) % 360.0) / 360.0) * pw
        samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        for k in (-1, 0, 1):
            dx = -off + k * pw
            if dx + pw >= -10 and dx <= W + 10:
                cv.drawImageRect(self.podium_solid,
                                 skia.Rect.MakeWH(self.podium_solid.width(), self.podium_solid.height()),
                                 skia.Rect.MakeXYWH(dx, y_top, pw, ph), samp, None)

    def draw_sprite_bust(self, cv: skia.Canvas, sp_name: str, cx: float, top_y: float,
                         target_h: float, alpha: int = 255, dim: float = 1.0, is_gpt_holo: bool = False):
        """以头顶 top_y 定位角色半身特写（100% 复刻原版 SDRA2 头肩腰大特写构图，腿部自然裁在讲台以下！）。"""
        img = load_sprite(sp_name)
        if img is None:
            return
        sc = target_h / float(img.height())
        dw = img.width() * sc
        dh = target_h
        dx = cx - dw * 0.5
        dy = top_y
        paint = skia.Paint(AntiAlias=True, Alphaf=alpha / 255.0)
        if dim < 0.99:
            paint.setColorFilter(skia.ColorFilters.Matrix([dim,0,0,0,0, 0,dim,0,0,0, 0,0,dim,0,0, 0,0,0,alpha/255.0,0]))
        if is_gpt_holo:
            g = skia.GradientShader.MakeRadial((cx, top_y + dh * 0.28), dh * 0.34,
                                               [skia.Color(40, 210, 255, 85), skia.Color(0, 110, 255, 0)])
            cv.drawCircle(cx, top_y + dh * 0.28, dh * 0.34, skia.Paint(Shader=g))
        cv.drawImageRect(img, skia.Rect.MakeWH(img.width(), img.height()),
                         skia.Rect.MakeXYWH(dx, dy, dw, dh),
                         skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), paint)

    def draw_sdra2_top_hud(self, cv: skia.Canvas, gf: int, sub_tag: str = "CLASS TRIAL · CHAPTER 03"):
        cv.drawRect(skia.Rect.MakeWH(W, 56), skia.Paint(Color=skia.Color(8, 10, 18, 205)))
        cv.drawLine(0, 56, W, 56, skia.Paint(StrokeWidth=2.5, Color=skia.Color(235, 45, 80, 230)))
        scroll_txt = f"   {sub_tag}   ///   SUPER DANGANRONPA ANOTHER 2   ///   KISARAGI AI TERMINAL · GPT   "
        tw = self.f_hud.measureText(scroll_txt)
        ox = -((gf * 2.2) % tw)
        p_t = skia.Paint(AntiAlias=True, Color=skia.Color(220, 235, 255, 165))
        x = ox + 280
        while x < W + tw:
            cv.drawSimpleText(scroll_txt, x, 37, self.f_hud, p_t)
            x += tw
        if self.case03_badge is not None:
            cv.drawImageRect(self.case03_badge,
                             skia.Rect.MakeWH(self.case03_badge.width(), self.case03_badge.height()),
                             skia.Rect.MakeXYWH(0, 0, 305, 62),
                             skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)

    def draw_sdra2_dialog_box(self, cv: skia.Canvas, ch: str, text: str, highlights: list[str],
                              local_f: int, total_n: int, show_face: bool = True, sp_name: str | None = None):
        meta = CHAR_META[ch]
        c1, c2 = meta["c1"], meta["c2"]

        fimg = self.get_dynamic_face(ch, sp_name) if show_face else None
        if fimg is not None:
            slide = (1.0 - ease_out_cubic(local_f / 6.0)) * -42.0
            aspect = fimg.width() / float(max(1, fimg.height()))
            fw = 216.0
            fh = fw / max(0.35, aspect)
            if fh > 280.0:
                fh = 280.0
                fw = fh * aspect
            r_face = skia.Rect.MakeXYWH(20 + slide, 74, fw, fh)
            # Subtle dark backdrop plate so transparent head crops read sharply over bright CGs
            cv.drawRect(r_face.makeOutset(5, 5), skia.Paint(Color=skia.Color(8, 12, 22, 225)))
            bg_grad = skia.GradientShader.MakeLinear(
                [(r_face.left(), r_face.top()), (r_face.left(), r_face.bottom())],
                [skia.Color(c1[0] // 2, c1[1] // 2, c1[2] // 2, 220), skia.Color(10, 14, 24, 240)],
                [0.0, 1.0],
            )
            cv.drawRect(r_face, skia.Paint(Shader=bg_grad))
            cv.save()
            cv.clipRect(r_face)
            cv.drawImageRect(fimg, skia.Rect.MakeWH(fimg.width(), fimg.height()), r_face,
                             skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)
            cv.restore()
            cv.drawRect(r_face, skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=3.0,
                                           Color=skia.Color(c2[0], c2[1], c2[2], 240)))

        box_y = 834.0
        # 100% 不透明深海冷蓝黑实底渐变框（彻底删除像透明图层马赛克的黑白棋盘格！干净高级！）
        box_grad = skia.GradientShader.MakeLinear(
            [(0, box_y), (W * 0.72, H)],
            [skia.Color(14, 24, 44, 255), skia.Color(10, 15, 28, 255), skia.Color(7, 10, 18, 255)],
            [0.0, 0.45, 1.0]
        )
        cv.drawRect(skia.Rect.MakeXYWH(0, box_y, W, H - box_y), skia.Paint(Shader=box_grad))
        # 左侧极克制的冷蓝斜向科技光丝纹理（绝不出现任何棋盘格马赛克！）
        cv.save()
        cv.clipRect(skia.Rect.MakeXYWH(0, box_y, 760, H - box_y))
        for si in range(3):
            sx0 = 42 + si * 34
            cv.drawLine(sx0, H, sx0 + 185, box_y,
                        skia.Paint(AntiAlias=True, StrokeWidth=3.0 - si * 0.7,
                                   Color=skia.Color(c2[0], c2[1], c2[2], 38 - si * 10)))
        cv.restore()

        # 实心双色上分隔条（alpha=255 无缝封边）
        cv.drawRect(skia.Rect.MakeXYWH(0, box_y - 16, W, 11), skia.Paint(Color=skia.Color(208, 212, 224, 255)))
        cv.drawRect(skia.Rect.MakeXYWH(0, box_y - 5, W, 6), skia.Paint(Color=skia.Color(c2[0], c2[1], c2[2], 255)))

        bar_y, bar_h = 758.0, 60.0
        name_grad = skia.GradientShader.MakeLinear(
            [(0, bar_y), (1240, bar_y)],
            [skia.Color(c1[0], c1[1], c1[2], 255), skia.Color(c2[0], c2[1], c2[2], 245), skia.Color(c2[0], c2[1], c2[2], 0)],
            [0.0, 0.62, 1.0]
        )
        cv.drawRect(skia.Rect.MakeXYWH(0, bar_y, 1240, bar_h), skia.Paint(Shader=name_grad))
        draw_text_outlined(cv, meta["name"], 42, bar_y + 45, self.f_dialog_name,
                           skia.Color(255, 255, 255, 255), skia.Color(8, 12, 22, 250), 5.5)
        nw = self.f_dialog_name.measureText(meta["name"])
        vtag = "[JP VOICE]" if ch == "gpt" else "[A2 SE VOICE]"
        cv.drawSimpleText(f"  //  {meta['en']}  {vtag}", 48 + nw, bar_y + 42, self.f_dialog_en,
                          skia.Paint(AntiAlias=True, Color=skia.Color(240, 248, 255, 232)))

        # 自适应大号清晰对话框正文：优先 48px 加粗大字（2行饱满大气），超长句平滑降档 42px/38px 永不截断！
        max_tw = 1784.0
        if len(wrap_cn_lines(text, self.f_dialog_lg, max_tw, max_lines=9)) <= 3:
            use_f, use_lh, start_dy = self.f_dialog_lg, 66.0, 68.0
        elif len(wrap_cn_lines(text, self.f_dialog_md, max_tw, max_lines=9)) <= 3:
            use_f, use_lh, start_dy = self.f_dialog_md, 60.0, 62.0
        else:
            use_f, use_lh, start_dy = self.f_dialog_sm, 54.0, 56.0

        draw_highlighted_wrapped_text(cv, text, highlights, 68, box_y + start_dy, use_f,
                                      max_w=max_tw, line_h=use_lh, max_lines=3)

        if (local_f // 10) % 2 == 0:
            tri = skia.Path()
            tri.moveTo(W - 64, H - 36); tri.lineTo(W - 40, H - 36); tri.lineTo(W - 52, H - 20); tri.close()
            cv.drawPath(tri, skia.Paint(AntiAlias=True, Color=skia.Color(c2[0], c2[1], c2[2], 235)))

    # ------------------------------------------------------------------
    # 镜头渲染实现
    # ------------------------------------------------------------------
    def render_title_card(self, cv: skia.Canvas, s: dict, lf: int):
        self.draw_hall_panorama(cv, lf * 0.45, zoom=1.06)
        cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(6, 12, 26, 175)))
        self.draw_sprite_bust(cv, "스탠딩-GPT,01_calm", 1485, 35, 1120, alpha=240, is_gpt_holo=True)
        p = ease_out_cubic(lf / 18.0)
        sx = -120 * (1.0 - p)
        cv.drawRect(skia.Rect.MakeXYWH(115 + sx, 315, 10, 320), skia.Paint(Color=skia.Color(0, 225, 255, 255)))
        if self.case03_badge:
            cv.drawImageRect(self.case03_badge, skia.Rect.MakeWH(self.case03_badge.width(), self.case03_badge.height()),
                             skia.Rect.MakeXYWH(148 + sx, 305, 270, 56),
                             skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)
        draw_text_outlined(cv, s["title"], 148 + sx, 435, self.f_title,
                           skia.Color(255, 255, 255, 255), skia.Color(0, 45, 110, 240), 8.0)
        draw_text_outlined(cv, s["subtitle"], 150 + sx, 515, self.f_name,
                           skia.Color(125, 235, 255, 255), skia.Color(0, 15, 45, 235), 5.0)
        draw_text_outlined(cv, s["tag"], 150 + sx, 585, self.f_sub_sm,
                           skia.Color(255, 215, 90, 255), skia.Color(20, 10, 0, 235), 4.0)

    def render_court(self, cv: skia.Canvas, s: dict, lf: int, gf: int):
        ch = s["ch"]
        is_mc = (ch == "mc")
        t_cam = ease_out_cubic(lf / 14.0)
        ang = s["ang_from"] + (s["ang_to"] - s["ang_from"]) * t_cam
        zoom = 1.07 if s.get("dramatic") else (1.0 + 0.010 * math.sin(gf * 0.03))

        ox, oy = 0.0, 0.0
        if s.get("shake") and lf < 16:
            dec = (1.0 - lf / 16.0) * s["shake"] * 2.2
            ox = math.sin(lf * 2.7) * dec
            oy = math.cos(lf * 3.4) * dec

        cg_name = s.get("cg") or ""
        is_flashback = bool(s.get("flashback")) or s.get("bg_mode") == "flashback" or (
            cg_name in {"CG-오토노코지 카나데", "CG-1st void", "CG-심해"}
        )

        cv.save()
        cv.translate(ox, oy)
        self.draw_hall_panorama(cv, ang, is_mc=is_mc, zoom=zoom,
                                epilogue_glow=s.get("epilogue_glow", False),
                                flashback=is_flashback)

        amp = self.voice_amp(s.get("vkey"), lf)
        talk_bounce = amp * 9.0
        if is_mc:
            self.draw_sprite_bust(cv, s["sp"], W * 0.5, 210 - talk_bounce, 560)
        else:
            info = CHARS[ch]
            flank_l, flank_r = self._flank_sp_map.get(getattr(self, "_cur_shot_idx", -1), (info["left"], info["right"]))
            # 100% 复刻原版 SDRA2 CommonEvent 53 大半身特写比例（腰部以下全部隐于实心木讲台之后，彻底零漏腿！）
            self.draw_sprite_bust(cv, flank_l, 365, 165, 1260, dim=0.54)
            self.draw_sprite_bust(cv, flank_r, 1555, 165, 1260, dim=0.54)
            center_h = 1520 if ch == "gpt" else 1440
            top_y = (62 if ch == "gpt" else 76) - talk_bounce
            if s.get("dramatic"):
                center_h *= 1.05
                top_y -= 18
            self.draw_sprite_bust(cv, s["sp"], W * 0.5, top_y, center_h, is_gpt_holo=(ch == "gpt"))
            self.draw_a2_podium(cv, ang, y_top=702.0)

        if s.get("epilogue_glow"):
            for i in range(28):
                px = ((i * 197 + gf * (1.2 + (i % 3) * 0.4)) % (W + 80)) - 40
                py = H - ((i * 113 + gf * (1.5 + (i % 4) * 0.35)) % (H + 60))
                cv.drawCircle(px, py, 2.5 + (i % 4) * 1.4, skia.Paint(AntiAlias=True, Color=skia.Color(165, 240, 255, 165)))

        if cg_name:
            cg_img = load_pic(cg_name)
            if cg_img is not None:
                run_idx = self._cg_run_map.get(getattr(self, "_cur_shot_idx", -1), 0)
                FULLSCREEN_CGS = {
                    "CG-챕터3 피해자", "CG-챕터3 범인1", "CG-챕터3 범인2",
                    "CG-심해", "CG-오토노코지 카나데", "CG-화형식",
                    "CG-범인의 정체(카메라)", "CG-범인의 정체", "CG-열어어어어",
                    "CG-챕터3 엘리베이터", "CG-1st void", "CG-신탁의서3",
                    "학급재판준비-챕터3",
                }
                CUTOUT_DRAMATIC_CGS = {
                    "학급재판 개시-챕터3 피해자", "학급재판 개시-챕터3 범인1", "학급재판 개시-챕터3 범인2",
                    "챕터3 TTS 1-1", "챕터3 TTS 1-2", "챕터3 TTS 1-3", "챕터3 TTS 1-4", "챕터3 TTS 1-完",
                    "챕터3 클라이맥스 결말-범인", "챕터3 클라이맥스 결말-소라",
                }
                BULLET_BANNERS = {
                    "말탄환-모노크로우 파일3": "黑白鸦档案 #3 · 死因与死亡时间不明",
                    "챕터3 찬론말탄환-검은봉투": "黑塑料袋残渣 · 壁炉与高空抛投",
                    "챕터3 찬론말탄환-고정형핀": "花坛安全别针 · 17:55 换装铁证",
                    "챕터3 찬론말탄환-수영장 탑승기록": "泳池门禁记录 · 无OUT异常ID",
                    "챕터3 찬론말탄환-퍼레이드용삿찡인형": "五月亲游行人偶 · 躯干运送通道",
                }
                u_cg = min(1.0, lf / max(1.0, float(s["n"])))
                if cg_name in FULLSCREEN_CGS:
                    # 原版全屏剧情切换 CG：5 种交替运镜（推镜/左横移/拉镜/右横移/特写下移），杜绝连镜死图
                    cg_rect = skia.Rect.MakeXYWH(0, 56, W, 756)
                    mode_idx = run_idx % 5
                    kb_tx, kb_ty = 0.0, 0.0
                    if mode_idx == 0:
                        kb_sc = 1.02 + 0.055 * u_cg
                    elif mode_idx == 1:
                        kb_sc = 1.10
                        kb_tx = -42.0 + 84.0 * u_cg
                    elif mode_idx == 2:
                        kb_sc = 1.09 - 0.065 * u_cg
                    elif mode_idx == 3:
                        kb_sc = 1.10
                        kb_tx = 42.0 - 84.0 * u_cg
                    else:
                        kb_sc = 1.14
                        kb_ty = -20.0 + 40.0 * u_cg
                    cv.save()
                    cv.clipRect(cg_rect)
                    cv.drawRect(cg_rect, skia.Paint(Color=skia.Color(4, 6, 12, 255)))
                    cv.translate(cg_rect.centerX() + kb_tx, cg_rect.centerY() + kb_ty)
                    cv.scale(kb_sc, kb_sc)
                    cv.translate(-cg_rect.centerX(), -cg_rect.centerY())
                    draw_img_cover(cv, cg_img, cg_rect)
                    vig = skia.GradientShader.MakeRadial(
                        center=(cg_rect.centerX(), cg_rect.centerY()), radius=W * 0.62,
                        colors=[skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 148)], positions=[0.52, 1.0]
                    )
                    cv.drawRect(cg_rect, skia.Paint(Shader=vig))
                    if lf < 8:
                        base_fa = 180 if run_idx == 0 else 90
                        fa = int(base_fa * (1.0 - lf / 8.0))
                        fcol = skia.Color(255, 45, 85, fa) if ("범인의" in cg_name or "화형식" in cg_name or "카나데" in cg_name) else skia.Color(235, 245, 255, fa)
                        cv.drawRect(cg_rect, skia.Paint(Color=fcol))
                    cv.restore()
                elif cg_name in CUTOUT_DRAMATIC_CGS:
                    # 透明立绘 / 裁决卡 / 响 TTS 阶段切图：深红暗夜聚光底 + 右侧动态滑入
                    sc_in = ease_out_back(lf / 9.0)
                    is_red = ("범인" in cg_name or "피해자" in cg_name or "TTS" in cg_name)
                    glow_col = skia.Color(225, 35, 75, 110) if is_red else skia.Color(40, 175, 255, 105)
                    box = skia.Rect.MakeXYWH(1130, 68, 760, 685)
                    if run_idx % 2 == 1:
                        box = skia.Rect.MakeXYWH(1155, 58, 735, 695)
                    cv.save()
                    cv.translate(box.centerX(), box.centerY())
                    cv.scale(sc_in * (1.0 + 0.03 * u_cg), sc_in * (1.0 + 0.03 * u_cg))
                    cv.translate(-box.centerX(), -box.centerY())
                    halo = skia.GradientShader.MakeRadial(
                        center=(box.centerX(), box.centerY()), radius=340.0,
                        colors=[glow_col, skia.Color(0, 0, 0, 0)], positions=[0.0, 1.0]
                    )
                    cv.drawCircle(box.centerX(), box.centerY(), 340.0, skia.Paint(Shader=halo))
                    draw_img_fit(cv, cg_img, box)
                    cv.restore()
                elif cg_name in BULLET_BANNERS:
                    # 细长横版言弹徽章：紧凑悬浮证物弹条 + 中文副标题
                    slide_x = (1.0 - ease_out_cubic(lf / 8.0)) * 220.0
                    box = skia.Rect.MakeXYWH(1138 + slide_x, 118, 730, 178)
                    is_mc_b = "모노크로우" in cg_name
                    accent = skia.Color(255, 65, 95, 245) if is_mc_b else skia.Color(0, 220, 255, 245)
                    cv.save()
                    cv.drawRect(box, skia.Paint(Color=skia.Color(8, 14, 28, 236)))
                    cv.drawRect(skia.Rect.MakeXYWH(box.left(), box.top(), 10, box.height()), skia.Paint(Color=accent))
                    cv.drawRect(box, skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, Color=accent))
                    cv.drawSimpleText("TRUTH BULLET // 言弹取证", box.left() + 26, box.top() + 34, self.f_badge,
                                      skia.Paint(AntiAlias=True, Color=accent))
                    draw_img_fit(cv, cg_img, skia.Rect.MakeXYWH(box.left() + 26, box.top() + 44, box.width() - 52, 86))
                    cv.drawSimpleText(BULLET_BANNERS[cg_name], box.left() + 26, box.bottom() - 18, self.f_sub_sm,
                                      skia.Paint(AntiAlias=True, Color=skia.Color(242, 248, 255, 248)))
                    cv.restore()
                else:
                    # 证物档案 / 短信截图 / 门禁表 / 单轨时刻表：带分类徽章的战术悬浮窗
                    if cg_name.startswith("채팅,"):
                        badge_txt, accent = "SMS LOG // 手机短信取证", skia.Color(255, 205, 70, 245)
                    elif cg_name.startswith("CG-탑승"):
                        badge_txt, accent = "ACCESS LOG // 门禁与单轨记录", skia.Color(0, 220, 255, 245)
                    elif "모노크로우 파일" in cg_name:
                        badge_txt, accent = "CASE FILE // 黑白鸦档案 #3", skia.Color(255, 70, 95, 245)
                    elif "말탄환리스트" in cg_name:
                        badge_txt, accent = "BULLET LIST // 证物言弹总览", skia.Color(95, 235, 195, 245)
                    else:
                        badge_txt, accent = "EVIDENCE // 证物档案", skia.Color(0, 220, 255, 245)

                    sc_in = ease_out_back(lf / 10.0) if run_idx == 0 else (0.985 + 0.025 * ease_out_cubic(lf / 10.0))
                    # Slight alternating offset & slow zoom across consecutive lines
                    dy_alt = 0.0 if (run_idx % 2 == 0) else 22.0
                    box = skia.Rect.MakeXYWH(1168, 98 + dy_alt, 704, 466)
                    header_r = skia.Rect.MakeXYWH(box.left() - 4, box.top() - 40, box.width() + 8, 40)
                    cv.save()
                    cv.translate(box.centerX(), box.centerY()); cv.scale(sc_in, sc_in); cv.translate(-box.centerX(), -box.centerY())
                    cv.drawRect(box.makeOutset(8, 8), skia.Paint(Color=skia.Color(6, 12, 24, 228)))
                    cv.drawRect(header_r, skia.Paint(Color=skia.Color(12, 20, 36, 248)))
                    cv.drawRect(skia.Rect.MakeXYWH(header_r.left(), header_r.top(), 8, header_r.height()), skia.Paint(Color=accent))
                    cv.drawSimpleText(badge_txt, header_r.left() + 18, header_r.top() + 28, self.f_badge,
                                      skia.Paint(AntiAlias=True, Color=accent))
                    cv.save()
                    cv.clipRect(box)
                    cv.translate(box.centerX(), box.centerY())
                    cv.scale(1.0 + 0.03 * u_cg, 1.0 + 0.03 * u_cg)
                    cv.translate(-box.centerX(), -box.centerY())
                    draw_img_fit(cv, cg_img, box)
                    cv.restore()
                    cv.drawRect(box.makeOutset(4, 4), skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, Color=accent))
                    cv.restore()

        cv.restore()
        self.draw_sdra2_top_hud(cv, gf)
        self.draw_sdra2_dialog_box(cv, ch, s["text"], s.get("highlights", []), lf, s["n"],
                                   show_face=True, sp_name=s.get("sp"))

        if s.get("flash") and lf < 10:
            fc = s["flash"]
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(fc[0], fc[1], fc[2], int(195 * (1.0 - lf / 10.0)))))

    # ------------------------------------------------------------------
    # 开局 6.0 秒精准三段电影级运镜（严格对应 3 段分镜脚本！）：
    # 第一段 [0.00..0.36): 正面广角起幅 -> 顺时针高速运镜整整 180°
    # 第二段 [0.36..0.72): 硬切「角色立绘背面」视角 -> 顺时针视差运镜 90° + 出「議 論 開 始 / NONSTOP DEBATE」通屏字幕！
    # 第三段 [0.72..1.00]: 硬切正面清晰席位 -> 微微顺时针缓移 25° + 左侧滑入超大号 6 孔旋转弹仓！
    # ------------------------------------------------------------------
    def render_opening_pan(self, cv: skia.Canvas, s: dict, lf: int, gf: int):
        n = max(1, s["n"])
        u = lf / float(n)
        samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

        RING_CAST = [
            (0.0,   "gpt", "스탠딩-GPT,01_calm"),
            (30.0,  "so",  "스탠딩-소라,고민"),
            (60.0,  "yo",  "스탠딩-카부야,통상"),
            (90.0,  "ka",  "스탠딩-카나데,웃음"),
            (120.0, "hi",  "스탠딩-히비키,불안"),
            (150.0, "sh",  "스탠딩-하시모토,통상"),
            (180.0, "mk",  "스탠딩-산노지,웃음"),
            (210.0, "ot",  "스탠딩-오오토리,통상"),
            (240.0, "ir",  "스탠딩-니지우에,불안"),
            (270.0, "ni",  "스탠딩-요미우리,발언"),
            (300.0, "ks",  "스탠딩-카사이,버럭"),
            (330.0, "yu",  "스탠딩-마에다,놀람"),
        ]

        def draw_ring_scene(ang_val: float, vel_val: float, dutch_val: float, zoom_val: float,
                            podium_y: float = 702.0, bust_y_off: float = 0.0):
            cv.save()
            cv.translate(W * 0.5, H * 0.5)
            cv.rotate(dutch_val)
            cv.scale(zoom_val, zoom_val)
            cv.translate(-W * 0.5, -H * 0.5)
            self.draw_hall_panorama(cv, ang_val, zoom=1.0)
            px_per_deg = 21.8
            abs_v = abs(vel_val)
            trail_n = 2 if abs_v > 5.0 else (1 if abs_v > 2.2 else 0)
            for seat_deg, ch, sp in RING_CAST:
                rel = ((seat_deg - ang_val + 180.0) % 360.0) - 180.0
                if abs(rel) > 64.0:
                    continue
                cx = W * 0.5 + rel * px_per_deg
                arc_sc = 1.0 - (abs(rel) / 64.0) * 0.14
                th = (1500 if ch == "gpt" else 1420) * arc_sc
                ty = (66 if ch == "gpt" else 82) + (abs(rel) / 64.0) * 56.0 + bust_y_off
                dim = 1.0 if abs(rel) < 18.0 else clamp(1.0 - (abs(rel) - 18.0) / 80.0, 0.64, 1.0)
                for ti in range(trail_n, 0, -1):
                    self.draw_sprite_bust(cv, sp, cx - ti * abs_v * 8.0, ty, th, alpha=int(75 / ti), dim=0.78)
                self.draw_sprite_bust(cv, sp, cx, ty, th, dim=dim, is_gpt_holo=(ch == "gpt"))
            self.draw_a2_podium(cv, ang_val, y_top=podium_y)
            cv.restore()

        # ==================== 第一段镜头：正面广角顺时针旋转 180° ====================
        if u < 0.36:
            q = u / 0.36
            ease = q * q * (3.0 - 2.0 * q)
            ang = 90.0 + 180.0 * ease  # 从奏 (90°) 顺时针流畅甩转整整 180° 至读卖 (270°)！
            vel = 180.0 * 6.0 * q * (1.0 - q) / (0.36 * n)
            dutch = -clamp(vel * 0.68, 0.0, 5.2) - 1.2 * (1.0 - q)
            zoom = 1.03 + 0.06 * math.sin(q * math.pi)
            draw_ring_scene(ang, vel, dutch, zoom)
            return

        # ==================== 第二段镜头：硬切角色立绘背面 -> 顺时针运镜 90° + 出「議論開始」字幕 ====================
        if u < 0.72:
            q = (u - 0.36) / 0.36
            # 背景席位顺时针平稳扫过整整 90°（270° -> 360°/0° 银发龙娘 GPT 霸气现身！）
            ang = 270.0 + 90.0 * q
            vel = 90.0 / (0.36 * n)
            dutch = -1.6 + 1.6 * q
            zoom = 1.00 + 0.04 * q
            # 略微俯视拉远（背影在前景，对面同学稍微上抬，完全贴合参考图 8 & 图 9 机位！）
            draw_ring_scene(ang, vel * 0.4, dutch, zoom, podium_y=640.0, bust_y_off=-52.0)

            # 前景大号角色立绘背面剪影（严格锁定原始等比例缩放绝不拉宽变形！100% 实心深黑 + 柔和景深模糊！）
            p_back = skia.Paint(AntiAlias=True, Alphaf=1.0,
                                MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5.0))
            p_back.setColorFilter(skia.ColorFilters.Blend(skia.Color(5, 8, 16, 255), skia.BlendMode.kSrcATop))
            # 按原图真实宽高比计算修长剪影，以 1.65x 顺时针视差自然掠过镜头前景！
            back_specs = [
                ("스탠딩-카나데,웃음", 1260.0 - q * 540.0, 18.0, 1480.0),
                ("스탠딩-카부야,통상",  280.0 - q * 520.0, 46.0, 1420.0),
                ("스탠딩-소라,고민",   2080.0 - q * 560.0, 28.0, 1460.0),
            ]
            for sp_b, bx, by, bh_b in back_specs:
                bimg = load_sprite(sp_b)
                if bimg is None:
                    continue
                bw_b = bh_b * (bimg.width() / float(bimg.height()))
                if bx + bw_b * 0.5 < -80 or bx - bw_b * 0.5 > W + 80:
                    continue
                cv.drawImageRect(bimg, skia.Rect.MakeWH(bimg.width(), bimg.height()),
                                 skia.Rect.MakeXYWH(bx - bw_b * 0.5, by, bw_b, bh_b), samp, p_back)

            # 0.48 起（背面 90° 运镜后半段）：精准卡点主旋律爆发 -> 通屏绯红光带 + 「議 論 開 始」+「NONSTOP DEBATE · 不间断讨论」！
            if u >= 0.48:
                bp = clamp((u - 0.48) / 0.24)
                if bp < 0.16:
                    cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(255, 195, 215, int(165 * (1.0 - bp / 0.16)))))

                band_y = H * 0.49
                band_h = 88.0 * ease_out_back(bp / 0.24)
                band_r = skia.Rect.MakeXYWH(0, band_y - band_h * 0.5, W, band_h)
                cv.drawRect(band_r.makeOutset(0, 14),
                            skia.Paint(Color=skia.Color(255, 24, 68, 155),
                                       MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
                band_grad = skia.GradientShader.MakeLinear(
                    [(0, band_y - band_h * 0.5), (0, band_y + band_h * 0.5)],
                    [skia.Color(155, 10, 38, 235), skia.Color(238, 34, 76, 245), skia.Color(135, 8, 34, 235)],
                    [0.0, 0.5, 1.0]
                )
                cv.drawRect(band_r, skia.Paint(Shader=band_grad))
                cv.drawLine(0, band_y - band_h * 0.5, W, band_y - band_h * 0.5,
                            skia.Paint(StrokeWidth=4.0, Color=skia.Color(255, 195, 215, 255)))
                cv.drawLine(0, band_y + band_h * 0.5, W, band_y + band_h * 0.5,
                            skia.Paint(StrokeWidth=4.0, Color=skia.Color(255, 195, 215, 255)))

                # 白金激光光矛左→右高速划过（参考图 3 / 9）
                spear_x = -380 + ease_out_cubic(bp / 0.50) * (W + 760)
                if spear_x < W + 380:
                    sp_p = skia.Path()
                    sp_p.moveTo(spear_x - 380, band_y); sp_p.lineTo(spear_x, band_y - 15)
                    sp_p.lineTo(spear_x + 125, band_y); sp_p.lineTo(spear_x, band_y + 15); sp_p.close()
                    cv.drawPath(sp_p, skia.Paint(AntiAlias=True, Color=skia.Color(255, 248, 215, 240),
                                                 MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
                    cv.drawPath(sp_p, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 255)))

                f_gi = skia.Font(TF_BOLD, 68); f_gi.setEmbolden(True)
                gi_txt = "議   論   開   始"
                gi_w = f_gi.measureText(gi_txt)
                sc_t = 1.24 - 0.24 * clamp(ease_out_cubic(bp / 0.28))
                cv.save(); cv.translate(W * 0.5, band_y + 23); cv.scale(sc_t, sc_t)
                draw_text_outlined(cv, gi_txt, -gi_w * 0.5, 0, f_gi,
                                   skia.Color(255, 252, 255, 255), skia.Color(85, 4, 22, 248), 6.0)
                cv.restore()

                # 光带下方紧贴参考图 9 同款黑底白字副标「NONSTOP DEBATE · 不间断讨论」！
                if bp > 0.16:
                    sa_sub = int(255 * clamp((bp - 0.16) / 0.20))
                    sub_t = "NONSTOP DEBATE  ·  不间断讨论"
                    f_sub_g = skia.Font(TF_BOLD, 28); f_sub_g.setEmbolden(True)
                    sw = f_sub_g.measureText(sub_t)
                    sr = skia.Rect.MakeXYWH(W * 0.5 - sw * 0.5 - 32, band_y + band_h * 0.5 + 14, sw + 64, 46)
                    cv.drawRect(sr, skia.Paint(Color=skia.Color(8, 10, 16, int(sa_sub * 0.90))))
                    cv.drawRect(sr, skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=2.0, Color=skia.Color(255, 165, 185, int(sa_sub * 0.85))))
                    draw_text_outlined(cv, sub_t, W * 0.5 - sw * 0.5, sr.y() + 33, f_sub_g,
                                       skia.Color(255, 255, 255, sa_sub), skia.Color(0, 0, 0, sa_sub), 3.0)
            return

        # ==================== 第三段镜头：硬切回正面清晰席位 -> 微微顺时针运动 25° + 左侧大号弹仓真实逐发选出核心言弹！ ====================
        q = (u - 0.72) / 0.28
        lf_3 = lf - int(n * 0.72)
        n_3 = max(1, n - int(n * 0.72))
        # 从正面 348° 微微顺时针平稳运动 25° 至 373°（主角银发龙娘 GPT 稳居视觉核心，左右同伴清晰同框！）
        ang = 348.0 + 25.0 * q
        zoom = 1.03 + 0.025 * q
        draw_ring_scene(ang, 0.35, -0.8 + 0.8 * q, zoom, podium_y=702.0, bust_y_off=0.0)

        # 开局第三段真实装入 3 枚本案核心初始言弹（告别光秃秃空转圆盘！每选出 1 发左轮同步喀哒转 60°！）
        init_buls = ["黑白鸦档案 #3", "鬼屋出入记录与闸机机制", "未拆封的抗生素"]
        step3 = max(10, int(n_3 * 0.22))
        first3 = 6
        lock3 = first3 + len(init_buls) * step3
        cyl_rot = 0.0
        for bi in range(len(init_buls)):
            bf = first3 + bi * step3
            if lf_3 >= bf:
                cyl_rot += 60.0 * clamp(ease_out_back((lf_3 - bf) / 8.0), 0.0, 1.08)
        if lf_3 >= lock3:
            cyl_rot += 60.0 * clamp(ease_out_back((lf_3 - lock3) / 9.0), 0.0, 1.08)

        drum_p = ease_out_back(lf_3 / 9.0)
        cx_d = 215.0 - (1.0 - clamp(drum_p, 0.0, 1.06)) * 450.0
        cy_d, rad_d = 535.0, 205.0
        # 100% 统一使用带银龙龙头的同款左轮弹仓 + 银鳞冰晶实体言弹！
        self.draw_unified_dragon_drum(cv, cx_d, cy_d, rad_d, cyl_rot)

        # 右侧紧贴银龙左轮逐发滑出 3 枚同款银鳞冰晶实体言弹（彻底告别普通渐变胶囊！）
        bx3 = 445.0
        by3_0 = 360.0
        for bi, b_txt in enumerate(init_buls):
            bf = first3 + bi * step3
            if lf_3 < bf:
                continue
            ep = ease_out_back((lf_3 - bf) / 8.0)
            is_lk = (lf_3 >= lock3)
            is_hi = (bi == 1 and is_lk) or ((not is_lk) and (lf_3 < bf + step3))
            px3 = (1.0 - clamp(ep, 0.0, 1.06)) * -240.0 + (26.0 if (bi == 1 and is_lk) else 0.0)
            by_cur = by3_0 + bi * 124.0
            bw_c = 540.0 if is_hi else 445.0
            bh_c = 98.0 if is_hi else 82.0
            self.draw_unified_crystal_bullet(cv, bx3 + px3, by_cur, bw_c, bh_c, b_txt, is_active=is_hi)
            if bi == 1 and is_lk:
                ax_t = bx3 + px3 + bw_c + 16
                ay_t = by_cur + bh_c * 0.50
                tri_a = skia.Path()
                tri_a.moveTo(ax_t, ay_t); tri_a.lineTo(ax_t + 16, ay_t - 10); tri_a.lineTo(ax_t + 16, ay_t + 10); tri_a.close()
                cv.drawPath(tri_a, skia.Paint(AntiAlias=True, Color=skia.Color(125, 245, 255, 255)))
                draw_text_outlined(cv, "TRUTH BULLETS SYNCED", ax_t + 26, by_cur + bh_c * 0.62,
                                   self.f_hud, skia.Color(140, 248, 255, 255), skia.Color(0, 15, 40, 245), 3.5)

        # 右下角同步亮起简洁主角侦探徽标，毫不遮挡正面立绘与左侧弹仓！
        if q > 0.16:
            lp = ease_out_back((q - 0.16) / 0.32)
            cv.save(); cv.translate(W - 690 + (1.0 - clamp(lp, 0, 1.06)) * 320, 860)
            cv.drawRect(skia.Rect.MakeXYWH(0, 0, 640, 106), skia.Paint(Color=skia.Color(6, 16, 36, 236)))
            cv.drawRect(skia.Rect.MakeXYWH(0, 0, 12, 106), skia.Paint(Color=skia.Color(0, 230, 255, 255)))
            draw_text_outlined(cv, "KISARAGI AI TERMINAL  //  HOPE PROTOCOL", 28, 34, self.f_hud, skia.Color(110, 242, 255, 255), skia.Color(0, 0, 0, 240), 3.0)
            draw_text_outlined(cv, "空降侦探 · GPT", 28, 88, self.f_title, skia.Color(255, 255, 255, 255), skia.Color(0, 35, 95, 245), 6.0)
            cv.restore()

    # ------------------------------------------------------------------
    # 小游戏 1：GPT 特化冰蓝银纹多发言弹轮盘（3~5 发可见备选言弹 + 100% 绝不越界自适应字体！）+ A2 原版四角 HUD！
    # ------------------------------------------------------------------
    def draw_a2_bullet_shell(self, cv: skia.Canvas, x: float, y: float, w: float, h: float,
                             label: str, is_consent: bool = False, is_active: bool = True, rot_deg: float = 0.0):
        """GPT 如月机关冰蓝/银纹金属流线型言弹壳（支持多发备选态与主选发光态，文字严格自动缩放零越界！）。"""
        cv.save()
        cv.translate(x, y + h * 0.5)
        cv.rotate(rot_deg)
        cv.translate(-x, -(y + h * 0.5))

        alpha = 255 if is_active else 168
        p_body = skia.Path()
        tip = h * 0.82
        p_body.moveTo(x + 12, y)
        p_body.lineTo(x + w - tip, y)
        p_body.quadTo(x + w + 8, y + h * 0.5, x + w - tip, y + h)
        p_body.lineTo(x + 12, y + h)
        p_body.quadTo(x - 4, y + h * 0.5, x + 12, y)
        p_body.close()

        if is_active:
            # GPT 特化：论破=冰蓝深空银纹（或炽红晶核），赞同=星穹电青！
            if is_consent:
                c_hi, c_mid, c_lo = skia.Color(95, 242, 255, 255), skia.Color(10, 138, 225, 255), skia.Color(8, 56, 132, 255)
                rim_c = skia.Color(215, 252, 255, 255)
            else:
                c_hi, c_mid, c_lo = skia.Color(65, 210, 255, 255), skia.Color(22, 82, 185, 255), skia.Color(14, 30, 88, 255)
                rim_c = skia.Color(160, 245, 255, 255)
        else:
            c_hi, c_mid, c_lo = skia.Color(48, 68, 108, alpha), skia.Color(26, 36, 64, alpha), skia.Color(14, 18, 36, alpha)
            rim_c = skia.Color(125, 165, 210, alpha)

        if is_active:
            cv.drawPath(p_body, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10,
                                           Color=skia.Color(60, 230, 255, 115),
                                           MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)))
        grad = skia.GradientShader.MakeLinear([(0, y), (0, y + h)], [c_hi, c_mid, c_lo], [0.0, 0.52, 1.0])
        cv.drawPath(p_body, skia.Paint(AntiAlias=True, Shader=grad))
        # 金属上沿高光条 + 银白描边（如月龙娘美学！）
        cv.drawRect(skia.Rect.MakeXYWH(x + 24, y + 5, w - tip - 30, 7), skia.Paint(Color=skia.Color(255, 255, 255, 125 if is_active else 55)))
        cv.drawPath(p_body, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.2 if is_active else 2.2,
                                       Color=skia.Color(220, 248, 255, alpha) if is_active else skia.Color(120, 155, 195, alpha)))
        cv.drawArc(skia.Rect.MakeXYWH(x + w - tip - 16, y + 2, 24, h - 4), -80, 160, False,
                   skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=skia.Color(180, 238, 255, int(alpha * 0.8))))
        # 弹底银环
        cv.drawRoundRect(skia.Rect.MakeXYWH(x - 6, y - 2, 16, h + 4), 6, 6, skia.Paint(AntiAlias=True, Color=rim_c))
        cv.drawRoundRect(skia.Rect.MakeXYWH(x - 6, y - 2, 16, h + 4), 6, 6,
                         skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=skia.Color(10, 18, 36, alpha)))

        # 文字自适应缩放：绝对保证严丝合缝留在子弹壳安全区内，永不越界哪怕 1px！
        safe_w = max(80.0, w - tip - 46.0)
        fsize = 28.0 if is_active else 20.0
        f_bul = skia.Font(TF_BOLD, fsize); f_bul.setEmbolden(True)
        tw = f_bul.measureText(label)
        if tw > safe_w:
            f_bul = skia.Font(TF_BOLD, max(14.0, fsize * (safe_w / tw))); f_bul.setEmbolden(True)
        draw_text_outlined(cv, label, x + 22, y + h * 0.67, f_bul,
                           skia.Color(255, 255, 255, alpha), skia.Color(6, 12, 28, alpha), 5.0 if is_active else 3.5)
        cv.restore()

    def draw_unified_dragon_drum(self, cv: skia.Canvas, cx_d: float, cy_d: float, drum_r: float, cyl_rot: float):
        """
        100% 统一银龙左轮外观组件（供开局第三段选弹 & 不间断讨论选弹复用，与不间断正片左下角完全同一把银龙紫晶左轮！）：
        外层为带完整银龙龙头与冰蓝外环的 gpt_revolver_frame_only.png，内层精确套合绕圆心真旋转的 6 孔紫晶转轮！
        """
        samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        if self.gpt_revolver_frame is not None:
            # 原图 gpt_revolver_frame_only.png 宽 540 高 639，6 孔圆心 (273.3, 318.1)，内胆半径 194px
            sc = drum_r / 194.0
            fw = self.gpt_revolver_frame.width() * sc
            fh = self.gpt_revolver_frame.height() * sc
            dx = cx_d - 273.3 * sc
            dy = cy_d - 318.1 * sc
            cv.drawImageRect(self.gpt_revolver_frame,
                             skia.Rect.MakeWH(self.gpt_revolver_frame.width(), self.gpt_revolver_frame.height()),
                             skia.Rect.MakeXYWH(dx, dy, fw, fh), samp, None)
            if self.gpt_revolver_cyl is not None:
                cv.save(); cv.translate(cx_d, cy_d); cv.rotate(cyl_rot)
                cv.drawImageRect(self.gpt_revolver_cyl,
                                 skia.Rect.MakeWH(self.gpt_revolver_cyl.width(), self.gpt_revolver_cyl.height()),
                                 skia.Rect.MakeXYWH(-drum_r, -drum_r, drum_r * 2.0, drum_r * 2.0), samp, None)
                cv.restore()
        elif self.gpt_revolver_cyl is not None:
            cv.save(); cv.translate(cx_d, cy_d); cv.rotate(cyl_rot)
            cv.drawImageRect(self.gpt_revolver_cyl,
                             skia.Rect.MakeWH(self.gpt_revolver_cyl.width(), self.gpt_revolver_cyl.height()),
                             skia.Rect.MakeXYWH(-drum_r, -drum_r, drum_r * 2.0, drum_r * 2.0), samp, None)
            cv.restore()

    def draw_unified_crystal_bullet(self, cv: skia.Canvas, x: float, y: float, w: float, h: float,
                                    label: str, is_active: bool = True):
        """
        100% 统一银鳞冰晶实体言弹（直接贴合 Codex gpt_bullet_mid.png 实弹体，彻底告别代码画的普通胶囊条！）。
        """
        samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        if self.gpt_bullet_mid is not None:
            bh = w * (self.gpt_bullet_mid.height() / float(self.gpt_bullet_mid.width()))
            cy = y + h * 0.5
            paint = skia.Paint(AntiAlias=True, Alphaf=1.0 if is_active else 0.72)
            if not is_active:
                paint.setColorFilter(skia.ColorFilters.Matrix([0.52,0,0,0,0, 0,0.58,0,0,0, 0,0,0.68,0,0, 0,0,0,0.85,0]))
            else:
                # 选中高能弹底部加一层柔和电冰蓝辉光
                cv.drawRoundRect(skia.Rect.MakeXYWH(x + 18, cy - bh * 0.42, w - 36, bh * 0.84), 24, 24,
                                 skia.Paint(Color=skia.Color(45, 228, 255, 110),
                                            MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
            cv.drawImageRect(self.gpt_bullet_mid,
                             skia.Rect.MakeWH(self.gpt_bullet_mid.width(), self.gpt_bullet_mid.height()),
                             skia.Rect.MakeXYWH(x, cy - bh * 0.5, w, bh), samp, paint)
            # 精准居中书写弹名（自适应缩放 100% 严丝合缝留在银鳞冰晶弹体安全区！）
            safe_w = w * 0.62
            f_sz = 34.0 if is_active else 24.0
            ft = skia.Font(TF_BOLD, f_sz); ft.setEmbolden(True)
            tw = ft.measureText(label)
            if tw > safe_w:
                ft = skia.Font(TF_BOLD, max(15.0, f_sz * (safe_w / tw))); ft.setEmbolden(True)
                tw = ft.measureText(label)
            col_t = skia.Color(255, 255, 255, 255) if is_active else skia.Color(215, 232, 248, 220)
            draw_text_outlined(cv, label, x + w * 0.44 - tw * 0.5, cy + ft.getSize() * 0.34,
                               ft, col_t, skia.Color(6, 16, 42, 248), 5.5 if is_active else 3.8)
        else:
            self.draw_a2_bullet_shell(cv, x, y, w, h, label, is_consent=is_active, is_active=is_active)

    def draw_nonstop_hud(self, cv: skia.Canvas, s: dict, gf: int, rot_deg: float,
                         prog_frac: float = 0.25, ch: str | None = None):
        """100% 融合 SDRA2 原版四角 HUD + GPT 银发龙娘冰蓝多发言弹轮盘（3 发扇形弹匣，零越界）+ 右下毫秒时间线！"""
        is_consent = (s.get("mode") == "consent")
        samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

        # 1. 左上角：原版进度框 + 当前角色中文眼神条 + 发光蓝游标
        if self.a2_ns_prog_bg is not None:
            r_pr = skia.Rect.MakeXYWH(26, 20, 620, 128)
            cv.drawImageRect(self.a2_ns_prog_bg, skia.Rect.MakeWH(self.a2_ns_prog_bg.width(), self.a2_ns_prog_bg.height()),
                             r_pr, samp, None)
            if ch and self.a2_ns_eyes.get(ch) is not None:
                eimg = self.a2_ns_eyes[ch]
                cv.drawImageRect(eimg, skia.Rect.MakeWH(eimg.width(), eimg.height()),
                                 skia.Rect.MakeXYWH(34, 24, 595, 118), samp, None)
            if self.a2_ns_prog_dot is not None:
                dx = 58 + clamp(prog_frac) * 535.0
                cv.drawImageRect(self.a2_ns_prog_dot, skia.Rect.MakeWH(self.a2_ns_prog_dot.width(), self.a2_ns_prog_dot.height()),
                                 skia.Rect.MakeXYWH(dx - 32, 54, 64, 72), samp, None)

        # 2. 右上角：原版 STATUS 斜线底板 + 7 红心 + 5 蓝星
        r_st = skia.Rect.MakeXYWH(W - 520, 16, 500, 198)
        if self.a2_ns_status is not None:
            cv.drawImageRect(self.a2_ns_status, skia.Rect.MakeWH(self.a2_ns_status.width(), self.a2_ns_status.height()), r_st, samp, None)
        if self.a2_ns_hp is not None:
            cv.drawImageRect(self.a2_ns_hp, skia.Rect.MakeWH(self.a2_ns_hp.width(), self.a2_ns_hp.height()), r_st, samp, None)
        if self.a2_ns_star is not None:
            cv.drawImageRect(self.a2_ns_star, skia.Rect.MakeWH(self.a2_ns_star.width(), self.a2_ns_star.height()), r_st, samp, None)

        # 3. 左下角：优先实装 Codex 专属绘制的「银龙盘绕·淡紫龙晶 6 孔左轮 + 3 枚银鳞冰晶多发言弹匣」！（零越界自适应字号！）
        bullets = s.get("drum_bullets") or [s["bullet"]]
        act_i = int(s.get("active_bullet_idx", 0)) % len(bullets)
        prev_b = bullets[(act_i - 1) % len(bullets)] if len(bullets) > 1 else ""
        next_b = bullets[(act_i + 1) % len(bullets)] if len(bullets) > 2 else ""

        if self.gpt_revolver_custom is not None:
            # 若主弹正在出膛飞行中，把左轮膛内原主弹区域轻度暗化为已发射空膛冰蓝余辉，避免同时出现两颗同样亮的主弹！
            is_firing = bool(s.get("_is_firing", False))
            recoil_x = float(s.get("_recoil_x", 0.0))
            rw = 780.0
            rh = rw * (self.gpt_revolver_custom.height() / float(self.gpt_revolver_custom.width()))  # ~304.5px
            rx, ry = 10.0 - recoil_x, H - rh - 10.0
            cv.drawImageRect(self.gpt_revolver_custom,
                             skia.Rect.MakeWH(self.gpt_revolver_custom.width(), self.gpt_revolver_custom.height()),
                             skia.Rect.MakeXYWH(rx, ry, rw, rh), samp, None)
            # 真实旋转的 6 孔金属左轮转轮内胆（精确对齐紫晶圆心 0.1670, 0.4977，随切弹/发言/开火实时转动！）
            if self.gpt_revolver_cyl is not None:
                ccx = rx + rw * 0.1670
                ccy = ry + rh * 0.4977
                cyl_d = (388.0 / float(self.gpt_revolver_custom.width())) * rw
                cv.save()
                cv.translate(ccx, ccy)
                cv.rotate(rot_deg)
                cv.drawImageRect(self.gpt_revolver_cyl,
                                 skia.Rect.MakeWH(self.gpt_revolver_cyl.width(), self.gpt_revolver_cyl.height()),
                                 skia.Rect.MakeXYWH(-cyl_d * 0.5, -cyl_d * 0.5, cyl_d, cyl_d), samp, None)
                cv.restore()

            def draw_fit_bullet_text(txt: str, tx: float, ty: float, max_w: float, max_sz: float, rot: float, col: int, stroke_w: float):
                if not txt:
                    return
                ft = skia.Font(TF_BOLD, max_sz); ft.setEmbolden(True)
                tw = ft.measureText(txt)
                if tw > max_w:
                    ft = skia.Font(TF_BOLD, max(14.0, max_sz * (max_w / tw))); ft.setEmbolden(True)
                    tw = ft.measureText(txt)
                cv.save(); cv.translate(tx, ty); cv.rotate(rot)
                draw_text_outlined(cv, txt, -tw * 0.5, ft.getSize() * 0.34, ft, col, skia.Color(6, 16, 42, 248), stroke_w)
                cv.restore()

            # 按像素级线性回归实测三枚晶弹真实轴线倾角精确对齐 (-9.45° / -1.80° / +6.68°，0.0° 歪斜！)
            draw_fit_bullet_text(prev_b,        rx + rw * 0.496, ry + rh * 0.146, 178.0, 20.5, -9.45, skia.Color(235, 248, 255, 235), 3.6)
            if not is_firing:
                draw_fit_bullet_text(bullets[act_i], rx + rw * 0.618, ry + rh * 0.456, 336.0, 38.0, -1.80, skia.Color(255, 255, 255, 255), 6.5)
            else:
                # 发射瞬间：原膛内主弹变为半透明空膛冰蓝电光虚影，凸显实体弹已呼啸出膛！
                draw_fit_bullet_text("FIRED // 射出", rx + rw * 0.618, ry + rh * 0.456, 260.0, 26.0, -1.80, skia.Color(120, 242, 255, 175), 4.0)
            draw_fit_bullet_text(next_b,        rx + rw * 0.498, ry + rh * 0.804, 178.0, 20.5,  6.68, skia.Color(235, 248, 255, 235), 3.6)
            # 开火膛口冰蓝脉冲爆焰！
            if recoil_x > 1.0:
                mf_a = int(clamp(recoil_x / 24.0) * 235)
                cv.drawCircle(rx + rw * 0.96, ry + rh * 0.45, 58 + recoil_x * 2.5,
                              skia.Paint(Color=skia.Color(115, 246, 255, mf_a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
                cv.drawCircle(rx + rw * 0.96, ry + rh * 0.45, 26 + recoil_x,
                              skia.Paint(Color=skia.Color(255, 255, 255, mf_a)))
            # 弹匣序号徽标
            f_idx = skia.Font(TF_IMP, 20)
            draw_text_outlined(cv, f"GPT BULLET  {act_i+1:02d} / {len(bullets):02d}", rx + 22, ry + 6, f_idx,
                               skia.Color(150, 246, 255, 250), skia.Color(0, 10, 28, 245), 3.0)
        else:
            if prev_b:
                self.draw_a2_bullet_shell(cv, 152, H - 178, 355, 44, prev_b, is_consent=is_consent, is_active=False, rot_deg=-11.5)
            if next_b:
                self.draw_a2_bullet_shell(cv, 152, H - 46, 345, 40, next_b, is_consent=is_consent, is_active=False, rot_deg=9.0)
            self.draw_a2_bullet_shell(cv, 165, H - 116, 455, 68, bullets[act_i], is_consent=is_consent, is_active=True, rot_deg=-1.5)

        # 4. 右下角：原版 [S] 跳过当前发言 >> + 弹丸毫秒实时倒计时时间表
        if self.a2_ns_skip is not None:
            cv.drawImageRect(self.a2_ns_skip, skia.Rect.MakeWH(self.a2_ns_skip.width(), self.a2_ns_skip.height()),
                             skia.Rect.MakeXYWH(W - 355, H - 156, 330, 56), samp, None)
        tb = skia.Path()
        tb.moveTo(W - 430, H - 92); tb.lineTo(W, H - 92); tb.lineTo(W, H - 16); tb.lineTo(W - 455, H - 16); tb.close()
        cv.drawPath(tb, skia.Paint(AntiAlias=True, Color=skia.Color(12, 18, 36, 232)))
        cv.drawPath(tb, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, Color=skia.Color(115, 220, 255, 235)))
        rem_ms = max(0, int((293.217 - (gf % 9000) / float(FPS)) * 1000))
        mm, ss, ms = rem_ms // 60000, (rem_ms // 1000) % 60, rem_ms % 1000
        t_str = f"{mm:02d} : {ss:02d} : {ms:03d}"
        cv.drawCircle(W - 392, H - 54, 28, skia.Paint(AntiAlias=True, Color=skia.Color(18, 36, 72, 245)))
        cv.drawCircle(W - 392, H - 54, 28, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, Color=skia.Color(145, 235, 255, 255)))
        cv.drawLine(W - 392, H - 54, W - 392, H - 72, skia.Paint(StrokeWidth=3.0, Color=skia.Color(255, 215, 90, 255)))
        cv.drawLine(W - 392, H - 54, W - 379, H - 46, skia.Paint(StrokeWidth=3.0, Color=skia.Color(255, 255, 255, 255)))
        draw_text_outlined(cv, t_str, W - 348, H - 36, self.f_timer, skia.Color(235, 248, 255, 255), skia.Color(0, 12, 32, 245), 4.0)
        for bi in range(3):
            bh = 10 + int(18 * (0.5 + 0.5 * math.sin(gf * 0.45 + bi * 1.4)))
            cv.drawRect(skia.Rect.MakeXYWH(W - 44 + bi * 12, H - 30 - bh, 7, bh),
                        skia.Paint(Color=skia.Color(255, 195, 65, 245)))

    def render_nonstop_intro(self, cv: skia.Canvas, s: dict, lf: int, gf: int):
        """
        100% 复刻参考图 4 同款「左轮弹仓逐格转动 + 言弹逐发滑出选弹动画」（绝对无底部对话框！）：
        - 背景保持清晰环形裁判厅与站台立绘；
        - 左侧大号银龙 6 孔左轮转轮随每一发滑出咔哒精准旋转 60°；
        - 右侧依次逐发弹出 4 枚言弹槽位，最终高亮锁定当前装填的目标言弹！
        """
        samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        is_consent = (s.get("mode") == "consent")

        # 1. 背景：正面清晰环形裁判厅微微顺时针缓移 25° + 同场站台立绘（与开局第三段无缝统一！）
        ang_bg = 282.0 + (lf / float(max(1, s["n"]))) * 25.0
        self.draw_hall_panorama(cv, ang_bg, zoom=1.04)
        self.draw_sprite_bust(cv, "스탠딩-요미우리,발언", 480, 125, 1340, dim=0.72)
        self.draw_sprite_bust(cv, "스탠딩-카나데,웃음", 1040, 105, 1380, dim=0.82)
        self.draw_sprite_bust(cv, "스탠딩-카사이,버럭", 1590, 125, 1340, dim=0.72)
        self.draw_a2_podium(cv, ang_bg, y_top=735.0)
        cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(6, 10, 22, 118)))

        # 2. 整理要逐发选出的 4 枚言弹列表（确保当前目标弹稳居视觉核心！）
        raw_buls = list(s.get("drum_bullets") or [s["bullet"]])
        tgt_b = s["bullet"]
        if tgt_b in raw_buls:
            t_idx = raw_buls.index(tgt_b)
        else:
            raw_buls.insert(0, tgt_b)
            t_idx = 0
        # 选取包含目标弹的 4 枚连续言弹
        show_buls = []
        start_i = max(0, min(t_idx - 1, len(raw_buls) - 4))
        for k in range(min(4, len(raw_buls))):
            show_buls.append(raw_buls[(start_i + k) % len(raw_buls)])
        tgt_pos = show_buls.index(tgt_b) if tgt_b in show_buls else 0

        # 3. 每 12 帧（0.40s）逐发选出一枚言弹，并驱动左侧 6 孔转轮同步喀哒顺时针旋转 60°！
        step_f = 12
        first_f = 6
        lock_f = first_f + len(show_buls) * step_f  # lf=54 锁定目标弹！
        cyl_rot = 0.0
        for bi in range(len(show_buls)):
            bf = first_f + bi * step_f
            if lf >= bf:
                cyl_rot += 60.0 * clamp(ease_out_back((lf - bf) / 9.0), 0.0, 1.08)
        if lf >= lock_f:
            cyl_rot += 60.0 * clamp(ease_out_back((lf - lock_f) / 10.0), 0.0, 1.08)

        # 4. 左侧 100% 统一银龙盘绕 6 孔左轮旋转弹仓（与不间断正片左下角完全同一把银龙神兵！）
        cx_d, cy_d, rad_d = 215.0, 540.0, 205.0
        slide_drum = (1.0 - ease_out_cubic(lf / 8.0)) * -360.0
        cx_d += slide_drum
        self.draw_unified_dragon_drum(cv, cx_d, cy_d, rad_d, cyl_rot)

        # 5. 右侧逐发弹出 4 枚同款银鳞冰晶实体言弹（滑出时依次亮起，lock_f 后高亮锁定目标言弹！）
        base_x = 445.0
        base_y = 292.0
        row_step = 118.0
        for bi, b_txt in enumerate(show_buls):
            bf = first_f + bi * step_f
            if lf < bf:
                continue
            ep = ease_out_back((lf - bf) / 9.0)
            is_locked_now = (lf >= lock_f)
            is_tgt = (bi == tgt_pos)
            is_hi = (is_tgt and is_locked_now) or ((not is_locked_now) and (lf < bf + step_f))
            push_x = (1.0 - clamp(ep, 0.0, 1.08)) * -260.0 + (30.0 if (is_tgt and is_locked_now) else 0.0)
            by = base_y + bi * row_step
            bw = 545.0 if is_hi else 445.0
            bh = 98.0 if is_hi else 82.0
            self.draw_unified_crystal_bullet(cv, base_x + push_x, by, bw, bh, b_txt, is_active=is_hi)
            if lf - bf < 5:
                fa = int(210 * (1.0 - (lf - bf) / 5.0))
                cv.drawCircle(base_x + push_x + 12, by + bh * 0.5, 42 + (lf - bf) * 14,
                              skia.Paint(Color=skia.Color(150, 248, 255, fa),
                                         MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8)))
            if is_tgt and is_locked_now:
                ax_t = base_x + push_x + bw + 18
                ay_t = by + bh * 0.50
                tri_a = skia.Path()
                tri_a.moveTo(ax_t, ay_t); tri_a.lineTo(ax_t + 16, ay_t - 10); tri_a.lineTo(ax_t + 16, ay_t + 10); tri_a.close()
                cv.drawPath(tri_a, skia.Paint(AntiAlias=True, Color=skia.Color(255, 235, 95, 255)))
                draw_text_outlined(cv, "TRUTH BULLET LOADED", ax_t + 26, by + bh * 0.62,
                                   self.f_hud, skia.Color(255, 235, 95, 255), skia.Color(0, 15, 40, 245), 3.5)

        # 6. 顶部简洁横标（清楚告知环节名称，绝不放底部对话框！）
        cv.drawRect(skia.Rect.MakeXYWH(0, 34, W, 76), skia.Paint(Color=skia.Color(8, 14, 28, 215)))
        accent = skia.Color(45, 235, 255, 255) if is_consent else skia.Color(255, 85, 115, 255)
        cv.drawRect(skia.Rect.MakeXYWH(0, 106, W, 4), skia.Paint(Color=accent))
        draw_text_outlined(cv, f"TRUTH BULLETS  //  {s['title']}", 56, 86, self.f_name,
                           skia.Color(255, 255, 255, 255), skia.Color(0, 0, 0, 245), 4.5)
        mode_tag = "赞同共鸣 · 装填言弹" if is_consent else "不间断讨论 · 装填言弹"
        mt_w = self.f_name.measureText(mode_tag)
        draw_text_outlined(cv, mode_tag, W - 56 - mt_w, 86, self.f_name, accent, skia.Color(0, 0, 0, 245), 4.5)

    def render_nonstop_stmt(self, cv: skia.Canvas, s: dict, lf: int, gf: int):
        ch = s["ch"]
        t_cam = ease_out_cubic(lf / 12.0)
        ang = s["ang_from"] + (s["ang_to"] - s["ang_from"]) * t_cam
        fire_f = s.get("fire_f", -1)
        is_hit = (fire_f > 0 and lf >= fire_f)
        hit_dt = lf - fire_f if is_hit else -1

        ox, oy = 0.0, 0.0
        if is_hit and hit_dt < 10:
            amp_s = 28.0 * (1.0 - hit_dt / 10.0)
            ox = math.sin(hit_dt * 3.1) * amp_s
            oy = math.cos(hit_dt * 4.2) * amp_s

        # 电影级手持运镜摇摆参数（背景 + 人物 + 讲台 + 空中飘浮字幕整体同步优雅摇摆，参考正版 V3 不间断讨论！）
        prog = lf / float(max(1, s["n"]))
        cam_dx = math.sin(gf * 0.052) * 28.0 + math.cos(gf * 0.025) * 14.0
        cam_dy = math.cos(gf * 0.041) * 16.0 + math.sin(gf * 0.021) * 9.0
        cam_rot = math.sin(gf * 0.038) * 1.95 + math.cos(gf * 0.022) * 0.85
        cam_zoom = 1.07 + 0.045 * prog + math.sin(gf * 0.055) * 0.012

        def cam_to_screen(wx: float, wy: float) -> tuple[float, float]:
            """将电影摇摆摄影机世界坐标 (wx, wy) 精确映射至屏幕坐标，确保准星与言弹 100% 精准锁死摇摆中的弱点字！"""
            dx0 = (wx - W * 0.5) * cam_zoom
            dy0 = (wy - H * 0.5) * cam_zoom
            rr = math.radians(cam_rot)
            cr, sr = math.cos(rr), math.sin(rr)
            sx = W * 0.5 + ox + cam_dx + (dx0 * cr - dy0 * sr)
            sy = H * 0.5 + oy + cam_dy + (dx0 * sr + dy0 * cr)
            return sx, sy

        # 100% 还原正宗弹丸论破不间断讨论：大号完整对话飘飞，正常语句纯白黑边，唯独夹杂其中的破绽短语 (`weak_span`) 为亮橙/冰蓝可瞄射弱点！
        is_consent = (s["mode"] == "consent")
        full_ftxt = s.get("float_txt") or s["text"]
        weak_span = s.get("weak_span", "")
        raw_lines = full_ftxt.split("\n")
        flines = []
        for rl in raw_lines:
            if len(rl) > 16:
                cut = len(rl) // 2
                for punc in ("，", "、", "：", " "):
                    idx_p = rl.find(punc, 6)
                    if 6 <= idx_p <= 16:
                        cut = idx_p + 1
                        break
                if weak_span and weak_span in rl:
                    ws_i = rl.find(weak_span)
                    ws_e = ws_i + len(weak_span)
                    if ws_i < cut < ws_e:
                        cut = ws_i if ws_i >= 5 else ws_e
                if 0 < cut < len(rl):
                    flines.append(rl[:cut])
                    flines.append(rl[cut:])
                else:
                    flines.append(rl)
            else:
                flines.append(rl)

        if s["weak"] and not weak_span:
            last_ln = flines[-1]
            weak_span = last_ln[max(0, len(last_ln) - 6):]

        fx_pos = 115 + prog * 150
        fy_pos = 378 + (s["stmt_idx"] % 2) * 52
        rot_deg = -4.2 if s["stmt_idx"] % 2 == 0 else 3.5
        line_h = 104.0
        f_cur = self.f_float

        # 预先精准计算破绽短语在摄影机世界坐标中的中心 (cx_w, cy_w) 及摇摆后的真实屏幕坐标 (scr_wx, scr_wy)
        cx_w, cy_w = fx_pos + 320.0, fy_pos - 15.0
        weak_style = "consent" if is_consent else "weak"
        rad = math.radians(rot_deg)
        cos_r, sin_r = math.cos(rad), math.sin(rad)

        for li, ln in enumerate(flines):
            ly_loc = li * line_h
            if s["weak"] and weak_span and weak_span in ln:
                idx_w = ln.find(weak_span)
                pre_w = f_cur.measureText(ln[:idx_w])
                span_w = f_cur.measureText(weak_span)
                loc_x = pre_w + span_w * 0.5
                loc_y = ly_loc - 28.0
                cx_w = fx_pos + loc_x * cos_r - loc_y * sin_r
                cy_w = fy_pos + loc_x * sin_r + loc_y * cos_r
        scr_wx, scr_wy = cam_to_screen(cx_w, cy_w)

        # ---- 1. 电影级摇摆摄影机世界层（环景 + 发言人 + 讲台 + 同步摇摆的飘浮大字！绝无底部对话框！） ----
        cv.save()
        cv.translate(W * 0.5 + ox + cam_dx, H * 0.5 + oy + cam_dy)
        cv.rotate(cam_rot)
        cv.scale(cam_zoom, cam_zoom)
        cv.translate(-W * 0.5, -H * 0.5)

        self.draw_hall_panorama(cv, ang + math.sin(gf * 0.03) * 1.4, zoom=1.02)
        amp = self.voice_amp(s.get("vkey"), lf)
        self.draw_sprite_bust(cv, s["sp"], 1330, 88 - amp * 9.0, 1520)
        self.draw_a2_podium(cv, ang, y_top=845.0)

        if not is_hit or hit_dt < 2:
            cv.save()
            cv.translate(fx_pos, fy_pos)
            cv.rotate(rot_deg)
            for li, ln in enumerate(flines):
                ly_loc = li * line_h
                if s["weak"] and weak_span and weak_span in ln:
                    idx_w = ln.find(weak_span)
                    pre = ln[:idx_w]
                    mid = weak_span
                    post = ln[idx_w + len(weak_span):]
                    x_c = 0.0
                    if pre:
                        draw_a2_floating_word(cv, pre, x_c, ly_loc, f_cur, "white")
                        x_c += f_cur.measureText(pre)
                    # 破绽短语与周边白字严格一体同步摇摆，绝不单独缩放跳动！
                    draw_a2_floating_word(cv, mid, x_c, ly_loc, f_cur, weak_style)
                    x_c += f_cur.measureText(mid)
                    if post:
                        draw_a2_floating_word(cv, post, x_c, ly_loc, f_cur, "white")
                else:
                    draw_a2_floating_word(cv, ln, 0.0, ly_loc, f_cur, "white")
            cv.restore()
        else:
            sh_sc = 0.85 + hit_dt * 0.12
            sh_a = clamp(1.0 - hit_dt / 10.0)
            cv.save()
            cv.translate(cx_w, cy_w); cv.scale(sh_sc, sh_sc)
            draw_screen_vfx(cv, self.vfx_shatter, skia.Rect.MakeXYWH(-640, -360, 1280, 720), alpha=sh_a)
            cv.restore()

        cv.restore()  # 结束电影摇摆摄影机世界层

        # ---- 2. 原版四角实机 HUD（切记：绝对零对话框！左下 6 孔银龙左轮真实转动！） ----
        total_st = max(1, s.get("stmt_total", 4))
        p_frac = (s["stmt_idx"] + prog) / float(total_st)
        recoil = 0.0
        is_firing_now = bool(s["weak"] and fire_f - 8 <= lf <= fire_f + 3)
        if is_firing_now:
            recoil = 26.0 * max(0.0, 1.0 - abs(lf - (fire_f - 6)) / 6.0)
        step_rot = s["stmt_idx"] * 60.0 + 60.0 * clamp(ease_out_back(lf / 11.0), 0.0, 1.06) + lf * 0.55
        if s["weak"] and fire_f > 0 and lf >= fire_f - 8:
            step_rot += 60.0 * clamp(ease_out_cubic((lf - (fire_f - 8)) / 8.0))
        s["_recoil_x"] = recoil
        s["_is_firing"] = is_firing_now
        self.draw_nonstop_hud(cv, s, gf, step_rot, prog_frac=p_frac, ch=ch)
        s["_recoil_x"] = 0.0
        s["_is_firing"] = False

        # ---- 3. 置顶交互层：正版 V3 风格双态切换准星（状态A普通寻靶轻游标 -> 状态B触碰破绽瞬间四瓣菱形收拢聚焦！） ----
        if s["weak"]:
            samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
            if not is_hit or hit_dt < 2:
                lock_t = ease_out_cubic(lf / float(max(1, fire_f - 10)))
                cx_r = 280 + (scr_wx - 280) * lock_t
                cy_r = 840 + (scr_wy - 840) * lock_t
                is_locking = (lock_t >= 0.72)

                cv.save()
                cv.translate(cx_r, cy_r)
                if not is_locking:
                    # 【状态 A：普通寻靶轻盈光标】极简清透的四枚外扩游标角括弧 + 中央小白点（绝不杂乱厚重！）
                    idle_r = 46.0 + 4.0 * math.sin(gf * 0.25)
                    cv.rotate(gf * 1.4)
                    for ki in range(4):
                        cv.save(); cv.rotate(ki * 90.0)
                        arc_p = skia.Path()
                        arc_p.moveTo(idle_r - 12, -idle_r); arc_p.lineTo(idle_r, -idle_r); arc_p.lineTo(idle_r, -idle_r + 12)
                        cv.drawPath(arc_p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6.5, Color=skia.Color(0, 0, 0, 200)))
                        cv.drawPath(arc_p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, Color=skia.Color(225, 245, 255, 235)))
                        cv.restore()
                    cv.drawCircle(0, 0, 5.5, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 210)))
                    cv.drawCircle(0, 0, 3.0, skia.Paint(AntiAlias=True, Color=skia.Color(240, 252, 255, 245)))
                else:
                    # 【状态 B：瞄准锁定·四瓣菱形高速收拢聚焦标】（100% 复刻正版 V3 菱形聚焦动态手感！）
                    snap_raw = clamp((lock_t - 0.72) / 0.28)
                    snap = ease_out_back(snap_raw)
                    # 冷暖高对比锁死色：论破(橙字)用锐利电冰蓝+纯白瓣+烈红核心；赞同(蓝字)用璀璨亮金+纯白瓣+炽橙核心！
                    main_col = skia.Color(255, 218, 42, 255) if is_consent else skia.Color(42, 232, 255, 255)
                    core_col = skia.Color(255, 92, 25, 255) if is_consent else skia.Color(255, 45, 95, 255)

                    # 1) 锁定瞬间向外轻弹一圈清脆回响聚焦细环（仅出现于收拢前段）
                    if snap_raw < 0.75:
                        rp_e = snap_raw / 0.75
                        ea = int(220 * (1.0 - rp_e))
                        er = 30.0 + rp_e * 62.0
                        dm_echo = skia.Path()
                        dm_echo.moveTo(0, -er); dm_echo.lineTo(er, 0); dm_echo.lineTo(0, er); dm_echo.lineTo(-er, 0); dm_echo.close()
                        cv.drawPath(dm_echo, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, Color=skia.Color(255, 255, 255, ea)))

                    # 2) 四枚锐利机械菱形聚焦翼从外圈 78px 瞬间向中心收拢咬死至 22px（强烈聚焦动态感！）
                    dist_wing = 78.0 - 56.0 * clamp(snap, 0.0, 1.06)
                    rot_focus = (1.0 - clamp(snap_raw)) * 38.0  # 收拢同时顺势旋正 38° 咬合正菱形！
                    cv.rotate(rot_focus)

                    # 内层锋利正菱形锁定线框（随收拢成型）
                    inner_r = 28.0 + (1.0 - clamp(snap_raw)) * 34.0
                    dm_in = skia.Path()
                    dm_in.moveTo(0, -inner_r); dm_in.lineTo(inner_r, 0); dm_in.lineTo(0, inner_r); dm_in.lineTo(-inner_r, 0); dm_in.close()
                    cv.drawPath(dm_in, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8.0, Color=skia.Color(0, 0, 0, 235)))
                    cv.drawPath(dm_in, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, Color=main_col))

                    # 四方位尖锐收拢箭翼（上下左右四枚锋利V形准星瓣向中心咬紧！）
                    for ki in range(4):
                        cv.save(); cv.rotate(ki * 90.0)
                        wing = skia.Path()
                        wing.moveTo(0, -(dist_wing))
                        wing.lineTo(13, -(dist_wing + 22))
                        wing.lineTo(0, -(dist_wing + 15))
                        wing.lineTo(-13, -(dist_wing + 22))
                        wing.close()
                        cv.drawPath(wing, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6.0, Color=skia.Color(0, 0, 0, 240)))
                        cv.drawPath(wing, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 255)))
                        cv.drawPath(wing, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.4, Color=main_col))
                        cv.restore()

                    # 中央高对比锁定十字尖与焦核
                    cv.drawCircle(0, 0, 7.5, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 245)))
                    cv.drawCircle(0, 0, 4.5, skia.Paint(AntiAlias=True, Color=core_col))
                cv.restore()

            if fire_f - 8 <= lf <= fire_f + 2:
                fp = clamp((lf - (fire_f - 8)) / 8.0)
                sx0, sy0 = 560.0, H - 175.0
                fx_b = sx0 + (scr_wx - sx0) * fp
                fy_b = sy0 + (scr_wy - sy0) * fp
                shot_ang = math.degrees(math.atan2(scr_wy - sy0, scr_wx - sx0))
                trail_x0 = sx0 + (scr_wx - sx0) * max(0.0, fp - 0.55)
                trail_y0 = sy0 + (scr_wy - sy0) * max(0.0, fp - 0.55)
                cv.drawLine(trail_x0, trail_y0, fx_b, fy_b,
                            skia.Paint(AntiAlias=True, StrokeWidth=34.0, Color=skia.Color(40, 225, 255, 165),
                                       MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
                cv.drawLine(trail_x0, trail_y0, fx_b, fy_b,
                            skia.Paint(AntiAlias=True, StrokeWidth=10.0, Color=skia.Color(240, 252, 255, 245)))
                if self.gpt_bullet_mid is not None:
                    bw_f = 420.0 * (1.0 - 0.16 * fp)
                    bh_f = bw_f * (self.gpt_bullet_mid.height() / float(self.gpt_bullet_mid.width()))
                    cv.save(); cv.translate(fx_b, fy_b); cv.rotate(shot_ang)
                    cv.drawImageRect(self.gpt_bullet_mid,
                                     skia.Rect.MakeWH(self.gpt_bullet_mid.width(), self.gpt_bullet_mid.height()),
                                     skia.Rect.MakeXYWH(-bw_f * 0.55, -bh_f * 0.5, bw_f, bh_f), samp, None)
                    ft_f = skia.Font(TF_BOLD, 24); ft_f.setEmbolden(True)
                    tw_f = ft_f.measureText(s["bullet"])
                    if tw_f > bw_f * 0.58:
                        ft_f = skia.Font(TF_BOLD, max(13.0, 24.0 * (bw_f * 0.58 / tw_f))); ft_f.setEmbolden(True)
                        tw_f = ft_f.measureText(s["bullet"])
                    draw_text_outlined(cv, s["bullet"], -tw_f * 0.5 - bw_f * 0.06, ft_f.getSize() * 0.34, ft_f,
                                       skia.Color(255, 255, 255, 255), skia.Color(4, 18, 45, 250), 4.5)
                    cv.restore()
                for pi in range(12):
                    ang_p = shot_ang * math.pi / 180.0 + math.pi + (pi - 5.5) * 0.14
                    dist_p = 45 + (pi * 31 + lf * 17) % 140
                    cv.drawCircle(fx_b + math.cos(ang_p) * dist_p, fy_b + math.sin(ang_p) * dist_p,
                                  3.5 + (pi % 3) * 2.2, skia.Paint(AntiAlias=True, Color=skia.Color(150, 248, 255, 230)))
                # 原版红白「瞄準發射」移至右上方外侧，彻底零压住飞驰言弹文字！
                if lf >= fire_f - 4 and self.a2_fire_fx is not None:
                    cv.save(); cv.translate(fx_b + 158, fy_b - 122); cv.rotate(-10.0)
                    cv.drawImageRect(self.a2_fire_fx, skia.Rect.MakeWH(self.a2_fire_fx.width(), self.a2_fire_fx.height()),
                                     skia.Rect.MakeXYWH(-195, -66, 390, 132), samp, None)
                    cv.restore()

        if is_hit and hit_dt < 3:
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(255, 255, 255, 230 if hit_dt == 0 else 135)))

    def render_strike_cutin(self, cv: skia.Canvas, s: dict, lf: int):
        """
        100% 复刻用户示范漫画分镜切入 + 原版 `학급재판(논스톱회의)-논파.png` 风格：
        斜切全屏的粗黑双白线漫画分镜条 + 实时高速斜向青蓝/炽橙速度线 +
        右侧漫框内银发龙娘大特写锐利侧颜推进 + 左侧高低错落狂放水墨白晕毛笔双字「论破 / 同意 / 斩断 / 驳倒」！
        """
        mode = s.get("mode", "refute")
        stamp_key = s.get("stamp", "")
        if mode == "consent":
            w1, w2 = "同", "意"
            c_bg1, c_bg2, c_ln = skia.Color(6, 155, 215, 255), skia.Color(0, 68, 155, 255), skia.Color(155, 248, 255, 190)
        elif "slash" in stamp_key or "cut" in stamp_key or "斩" in stamp_key:
            w1, w2 = "斩", "断"
            c_bg1, c_bg2, c_ln = skia.Color(0, 175, 210, 255), skia.Color(8, 52, 118, 255), skia.Color(175, 255, 255, 200)
        elif "驳" in stamp_key or "break" in stamp_key or "arm" in stamp_key:
            w1, w2 = "驳", "倒"
            c_bg1, c_bg2, c_ln = skia.Color(14, 150, 195, 255), skia.Color(8, 58, 108, 255), skia.Color(145, 240, 255, 195)
        else:
            w1, w2 = "论", "破"
            c_bg1, c_bg2, c_ln = skia.Color(12, 162, 208, 255), skia.Color(8, 62, 122, 255), skia.Color(160, 245, 255, 195)

        ox = math.sin(lf * 3.8) * max(0.0, (12 - lf) * 1.9)
        oy = math.cos(lf * 4.5) * max(0.0, (12 - lf) * 1.5)

        # 底层：暗化裁判室大厅（让斜切漫画条破屏感爆棚！）
        self.draw_hall_panorama(cv, lf * 0.6, zoom=1.08)
        cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(6, 10, 22, 188)))

        # 斜切漫画分镜条几何：倾斜 13.5° 贯穿全屏，前 6 帧极速撕裂展开！
        open_p = ease_out_back(lf / 6.5)
        half_h = 285.0 * clamp(open_p, 0.05, 1.08)

        cv.save()
        cv.translate(W * 0.5 + ox, H * 0.46 + oy)
        cv.rotate(13.5)

        strip_rect = skia.Rect.MakeLTRB(-1350, -half_h, 1350, half_h)

        # 漫画分镜条外阴影
        cv.drawRect(strip_rect.makeOutset(0, 24),
                    skia.Paint(Color=skia.Color(0, 0, 0, 180), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))

        # 1. 严密裁切进斜切漫画分镜条内部！
        cv.save()
        cv.clipRect(strip_rect, doAntiAlias=True)

        # 内部高速动态渐层底色
        bg_grad = skia.GradientShader.MakeLinear([(-1100, 0), (1100, 0)], [c_bg1, c_bg2])
        cv.drawRect(strip_rect, skia.Paint(Shader=bg_grad))

        # 实时高速水平飞驰漫画速度线（110 条粗细明暗交错！）
        for i in range(110):
            ly = -half_h + (i / 110.0) * (half_h * 2.0)
            lx = -1350 + ((i * 317 + lf * (95 + (i % 4) * 32)) % 2700)
            lw = 240 + (i % 7) * 140
            thick = 2.0 + (i % 4) * 2.2
            col_l = c_ln if (i % 3 != 0) else skia.Color(4, 24, 52, 135)
            cv.drawLine(lx - lw, ly, lx, ly, skia.Paint(AntiAlias=True, StrokeWidth=thick, Color=col_l))

        # 2. 右侧漫框内：超大特写银发龙娘锐利怒目侧颜滑入推进！（严密裁剪在斜切漫画条内！）
        # 反论斩断直接无缝平铺高清挥剑原画（顺斜切漫框走势完整露出紫眸+银龙角+整把电光言刃，彻底零拼接硬边、零切头！）
        use_slash = (w1 == "斩" and self.gpt_slash_cutin is not None)
        samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        slide_x = (1.0 - ease_out_cubic(lf / 8.0)) * 340.0 - lf * 1.4
        if use_slash:
            sc_i = 1.0 + 0.04 * ease_out_cubic(lf / float(max(1, s["n"])))
            cv.save()
            cv.translate(slide_x * 0.55, 0)
            cv.scale(sc_i, sc_i)
            # 16:9 挥剑原画横贯整条斜切漫框，银发龙娘脸部(72%,31%)精准对准右侧黄金位 (+520, -28)，左侧剑光自然延伸至书法背后！
            iw_s, ih_s = 1660.0, 934.0
            cv.drawImageRect(self.gpt_slash_cutin,
                             skia.Rect.MakeWH(self.gpt_slash_cutin.width(), self.gpt_slash_cutin.height()),
                             skia.Rect.MakeXYWH(-320, -312, iw_s, ih_s), samp, None)
            # 左侧平滑青蓝渐变过渡层（实色起点覆盖原图左缘 -320 以右至 -260，100% 彻底消灭拼接硬缝！）
            fade_l = skia.GradientShader.MakeLinear([(-260, 0), (220, 0)],
                                                    [skia.Color(4, 148, 202, 255), skia.Color(4, 130, 190, 210), skia.Color(4, 90, 160, 0)],
                                                    [0.0, 0.35, 1.0])
            cv.drawRect(skia.Rect.MakeLTRB(-1350, -half_h, 240, half_h), skia.Paint(Shader=fade_l))
            # 在平滑渐隐后的左侧补画高速白色速度线，让左半漫画条与右半执剑龙娘彻底融为一体！
            for i_s in range(42):
                ly_s = -half_h + (i_s / 42.0) * (half_h * 2.0)
                lx_s = -1350 + ((i_s * 271 + lf * (95 + (i_s % 3) * 35)) % 1550)
                lw_s = 190 + (i_s % 5) * 110
                cv.drawLine(lx_s - lw_s, ly_s, min(lx_s, 60), ly_s,
                            skia.Paint(AntiAlias=True, StrokeWidth=2.2 + (i_s % 3) * 1.8, Color=skia.Color(175, 252, 255, 175)))
            cv.restore()
        else:
            cv.save()
            cv.rotate(-13.5)  # 抵消漫框倾角，让银发龙娘立绘保持自然霸气昂首角度，仅外框斜切裁边！
            if self.gpt_side_clean is not None:
                # 将 800x920 的侧身怒喝银发龙娘水平镜像朝左怒视中央水墨大字，放大至头肩紫眸大特写！
                sc_i = 1.68 + 0.05 * ease_out_cubic(lf / float(max(1, s["n"])))
                cv.translate(455 + slide_x, 150)
                cv.scale(-sc_i, sc_i)
                cv.drawImageRect(self.gpt_side_clean, skia.Rect.MakeWH(self.gpt_side_clean.width(), self.gpt_side_clean.height()),
                                 skia.Rect.MakeXYWH(-380, -340, 800, 920), samp, None)
            else:
                self.draw_sprite_bust(cv, "스탠딩-GPT,04_point", 420 + slide_x, -260, 1480, is_gpt_holo=False)
            cv.restore()

        cv.restore()  # 结束漫框内裁切

        # 4. 斜切漫画分镜条粗黑外边 + 双道锐利漫画白线（100% 复刻原版 `논파.png` & 用户图 3！）
        p_blk = skia.Paint(AntiAlias=True, Color=skia.Color(8, 10, 14, 255))
        p_wht = skia.Paint(AntiAlias=True, Color=skia.Color(245, 252, 255, 255))
        cv.drawRect(skia.Rect.MakeLTRB(-1350, -half_h - 18, 1350, -half_h + 6), p_blk)
        cv.drawRect(skia.Rect.MakeLTRB(-1350, -half_h - 26, 1350, -half_h - 18), p_wht)
        cv.drawRect(skia.Rect.MakeLTRB(-1350, -half_h - 32, 1350, -half_h - 26), p_blk)

        cv.drawRect(skia.Rect.MakeLTRB(-1350, half_h - 6, 1350, half_h + 18), p_blk)
        cv.drawRect(skia.Rect.MakeLTRB(-1350, half_h + 18, 1350, half_h + 26), p_wht)
        cv.drawRect(skia.Rect.MakeLTRB(-1350, half_h + 26, 1350, half_h + 32), p_blk)

        # 5. 核爆级破框超大暴力泼墨书法（跳出漫框裁切画在最前层，占满左半屏约一半宽度，极强震撼冲击力！）
        codex_calli = (self.calli_consent_codex if w1 == "同" else
                       self.calli_slash_codex   if w1 == "斩" else
                       self.calli_break_codex   if w1 == "驳" else
                       self.calli_refute_codex)
        if codex_calli is not None:
            cp = ease_out_back(lf / 7.0)
            sc_c = 1.38 - 0.38 * clamp(cp, 0.0, 1.08)
            sc_fit = min(1060.0 / float(codex_calli.width()), 625.0 / float(codex_calli.height()))
            cw = codex_calli.width() * sc_fit
            ch = codex_calli.height() * sc_fit
            cv.save()
            cv.translate(-390, -18)
            cv.rotate(-5.0)
            cv.scale(sc_c, sc_c)
            cv.drawImageRect(codex_calli,
                             skia.Rect.MakeWH(codex_calli.width(), codex_calli.height()),
                             skia.Rect.MakeXYWH(-cw * 0.5, -ch * 0.5, cw, ch), samp, None)
            cv.restore()
        else:
            f_heavy_a = skia.Font(TF_BOLD, 285); f_heavy_a.setEmbolden(True); f_heavy_a.setSkewX(-0.22)
            f_heavy_b = skia.Font(TF_BOLD, 310); f_heavy_b.setEmbolden(True); f_heavy_b.setSkewX(-0.22)
            def draw_ink_char(ch_txt: str, font: skia.Font, px: float, py: float, rot: float, delay_f: int):
                if lf < delay_f:
                    return
                cp = ease_out_back((lf - delay_f) / 6.0)
                sc_c = 1.55 - 0.55 * clamp(cp, 0.0, 1.12)
                cv.save(); cv.translate(px, py); cv.rotate(rot); cv.scale(sc_c, sc_c)
                cv.drawSimpleText(ch_txt, 0, 0, font,
                                  skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=36,
                                             StrokeJoin=skia.Paint.kMiter_Join, Color=skia.Color(210, 252, 255, 225),
                                             MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 11)))
                cv.drawSimpleText(ch_txt, 0, 0, font,
                                  skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=18,
                                             StrokeJoin=skia.Paint.kMiter_Join, Color=skia.Color(255, 255, 255, 255)))
                cv.drawSimpleText(ch_txt, 0, 0, font,
                                  skia.Paint(AntiAlias=True, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=8,
                                             StrokeJoin=skia.Paint.kMiter_Join, Color=skia.Color(6, 8, 14, 255)))
                cv.restore()
            cv.save(); cv.rotate(-13.5)
            draw_ink_char(w1, f_heavy_a, -830, -24, -10.0, 1)
            draw_ink_char(w2, f_heavy_b, -535, 152, -6.0, 4)
            cv.restore()

        cv.restore()

        # 底部：原版 GPT 蓝白渐变实机名牌条 + 一击必杀台词（微下移保住斜切漫框完整构图！）
        self.draw_sdra2_dialog_box(cv, "gpt", s["text"], [], lf, s["n"], show_face=False)
        if lf < 5:
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(235, 252, 255, int(235 * (1.0 - lf / 5.0)))))

    # ------------------------------------------------------------------
    # 小游戏 2：A2 原版反论对决·真打（原版警戒分界线 + 无框漫符飞字 + 物理双半斜切 + 原版蓝红刀光/Codex VFX！）
    # ------------------------------------------------------------------
    def draw_rebuttal_top_bar(self, cv: skia.Canvas, balance: float, gf: int):
        """
        GPT × 音之小路奏 双阵营专属特化对抗进度条（彻底告别普通网页条！）：
        - 左侧 GPT 如月机关银发龙娘：冰蓝脉冲数据流能量管 + 银白菱形龙鳞几何刻度 + 锐利斜切翼框；
        - 右侧 音之小路奏 狂气摇滚魔女：血红暗紫扭曲五线谱波形 + 跳动猩红八分音符棘刺；
        - 中央交锋裂口：实时炸裂的蓝红交叉电弧锯齿刀芒与飞溅电火花！
        """
        bh = 94.0
        cv.drawRect(skia.Rect.MakeWH(W, bh), skia.Paint(Color=skia.Color(12, 14, 22, 245)))
        # 左右两侧阵营氛围斜纹（左冰蓝数据格、右血红音符棘刺！）
        cv.save(); cv.clipRect(skia.Rect.MakeXYWH(0, 0, W * 0.5, bh))
        for i in range(-2, 24):
            x0 = i * 48 + ((gf * 1.8) % 48)
            cv.drawLine(x0, 0, x0 - 30, bh, skia.Paint(StrokeWidth=2.0, Color=skia.Color(35, 200, 255, 42)))
        cv.restore()
        cv.save(); cv.clipRect(skia.Rect.MakeXYWH(W * 0.5, 0, W * 0.5, bh))
        for i in range(-2, 24):
            x0 = W * 0.5 + i * 48 - ((gf * 1.8) % 48)
            cv.drawLine(x0, 0, x0 + 30, bh, skia.Paint(StrokeWidth=2.0, Color=skia.Color(255, 35, 95, 48)))
        cv.restore()
        cv.drawRect(skia.Rect.MakeXYWH(0, bh - 4, W * 0.5, 4), skia.Paint(Color=skia.Color(60, 235, 255, 255)))
        cv.drawRect(skia.Rect.MakeXYWH(W * 0.5, bh - 4, W * 0.5, 4), skia.Paint(Color=skia.Color(255, 45, 115, 255)))

        # 左翼：KISARAGI GPT 徽标
        draw_text_outlined(cv, "GPT", 30, 52, self.f_name, skia.Color(130, 245, 255, 255), skia.Color(0, 25, 65, 245), 5.0)
        draw_text_outlined(cv, "HOPE AI", 32, 78, self.f_en, skia.Color(200, 235, 255, 225), skia.Color(0, 0, 0, 235), 2.5)
        # 右翼：OTONOKOUJI KANADE 徽标
        draw_text_outlined(cv, "音之小路 奏", W - 245, 52, self.f_name, skia.Color(255, 115, 165, 255), skia.Color(45, 0, 18, 245), 5.0)
        draw_text_outlined(cv, "REBUTTAL SHOWDOWN", W - 242, 78, self.f_en, skia.Color(255, 210, 95, 235), skia.Color(0, 0, 0, 235), 2.5)

        # 中央异形尖锐斜切双阵营对抗槽！
        bx0, bx1, by0, by1 = 380.0, 1540.0, 18.0, 72.0
        bmid = (by0 + by1) * 0.5
        split_x = bx0 + (bx1 - bx0) * clamp(balance, 0.10, 0.90)

        bar_shape = skia.Path()
        bar_shape.moveTo(bx0 + 22, by0); bar_shape.lineTo(bx1, by0)
        bar_shape.lineTo(bx1 - 22, by1); bar_shape.lineTo(bx0, by1); bar_shape.close()
        cv.drawPath(bar_shape, skia.Paint(AntiAlias=True, Color=skia.Color(10, 12, 22, 255)))

        cv.save()
        cv.clipPath(bar_shape, doAntiAlias=True)
        # 左侧 GPT 冰蓝数据流能量条 + 流动银白菱形龙鳞晶纹！
        p_l = skia.Path()
        p_l.moveTo(bx0, by0); p_l.lineTo(split_x + 12, by0); p_l.lineTo(split_x - 12, by1); p_l.lineTo(bx0, by1); p_l.close()
        cv.drawPath(p_l, skia.Paint(Shader=skia.GradientShader.MakeLinear([(bx0, 0), (split_x, 0)],
                                                                          [skia.Color(10, 75, 205, 255), skia.Color(45, 235, 255, 255)])))
        # 菱形龙鳞光波向右高速流动
        for di in range(28):
            dx = bx0 + ((di * 46 + gf * 3.8) % max(46.0, split_x - bx0 + 46.0))
            if dx < split_x - 10:
                dm = skia.Path()
                dm.moveTo(dx, bmid - 14); dm.lineTo(dx + 14, bmid); dm.lineTo(dx, bmid + 14); dm.lineTo(dx - 14, bmid); dm.close()
                cv.drawPath(dm, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=skia.Color(220, 252, 255, 165)))

        # 右侧 音之小路奏 血红狂气摇滚槽 + 扭曲五线谱与锯齿脉冲波！
        p_r = skia.Path()
        p_r.moveTo(split_x + 12, by0); p_r.lineTo(bx1, by0); p_r.lineTo(bx1, by1); p_r.lineTo(split_x - 12, by1); p_r.close()
        cv.drawPath(p_r, skia.Paint(Shader=skia.GradientShader.MakeLinear([(split_x, 0), (bx1, 0)],
                                                                          [skia.Color(255, 28, 92, 255), skia.Color(115, 8, 52, 255)])))
        # 五线谱平行线 + 跳动摇滚棘刺锯齿
        for sl in range(5):
            ly = by0 + 10 + sl * 8.5
            cv.drawLine(split_x + 8, ly, bx1, ly, skia.Paint(StrokeWidth=1.4, Color=skia.Color(30, 5, 18, 130)))
        for ni in range(18):
            nx = bx1 - ((ni * 64 + gf * 3.8) % max(64.0, bx1 - split_x + 64.0))
            if nx > split_x + 14:
                ny = bmid + math.sin(ni * 1.7 + gf * 0.25) * 12.0
                cv.drawCircle(nx, ny, 6.0, skia.Paint(AntiAlias=True, Color=skia.Color(255, 225, 120, 210)))
                cv.drawLine(nx + 5, ny, nx + 5, ny - 18, skia.Paint(StrokeWidth=2.5, Color=skia.Color(255, 225, 120, 210)))
        cv.restore()

        # 双层银白+暗金锋利外框
        cv.drawPath(bar_shape, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4.5, Color=skia.Color(225, 245, 255, 245)))

        # 中央能量对撞爆裂刀芒（动态蓝红电弧锯齿！）
        clash = skia.Path()
        for ci in range(8):
            ca = ci * (math.pi / 4.0) + gf * 0.22
            rr = 34.0 if ci % 2 == 0 else 14.0
            px_c = split_x + math.cos(ca) * rr
            py_c = bmid + math.sin(ca) * rr
            if ci == 0: clash.moveTo(px_c, py_c)
            else: clash.lineTo(px_c, py_c)
        clash.close()
        cv.drawPath(clash, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 245),
                                      MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
        cv.drawPath(clash, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 255)))
        cv.drawLine(split_x + 18, by0 - 8, split_x - 18, by1 + 8, skia.Paint(StrokeWidth=5.0, Color=skia.Color(255, 245, 130, 255)))

        # 左右头像精装菱形徽框
        if self.icon_gpt is not None:
            cv.drawCircle(bx0 - 48, bmid, 42, skia.Paint(AntiAlias=True, Color=skia.Color(40, 230, 255, 255)))
            cv.drawImageRect(self.icon_gpt, skia.Rect.MakeWH(self.icon_gpt.width(), self.icon_gpt.height()),
                             skia.Rect.MakeXYWH(bx0 - 86, bmid - 38, 76, 76), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)
        if self.chibi_ka is not None:
            cv.drawCircle(bx1 + 48, bmid, 42, skia.Paint(AntiAlias=True, Color=skia.Color(255, 45, 110, 255)))
            cv.drawImageRect(self.chibi_ka, skia.Rect.MakeWH(self.chibi_ka.width(), self.chibi_ka.height()),
                             skia.Rect.MakeXYWH(bx1 + 10, bmid - 37, 76, 74), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)

    def render_rebuttal_intro(self, cv: skia.Canvas, s: dict, lf: int, gf: int):
        self.draw_hall_panorama(cv, gf * 1.4, zoom=1.12)
        cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(42, 6, 16, 155)))
        p = ease_out_back(lf / 11.0)
        ox = (1.0 - p) * 650.0 + math.sin(lf * 3.8) * max(0.0, (14 - lf) * 1.8)
        if self.ka_rebuttal_cut is not None:
            cv.save(); cv.translate(ox, 0)
            draw_img_fit(cv, self.ka_rebuttal_cut, skia.Rect.MakeXYWH(220, 40, 1480, 960))
            cv.restore()
        cv.drawRect(skia.Rect.MakeXYWH(60, 140, 500, 110), skia.Paint(Color=skia.Color(185, 15, 45, 235)))
        cv.drawRect(skia.Rect.MakeXYWH(60, 140, 500, 110), skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=skia.Color(255, 215, 65, 255)))
        draw_text_outlined(cv, "反论对决 · 真打", 92, 208, self.f_title, skia.Color(255, 255, 255, 255), skia.Color(20, 0, 5, 245), 6.0)
        self.draw_sdra2_dialog_box(cv, "ka", s["text"], [], lf, s["n"], show_face=False)
        if lf < 5:
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(255, 60, 90, int(210 * (1.0 - lf / 5.0)))))

    def render_rebuttal_duel(self, cv: skia.Canvas, s: dict, lf: int, gf: int):
        win_f = s["win_f"]
        if lf >= win_f:
            flf = lf - win_f
            # 若 Codex 新生成了专属 GPT 挥斩 Cut-in，优先采用；彻底去除会遮挡对话框的旧侧边黑柱 `a2_rb_cutframe`！
            cutin_name = "CUSTOM:a2_gpt_slash_cutin.png" if (ART_DIR / "a2_gpt_slash_cutin.png").exists() else "gpt_cutin_refute.png"
            self.render_strike_cutin(cv, {
                "mode": "refute", "cutin": cutin_name,
                "stamp": s["stamp"], "text": s["fin_text"], "n": s["fin_n"]
            }, flf)
            return

        cur_w = s["waves"][0]
        slashed_count = 0
        for w in s["waves"]:
            if lf >= w["slash_f"]:
                slashed_count += 1
            if w["start_f"] <= lf < w["start_f"] + w["n"]:
                cur_w = w
                break

        wlf = lf - cur_w["start_f"]
        sl_dt = lf - cur_w["slash_f"]
        is_slashed = (sl_dt >= 0)
        is_hitstop = (0 <= sl_dt < 3)
        bal = min(0.95, 0.34 + (slashed_count / max(1, len(s["waves"]))) * 0.58 + math.sin(gf * 0.55) * 0.015)

        ox, oy = 0.0, 0.0
        if is_slashed and sl_dt < 14:
            amp_s = (36.0 if cur_w["weak"] else 24.0) * (1.0 - sl_dt / 14.0)
            ox = math.sin(sl_dt * 3.9) * amp_s
            oy = math.cos(sl_dt * 4.7) * amp_s

        cv.save()
        cv.translate(ox, oy)
        # SDRA2 原版 360° 裁判室暗调聚焦 + 专属蓝红裂地能量氛围 + 原版中央黑黄警戒推拉边界线 (결계1)！
        self.draw_hall_panorama(cv, gf * 0.9, zoom=1.08)
        if self.duel_bg is not None:
            draw_img_cover(cv, self.duel_bg, skia.Rect.MakeWH(W, H), skia.Paint(Alphaf=0.62))

        # 斩击期轻度压暗中景背景，让冰蓝银龙言刃长剑与物理切碎飞字具备超高对比锐度（绝不过曝发白！）
        if is_slashed and sl_dt < 18:
            dim_a = int(95 * clamp(1.0 - max(0, sl_dt - 4) / 14.0))
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(4, 10, 24, dim_a)))

        # 随血槽左右推动的原版 A2 黑黄斜杠警戒竖界线！
        bound_x = W * clamp(bal, 0.28, 0.72)
        if self.a2_rb_border is not None:
            cv.drawImageRect(self.a2_rb_border, skia.Rect.MakeWH(self.a2_rb_border.width(), self.a2_rb_border.height()),
                             skia.Rect.MakeXYWH(bound_x - 360, 80, 720, 920),
                             skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)

        # 半身大特写正面交锋！斩击时 GPT 大幅冲锋挥剑、奏受击震退白闪！
        gpt_sp = "스탠딩-GPT,04_point" if is_slashed else "스탠딩-GPT,03_sharp"
        ka_sp = "스탠딩-카나데,안면예술" if (cur_w["weak"] and is_slashed) else ("스탠딩-카나데,광기2" if cur_w["idx"] >= 2 else "스탠딩-카나데,분노")
        gpt_push = (78.0 * clamp(1.0 - sl_dt / 14.0)) if (is_slashed and sl_dt < 14) else 0.0
        ka_amp = self.voice_amp(cur_w.get("vkey"), wlf)
        ka_recoil = (42.0 * clamp(1.0 - sl_dt / 12.0)) if (is_slashed and sl_dt < 12) else 0.0
        # 严丝合缝贴齐对话框实心上沿 (y = 818)，彻底消除悬空断腰感，同时绝不透入对话框黑底！
        cv.save()
        cv.clipRect(skia.Rect.MakeXYWH(0, 0, W, 818))
        self.draw_sprite_bust(cv, gpt_sp, 325 + gpt_push, 88, 1480, is_gpt_holo=True)
        self.draw_sprite_bust(cv, ka_sp, 1590 + ka_recoil, 96 - ka_amp * 10.0, 1480)
        cv.restore()

        # 100% 无框 A2 漫符斜切大字（普通词纯白黑边、弱点大词荧光青绿黑边！）-> 实打实的言刃物理劈碎飞散！
        ftxt = cur_w["float_txt"]
        tw = self.f_float_md.measureText(ftxt)
        bw, bh = tw + 160, 220
        fly_p = ease_out_cubic(wlf / float(max(1, cur_w["slash_f"] - cur_w["start_f"])))
        cx_b = 1390 - fly_p * 430.0
        cy_b = 455 + math.sin(cur_w["idx"] * 1.9) * 52.0
        w_style = "rebuttal_weak" if cur_w["weak"] else "white"
        flip_slash = (cur_w["idx"] % 2 == 1)
        # 斜斩主刀线两端点（从左下到右上，或从左上到右下交替挥劈！）
        dx_s = 540.0
        dy_s = -210.0 if not flip_slash else 210.0
        x_s0, y_s0 = cx_b - dx_s, cy_b - dy_s
        x_s1, y_s1 = cx_b + dx_s, cy_b + dy_s

        def draw_word_raw(canvas: skia.Canvas, px: float, py: float, a_val: int = 255):
            canvas.save()
            canvas.translate(px, py)
            canvas.rotate(-7.0 if cur_w["idx"] % 2 == 0 else 5.5)
            draw_a2_floating_word(canvas, ftxt, -tw * 0.5, 22, self.f_float_md, w_style, alpha=a_val)
            canvas.restore()

        # 阶段 A：拔剑预兆（slash_f 前 8 帧：冰蓝锁定剑轨+蓄能星芒清晰提示言刃出鞘！）
        if -8 <= sl_dt < 0:
            pre_p = (sl_dt + 8) / 8.0
            cur_x = x_s0 + (x_s1 - x_s0) * pre_p
            cur_y = y_s0 + (y_s1 - y_s0) * pre_p
            cv.drawLine(x_s0, y_s0, cur_x, cur_y,
                        skia.Paint(AntiAlias=True, StrokeWidth=10.0, Color=skia.Color(40, 225, 255, int(185 * pre_p)),
                                   MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
            cv.drawLine(x_s0, y_s0, cur_x, cur_y,
                        skia.Paint(AntiAlias=True, StrokeWidth=3.0, Color=skia.Color(240, 252, 255, int(245 * pre_p))))
            cv.drawCircle(cur_x, cur_y, 14 + pre_p * 12,
                          skia.Paint(Color=skia.Color(150, 248, 255, int(230 * pre_p)),
                                     MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))

        # 阶段 B：未斩绘制完整大字；斩中后执行 3 帧错位刀口定格 -> 26 帧清晰物理劈碎（弱点词更十字劈成 4 块碎字！）
        if not is_slashed:
            draw_word_raw(cv, cx_b, cy_b)
        else:
            # 计算飞散阶段时间（前 3 帧为锋利刀口微错位 Hit-Stop，随后高速撕裂翻飞整整 26 帧！）
            split_t = max(0, sl_dt - 2)
            alpha_p = int(clamp(1.0 - max(0, split_t - 10) / 18.0) * 255)
            # 沿主刀线的上下半切路径
            slope_y = (dy_s / dx_s) * bw
            p_upper = skia.Path()
            p_upper.moveTo(cx_b - bw, cy_b - bh); p_upper.lineTo(cx_b + bw, cy_b - bh)
            p_upper.lineTo(cx_b + bw, cy_b + slope_y); p_upper.lineTo(cx_b - bw, cy_b - slope_y); p_upper.close()
            p_lower = skia.Path()
            p_lower.moveTo(cx_b - bw, cy_b - slope_y); p_lower.lineTo(cx_b + bw, cy_b + slope_y)
            p_lower.lineTo(cx_b + bw, cy_b + bh); p_lower.lineTo(cx_b - bw, cy_b + bh); p_lower.close()

            if alpha_p > 5:
                if cur_w["weak"] and sl_dt >= 4:
                    # 弱点词触发十字二连斩：沿主刀线 + 逆向副刀线直接劈成 4 块文字碎片四散爆飞！
                    st2 = sl_dt - 3
                    p_left = skia.Path()
                    p_left.moveTo(cx_b - bw, cy_b - bh); p_left.lineTo(cx_b + 30, cy_b - bh)
                    p_left.lineTo(cx_b - 30, cy_b + bh); p_left.lineTo(cx_b - bw, cy_b + bh); p_left.close()
                    p_right = skia.Path()
                    p_right.moveTo(cx_b + 30, cy_b - bh); p_right.lineTo(cx_b + bw, cy_b - bh)
                    p_right.lineTo(cx_b + bw, cy_b + bh); p_right.lineTo(cx_b - 30, cy_b + bh); p_right.close()
                    quads = [
                        (p_upper, p_left,  -18.0 * st2 - 14, -15.0 * st2 - 8,  -3.6 * st2),
                        (p_upper, p_right,  19.0 * st2 + 14, -13.0 * st2 - 10,  3.2 * st2),
                        (p_lower, p_left,  -20.0 * st2 - 12,  14.0 * st2 + 10 + 0.9 * st2 * st2, -4.2 * st2),
                        (p_lower, p_right,  22.0 * st2 + 14,  16.0 * st2 + 12 + 1.1 * st2 * st2,  4.8 * st2),
                    ]
                    for pa, pb, tx_q, ty_q, rot_q in quads:
                        cv.save()
                        cv.translate(tx_q, ty_q)
                        cv.rotate(rot_q, cx_b, cy_b)
                        cv.clipPath(pa, doAntiAlias=True)
                        cv.clipPath(pb, doAntiAlias=True)
                        draw_word_raw(cv, cx_b, cy_b, alpha_p)
                        cv.restore()
                else:
                    # 普通波次：先 3 帧沿刀口错开 14px 露出刺目白青裂缝，再剧烈旋转劈飞！
                    sep_x = (14.0 if flip_slash else -14.0) + (-17.5 * split_t if not flip_slash else 17.5 * split_t)
                    sep_y = -11.0 - 13.5 * split_t + 0.65 * split_t * split_t
                    cv.save()
                    cv.translate(sep_x, sep_y)
                    cv.rotate((-2.9 if not flip_slash else 2.9) * split_t, cx_b, cy_b)
                    cv.clipPath(p_upper, doAntiAlias=True)
                    draw_word_raw(cv, cx_b, cy_b, alpha_p)
                    cv.restore()

                    cv.save()
                    cv.translate(-sep_x * 1.1, 12.0 + 14.5 * split_t + 1.15 * split_t * split_t)
                    cv.rotate((3.5 if not flip_slash else -3.5) * split_t, cx_b, cy_b)
                    cv.clipPath(p_lower, doAntiAlias=True)
                    draw_word_raw(cv, cx_b, cy_b, alpha_p)
                    cv.restore()

            # 阶段 C：实打实看得清清楚楚的「银龙冰蓝言刃长剑实斩 + 锋利裂口光刃 + 24 枚冰晶文字碎片爆射」！
            if sl_dt < 16:
                # 1) 清晰滑劈扫过飞字正中央的 Codex 银龙冰蓝言刃长剑 (`a2_sword_flash_vfx.png`，持续整整 14 帧 ~0.47s！)
                sw_img = load_pic("CUSTOM:a2_sword_flash_vfx.png", flip_x=flip_slash)
                if sw_img is not None and sl_dt < 14:
                    sw_p = ease_out_cubic(sl_dt / 10.0)
                    sw_a = clamp(1.0 - max(0, sl_dt - 5) / 9.0)
                    # 剑影沿斩击方向高速推进划穿台词！
                    sw_dx = (-180.0 + 260.0 * sw_p) * (-1.0 if flip_slash else 1.0)
                    sw_dy = (70.0 - 100.0 * sw_p)
                    cv.save()
                    cv.translate(cx_b + sw_dx, cy_b + sw_dy)
                    cv.scale(0.86 + 0.14 * sw_p, 0.86 + 0.14 * sw_p)
                    draw_screen_vfx(cv, sw_img, skia.Rect.MakeXYWH(-860, -484, 1720, 968), alpha=sw_a)
                    cv.restore()
                # 2) 柔和剑气残影（保留 0.72 透明度不糊白遮字！）
                sl_img = load_pic("CUSTOM:a2_blade_slash_vfx.png", flip_x=flip_slash)
                if sl_img is not None and sl_dt < 14:
                    sa_b = 0.72 * clamp(1.0 - sl_dt / 14.0)
                    cv.save(); cv.translate(cx_b, cy_b); cv.scale(0.84 + sl_dt * 0.03, 0.84 + sl_dt * 0.03)
                    draw_screen_vfx(cv, sl_img, skia.Rect.MakeXYWH(-720, -405, 1440, 810), alpha=sa_b)
                    cv.restore()
                # 3) 超锐利实心矢量电蓝-纯白斩口裂纹剑弧（把“切口”钉死在视觉焦点！）
                if sl_dt < 12:
                    la = int(255 * clamp(1.0 - sl_dt / 12.0))
                    # 外层电青剑气刃
                    cv.drawLine(x_s0, y_s0, x_s1, y_s1,
                                skia.Paint(AntiAlias=True, StrokeWidth=26.0 * (1.0 - sl_dt / 13.0),
                                           Color=skia.Color(20, 215, 255, int(la * 0.88)),
                                           MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)))
                    # 核心极锐利纯白剑锋（两头尖中间宽的菱形斩芒！）
                    blade_p = skia.Path()
                    nx_v = -dy_s / math.hypot(dx_s, dy_s)
                    ny_v =  dx_s / math.hypot(dx_s, dy_s)
                    bw_c = 13.0 * (1.0 - sl_dt / 12.0)
                    blade_p.moveTo(x_s0, y_s0)
                    blade_p.lineTo(cx_b + nx_v * bw_c, cy_b + ny_v * bw_c)
                    blade_p.lineTo(x_s1, y_s1)
                    blade_p.lineTo(cx_b - nx_v * bw_c, cy_b - ny_v * bw_c)
                    blade_p.close()
                    cv.drawPath(blade_p, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, la)))
                # 4) 弱点大词块追加逆向十字第二刀实剑与白青交叉剑芒！
                if cur_w["weak"] and 4 <= sl_dt < 16:
                    dt2 = sl_dt - 4
                    la2 = int(255 * clamp(1.0 - dt2 / 12.0))
                    sw_img2 = load_pic("CUSTOM:a2_sword_flash_vfx.png", flip_x=not flip_slash)
                    if sw_img2 is not None and dt2 < 11:
                        cv.save(); cv.translate(cx_b, cy_b)
                        draw_screen_vfx(cv, sw_img2, skia.Rect.MakeXYWH(-860, -484, 1720, 968), alpha=clamp(1.0 - dt2 / 11.0))
                        cv.restore()
                    cv.drawLine(cx_b - 480, cy_b + dy_s, cx_b + 480, cy_b - dy_s,
                                skia.Paint(AntiAlias=True, StrokeWidth=18.0 * (1.0 - dt2 / 12.0),
                                           Color=skia.Color(80, 255, 215, la2),
                                           MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
                    cv.drawLine(cx_b - 480, cy_b + dy_s, cx_b + 480, cy_b - dy_s,
                                skia.Paint(AntiAlias=True, StrokeWidth=6.0 * (1.0 - dt2 / 12.0),
                                           Color=skia.Color(255, 255, 255, la2)))

            # 5) 沿刀口爆射 24 枚锋利冰晶文字碎块与炽白电弧火星（sl_dt = 0..24 清晰飞溅！）
            if sl_dt < 24:
                sp_p = sl_dt / 24.0
                fa_sp = int(255 * clamp(1.0 - sp_p * sp_p))
                for pi in range(24):
                    seed = pi * 1.618 + cur_w["idx"] * 3.1
                    u_pos = ((pi / 23.0) - 0.5) * 0.9
                    ox_p = cx_b + dx_s * u_pos * 1.15
                    oy_p = cy_b + dy_s * u_pos * 1.15
                    ang_sp = math.atan2(dy_s, dx_s) + (1.25 if pi % 2 == 0 else -1.25) + math.sin(seed * 7.3) * 0.55
                    spd_sp = 190.0 + (pi % 5) * 85.0
                    px_s = ox_p + math.cos(ang_sp) * spd_sp * sp_p
                    py_s = oy_p + math.sin(ang_sp) * spd_sp * sp_p + 145.0 * sp_p * sp_p
                    sz_s = (16.0 - 10.0 * sp_p) * (1.25 if pi % 3 == 0 else 0.78)
                    if sz_s > 1.5:
                        cv.save(); cv.translate(px_s, py_s); cv.rotate(sl_dt * (12 if pi % 2 == 0 else -15) + pi * 25)
                        sh_tri = skia.Path()
                        sh_tri.moveTo(0, -sz_s); sh_tri.lineTo(sz_s * 0.8, sz_s * 0.35); sh_tri.lineTo(-sz_s * 0.6, sz_s * 0.7); sh_tri.close()
                        col_s = (skia.Color(255, 255, 255, fa_sp) if pi % 3 == 0 else
                                 skia.Color(60, 242, 255, fa_sp) if pi % 3 == 1 else
                                 skia.Color(30, 255, 195, fa_sp) if cur_w["weak"] else skia.Color(15, 22, 38, fa_sp))
                        cv.drawPath(sh_tri, skia.Paint(AntiAlias=True, Color=col_s))
                        cv.drawPath(sh_tri, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.0, Color=skia.Color(0, 0, 0, fa_sp)))
                        cv.restore()

        cv.restore()
        self.draw_rebuttal_top_bar(cv, bal, gf)
        # 底部统一使用 100% 不透明实底 + 48px 大字 SDRA2 实机对话框（零透底、绝不露腿！）
        self.draw_sdra2_dialog_box(cv, "ka", cur_w["say"], [], wlf, cur_w["n"], show_face=False)
        if is_hitstop and sl_dt < 2:
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(190, 248, 255, 155 if sl_dt == 0 else 70)))

    # ------------------------------------------------------------------
    # 小游戏 3：100% A2 原版对立辩论（黑白波普立体深井大厅 + 火焰黄金王座黑白鸦 + VS 晶体 + 橘白 HIT 爆裂！）
    # ------------------------------------------------------------------
    def render_scrum_intro(self, cv: skia.Canvas, s: dict, lf: int):
        """参考正版弹丸 V3 图 6「讨论争辩开始」冷蓝紫景深构图 + 粉蓝高速光丝 + 底部左右尖尾对立翼旗 + 六边形核心！"""
        samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        if self.a2_scrum_bg is not None:
            draw_img_cover(cv, self.a2_scrum_bg, skia.Rect.MakeWH(W, H))
        # V3 级冷蓝紫空气氛围统一调色罩
        cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(14, 24, 54, 115)))
        if self.a2_scrum_mc is not None:
            draw_img_fit(cv, self.a2_scrum_mc, skia.Rect.MakeXYWH(760, 130, 400, 620))

        # 两侧预热列阵（冷蓝紫协调透视，所有人与讲台均底边齐底 H=1080 一插到底，绝不半空截断！）
        for sp_l, lx, sc_l in [
            ("논의스크럼-산노지(좌).png", 560, 0.72),
            ("논의스크럼-소라(좌),발언.png", 415, 0.78),
            ("CUSTOM:scrum_gpt_left.png", 230, 0.88),
        ]:
            im_l = load_pic(sp_l)
            if im_l is not None:
                dw, dh = im_l.width() * sc_l, im_l.height() * sc_l
                cv.drawImageRect(im_l, skia.Rect.MakeWH(im_l.width(), im_l.height()),
                                 skia.Rect.MakeXYWH(lx - dw * 0.5, H - dh + 18, dw, dh), samp, None)
        for sp_r, rx, sc_r in [
            ("논의스크럼-마에다(우),발언.png", 1360, 0.72),
            ("논의스크럼-카사이(우),발언.png", 1505, 0.78),
            ("논의스크럼-카나데(우),발언.png", 1690, 0.88),
        ]:
            im_r = load_pic(sp_r)
            if im_r is not None:
                dw, dh = im_r.width() * sc_r, im_r.height() * sc_r
                cv.drawImageRect(im_r, skia.Rect.MakeWH(im_r.width(), im_r.height()),
                                 skia.Rect.MakeXYWH(rx - dw * 0.5, H - dh + 18, dw, dh), samp, None)

        # 图 6 同款粉蓝高速霓虹水平光丝横贯全屏！
        for si in range(18):
            sy = 375 + si * 11.5
            scol = skia.Color(255, 110, 225, 175) if si % 2 == 0 else skia.Color(85, 228, 255, 195)
            cv.drawLine(0, sy, W, sy, skia.Paint(AntiAlias=True, StrokeWidth=2.5 + (si % 3) * 1.4, Color=scol))

        # 居中大字「讨论争辩开始」（参考图 6 冰蓝白光字体！）
        p_t = ease_out_back(lf / 9.0)
        f_sc_st = skia.Font(TF_BOLD, 128); f_sc_st.setEmbolden(True)
        st_txt = "讨论争辩开始"
        st_w = f_sc_st.measureText(st_txt)
        cv.save(); cv.translate(W * 0.5, 495); cv.scale(1.3 - 0.3 * clamp(p_t, 0, 1.08), 1.3 - 0.3 * clamp(p_t, 0, 1.08))
        cv.drawSimpleText(st_txt, -st_w * 0.5, 38, f_sc_st,
                          skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=24,
                                     Color=skia.Color(55, 215, 255, 215),
                                     MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
        draw_text_outlined(cv, st_txt, -st_w * 0.5, 38, f_sc_st,
                           skia.Color(245, 252, 255, 255), skia.Color(15, 55, 125, 250), 8.0)
        cv.restore()

        # 底部：直接实装 Codex 精美绘制的 V3 级双色喷焰火箭翼旗 + 粉蓝发光六边形核心 + 同画风金属裂纹 VS 徽章！
        if lf >= 12:
            fp = ease_out_back((lf - 12) / 8.0)
            dx_f = (1.0 - clamp(fp, 0.0, 1.05)) * 360.0
            # 左侧冰蓝观点火箭翼旗（字体 100% 水平垂直正居中于蓝火箭金属弹身正心 cx=0.60, cy=0.507！）
            if self.scrum_ui_rocket_blue is not None:
                rw_i = 760.0
                rh_i = rw_i * (self.scrum_ui_rocket_blue.height() / float(self.scrum_ui_rocket_blue.width()))
                rx_l = 88.0 - dx_f
                ry_l = 928.0 - rh_i * 0.5
                cv.drawImageRect(self.scrum_ui_rocket_blue,
                                 skia.Rect.MakeWH(self.scrum_ui_rocket_blue.width(), self.scrum_ui_rocket_blue.height()),
                                 skia.Rect.MakeXYWH(rx_l, ry_l, rw_i, rh_i), samp, None)
                ft_l = skia.Font(TF_BOLD, 30); ft_l.setEmbolden(True)
                tw_l = ft_l.measureText(s["left_title"])
                if tw_l > 350: ft_l = skia.Font(TF_BOLD, max(19.0, 30.0 * (350.0 / tw_l))); ft_l.setEmbolden(True); tw_l = ft_l.measureText(s["left_title"])
                fm_l = ft_l.getMetrics()
                by_l = (ry_l + rh_i * 0.507) - (fm_l.fAscent + fm_l.fDescent) * 0.5
                draw_text_outlined(cv, s["left_title"], rx_l + rw_i * 0.60 - tw_l * 0.5, by_l, ft_l,
                                   skia.Color(245, 252, 255, 255), skia.Color(4, 18, 46, 250), 4.5)
            # 右侧绯红观点火箭翼旗（字体 100% 水平垂直正居中于红火箭金属弹身正心 cx=0.40, cy=0.508！）
            if self.scrum_ui_rocket_red is not None:
                rw_i = 760.0
                rh_i = rw_i * (self.scrum_ui_rocket_red.height() / float(self.scrum_ui_rocket_red.width()))
                rx_r = W - 88.0 - rw_i + dx_f
                ry_r = 928.0 - rh_i * 0.5
                cv.drawImageRect(self.scrum_ui_rocket_red,
                                 skia.Rect.MakeWH(self.scrum_ui_rocket_red.width(), self.scrum_ui_rocket_red.height()),
                                 skia.Rect.MakeXYWH(rx_r, ry_r, rw_i, rh_i), samp, None)
                ft_r = skia.Font(TF_BOLD, 30); ft_r.setEmbolden(True)
                tw_r = ft_r.measureText(s["right_title"])
                if tw_r > 350: ft_r = skia.Font(TF_BOLD, max(19.0, 30.0 * (350.0 / tw_r))); ft_r.setEmbolden(True); tw_r = ft_r.measureText(s["right_title"])
                fm_r = ft_r.getMetrics()
                by_r = (ry_r + rh_i * 0.508) - (fm_r.fAscent + fm_r.fDescent) * 0.5
                draw_text_outlined(cv, s["right_title"], rx_r + rw_i * 0.40 - tw_r * 0.5, by_r, ft_r,
                                   skia.Color(255, 244, 248, 255), skia.Color(48, 4, 20, 250), 4.5)
            # 中央 Codex 粉蓝交错碎片发光六边形核心 + 同画风金属斜切 VS 徽标！
            if self.scrum_ui_hex is not None:
                hs = 236.0
                cv.drawImageRect(self.scrum_ui_hex,
                                 skia.Rect.MakeWH(self.scrum_ui_hex.width(), self.scrum_ui_hex.height()),
                                 skia.Rect.MakeXYWH(W * 0.5 - hs * 0.5, 926.0 - hs * 0.5, hs, hs), samp, None)
                if self.scrum_badge_vs is not None:
                    draw_img_fit(cv, self.scrum_badge_vs, skia.Rect.MakeXYWH(W * 0.5 - 64, 926.0 - 54, 128, 108))
                else:
                    draw_text_outlined(cv, "VS", W * 0.5 - 30, 945, self.f_title, skia.Color(255, 238, 125, 255), skia.Color(0, 0, 0, 250), 5.5)

    def render_scrum_battle(self, cv: skia.Canvas, s: dict, lf: int, gf: int):
        """
        100% 正版《新弹丸论破V3》对立辩论（讨论争辩）导演级重构（全部启用 Codex 商业定制 UI & 火箭素材！）：
        1. 每轮发言即刻切至发言人【半屏超大近景特写】+ 顶部斜切霓虹视界光边（右反方粉紫 / 左我方电冰蓝）；
        2. 另一侧腾空浮现超大号无框立体飘浮观点字幕（核心论点亮黄/电青高亮），绝无底部常规黑对话框；
        3. 下半部左右两侧呈阶梯状排列 Codex 裂纹金属双色观点言弹条（附发言人侧颜头像）+ 正中粉蓝碎片六边形核心；
        4. 我方匹配对应冰蓝言弹撞碎敌方绯红言弹后，敌方该条红弹当场消除；
        5. 全部观点弹条撞完后（lf >= rush_f），爆发【终极观点火箭推力大比拼】：蓝红双火箭夹着六边形核心喷焰疯狂互推，
           伴随中央连打爆发环形光片，一路把冰蓝火箭顶推至屏幕最右尽头顶爆红弹 -> 瞬间炸出黄金不对称 6 格「全论破」！！
        """
        rush_f = s["rush_f"]
        samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

        # ==================== 阶段 C：全部观点撞完 -> 终极火箭推力互怼大比拼 -> 顶到屏幕尽头引爆黄金不对称「全论破」！ ====================
        if lf >= rush_f:
            rlf = lf - rush_f
            push_end_f = 84  # 2.8 秒高燃蓝红火箭互推压制至屏幕最右尽头！
            if rlf < push_end_f:
                u_p = rlf / float(push_end_f)
                # 火箭角力推进曲线：前段激烈拉锯 (0.50 -> 0.44 -> 0.56 -> 0.50)，中后段连打爆燃一路猛推至屏幕最右尽头 (1.06)！
                if u_p < 0.36:
                    q_p = u_p / 0.36
                    push_frac = 0.50 - 0.07 * math.sin(q_p * math.pi * 2.2) + 0.04 * q_p
                else:
                    q_p = (u_p - 0.36) / 0.64
                    # 伴随节拍连打脉冲逐格硬顶至屏幕尽头！
                    pulse_step = 0.015 * math.sin(q_p * math.pi * 16.0)
                    push_frac = 0.54 + 0.54 * (q_p ** 1.65) + pulse_step
                push_x = clamp(push_frac, 0.35, 1.08) * W

                # 激烈震屏随推力愈演愈烈
                shk = 4.0 + 18.0 * (u_p ** 1.4)
                ox_p = math.sin(rlf * 4.8) * shk
                oy_p = math.cos(rlf * 5.7) * shk * 0.65

                cv.save()
                cv.translate(ox_p, oy_p)
                if self.a2_scrum_bg is not None:
                    draw_img_cover(cv, self.a2_scrum_bg, skia.Rect.MakeXYWH(-48, -36, W + 96, H + 72))
                cv.drawRect(skia.Rect.MakeXYWH(-48, -36, W + 96, H + 72), skia.Paint(Color=skia.Color(12, 22, 48, 92)))
                if self.a2_scrum_mc is not None:
                    draw_img_fit(cv, self.a2_scrum_mc, skia.Rect.MakeXYWH(280, 120, 380, 620))

                # 中景双方领衔人物针锋相对近景角力特写（参考图 7 双方特写紧贴角力！）
                # 左侧：银发龙娘 GPT 压顶强推（优先启用完整银翼龙娘图彻底消除左缘硬切竖线，随推力向前猛进！）
                g_rush_img = self.gpt_fullbody_clean or self.gpt_side_clean
                if g_rush_img is not None:
                    if g_rush_img is self.gpt_fullbody_clean:
                        g_sc = 0.98 + 0.14 * u_p
                        gw, gh = g_rush_img.width() * g_sc, g_rush_img.height() * g_sc
                        cv.drawImageRect(g_rush_img,
                                         skia.Rect.MakeWH(g_rush_img.width(), g_rush_img.height()),
                                         skia.Rect.MakeXYWH(-110 + u_p * 170, 28, gw, gh), samp, None)
                    else:
                        g_sc = 1.24 + 0.16 * u_p
                        gw, gh = g_rush_img.width() * g_sc, g_rush_img.height() * g_sc
                        cv.drawImageRect(g_rush_img,
                                         skia.Rect.MakeWH(g_rush_img.width(), g_rush_img.height()),
                                         skia.Rect.MakeXYWH(-25, H - gh + 120, gw, gh), samp, None)
                # 右侧：音之小路奏咬牙死撑节节败退！（上提构图使头肩特写稳居半屏黄金位，彻底高出下方火箭绝不遮嘴！）
                ka_img = load_pic("논의스크럼-카나데(우),발언.png")
                if ka_img is not None:
                    k_sc = 1.48
                    kw, kh = ka_img.width() * k_sc, ka_img.height() * k_sc
                    cv.drawImageRect(ka_img, skia.Rect.MakeWH(ka_img.width(), ka_img.height()),
                                     skia.Rect.MakeXYWH(W - kw + 165 + u_p * 230, -265, kw, kh), samp, None)

                # 中央图 7 同款放射红蓝裂片连打爆发冲击环 + 高燃连打提示！（略向右微调避开龙娘脸颊！）
                beat_p = (rlf % 6) / 6.0
                cx_m, cy_m = W * 0.55, 435.0
                for si in range(12):
                    ang_m = (si / 12.0) * math.pi * 2.0 + rlf * 0.07
                    r0_m = 82.0 + beat_p * 32.0
                    r1_m = 215.0 + beat_p * 75.0
                    sp_w = 0.11
                    shard = skia.Path()
                    shard.moveTo(cx_m + math.cos(ang_m - sp_w * 0.5) * r0_m, cy_m + math.sin(ang_m - sp_w * 0.5) * r0_m)
                    shard.lineTo(cx_m + math.cos(ang_m - sp_w) * r1_m, cy_m + math.sin(ang_m - sp_w) * r1_m)
                    shard.lineTo(cx_m + math.cos(ang_m + sp_w) * r1_m, cy_m + math.sin(ang_m + sp_w) * r1_m)
                    shard.lineTo(cx_m + math.cos(ang_m + sp_w * 0.5) * r0_m, cy_m + math.sin(ang_m + sp_w * 0.5) * r0_m)
                    shard.close()
                    col_sh = skia.Color(42, 225, 255, 220) if si % 2 == 0 else skia.Color(255, 52, 118, 220)
                    cv.drawPath(shard, skia.Paint(AntiAlias=True, Color=col_sh))
                    cv.drawPath(shard, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, Color=skia.Color(8, 12, 24, 240)))

                # 中央连打脉冲圆钮（参考图 7 中间圆标！）
                btn_sc = 1.0 + 0.16 * (1.0 - beat_p)
                cv.save(); cv.translate(cx_m, cy_m); cv.scale(btn_sc, btn_sc)
                cv.drawCircle(0, 0, 68, skia.Paint(AntiAlias=True, Color=skia.Color(245, 252, 255, 250)))
                cv.drawCircle(0, 0, 68, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7.0, Color=skia.Color(22, 145, 235, 255)))
                draw_text_outlined(cv, "RUSH", -48, 16, self.f_name, skia.Color(15, 110, 215, 255), skia.Color(255, 255, 255, 255), 3.0)
                cv.restore()

                # ---- 底部终极蓝红双火箭喷焰互推！（严格跟随 push_x 推进到屏幕最右尽头顶爆！） ----
                ry_mid = 918.0
                # 1) 左侧我方冰蓝火箭（文字 100% 精确水平+垂直正居中于蓝火箭金属弹身 cx=0.60, cy=0.507！）
                if self.scrum_ui_rocket_blue is not None:
                    rb_w = 880.0 + u_p * 180.0
                    rb_h = rb_w * (self.scrum_ui_rocket_blue.height() / float(self.scrum_ui_rocket_blue.width()))
                    rb_x = (push_x - 58.0) - rb_w
                    rb_y = ry_mid - rb_h * 0.5
                    cv.drawOval(skia.Rect.MakeXYWH(rb_x - 90, ry_mid - 70, 360, 140),
                                skia.Paint(Color=skia.Color(65, 235, 255, int(130 + 95 * (1.0 - beat_p))),
                                           MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 28)))
                    cv.drawImageRect(self.scrum_ui_rocket_blue,
                                     skia.Rect.MakeWH(self.scrum_ui_rocket_blue.width(), self.scrum_ui_rocket_blue.height()),
                                     skia.Rect.MakeXYWH(rb_x, rb_y, rb_w, rb_h), samp, None)
                    f_rk = skia.Font(TF_BOLD, 38); f_rk.setEmbolden(True)
                    lt_rk = "虹上是替罪羊！"
                    lt_w = f_rk.measureText(lt_rk)
                    fm_rk = f_rk.getMetrics()
                    by_rk = (rb_y + rb_h * 0.507) - (fm_rk.fAscent + fm_rk.fDescent) * 0.5
                    draw_text_outlined(cv, lt_rk, rb_x + rb_w * 0.60 - lt_w * 0.5, by_rk, f_rk,
                                       skia.Color(255, 255, 255, 255), skia.Color(6, 20, 52, 250), 5.0)

                # 2) 右侧敌方绯红火箭（文字 100% 精确水平+垂直正居中于红火箭金属弹身 cx=0.40, cy=0.508！）
                if self.scrum_ui_rocket_red is not None:
                    rr_w = 820.0
                    rr_h = rr_w * (self.scrum_ui_rocket_red.height() / float(self.scrum_ui_rocket_red.width()))
                    rr_x = push_x + 58.0
                    rr_y = ry_mid - rr_h * 0.5
                    cv.drawImageRect(self.scrum_ui_rocket_red,
                                     skia.Rect.MakeWH(self.scrum_ui_rocket_red.width(), self.scrum_ui_rocket_red.height()),
                                     skia.Rect.MakeXYWH(rr_x, rr_y, rr_w, rr_h), samp, None)
                    f_rk = skia.Font(TF_BOLD, 36); f_rk.setEmbolden(True)
                    rt_rk = "虹上是真凶！"
                    rt_w = f_rk.measureText(rt_rk)
                    fm_rk = f_rk.getMetrics()
                    by_rk = (rr_y + rr_h * 0.508) - (fm_rk.fAscent + fm_rk.fDescent) * 0.5
                    draw_text_outlined(cv, rt_rk, rr_x + rr_w * 0.40 - rt_w * 0.5, by_rk, f_rk,
                                       skia.Color(255, 242, 248, 255), skia.Color(52, 4, 22, 250), 5.0)

                # 3) 中间被双火箭死死夹击推动的 Codex 粉蓝发光六边形核心 + 全程统一同画风金属裂纹 VS 徽标！
                if self.scrum_ui_hex is not None:
                    hs_p = 250.0 + 18.0 * (1.0 - beat_p)
                    cv.drawImageRect(self.scrum_ui_hex,
                                     skia.Rect.MakeWH(self.scrum_ui_hex.width(), self.scrum_ui_hex.height()),
                                     skia.Rect.MakeXYWH(push_x - hs_p * 0.5, ry_mid - hs_p * 0.5, hs_p, hs_p), samp, None)
                    if self.scrum_badge_vs is not None:
                        bs_p = 136.0 + 10.0 * (1.0 - beat_p)
                        draw_img_fit(cv, self.scrum_badge_vs, skia.Rect.MakeXYWH(push_x - bs_p * 0.5, ry_mid - bs_p * 0.44, bs_p, bs_p * 0.88))
                    else:
                        f_hx = skia.Font(TF_BOLD, 44); f_hx.setEmbolden(True)
                        hx_t = "VS"
                        draw_text_outlined(cv, hx_t, push_x - f_hx.measureText(hx_t) * 0.5, ry_mid + 15, f_hx,
                                           skia.Color(255, 238, 125, 255), skia.Color(0, 12, 36, 250), 5.0)

                cv.restore()

                # 4) 顶部高燃状态横标（置于震屏层外保持 HUD 纹丝不动，零露顶边黑缝！）
                cv.drawRect(skia.Rect.MakeWH(W, 74), skia.Paint(Color=skia.Color(8, 14, 28, 238)))
                draw_text_outlined(cv, "FINAL PUSH!!  //  终极观点推力决胜 — 推至屏幕尽头彻底碾压！",
                                   44, 50, self.f_name, skia.Color(125, 245, 255, 255), skia.Color(0, 0, 0, 245), 4.0)
                # 顶部实时推力进度槽
                bar_r = skia.Rect.MakeXYWH(W - 460, 24, 410, 26)
                cv.drawRect(bar_r, skia.Paint(Color=skia.Color(215, 32, 82, 245)))
                cv.drawRect(skia.Rect.MakeXYWH(W - 460, 24, 410 * clamp(push_frac, 0.0, 1.0), 26),
                            skia.Paint(Color=skia.Color(35, 228, 255, 255)))
                cv.drawRect(bar_r, skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, Color=skia.Color(255, 255, 255, 235)))

                # 顶到屏幕最右尽头前最后 5 帧白炽爆闪过渡进「全论破」！
                if rlf >= push_end_f - 5:
                    fa_end = int(245 * ((rlf - (push_end_f - 5)) / 5.0))
                    cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(210, 248, 255, fa_end)))
                return

            # ---- 终极核爆：黄金不对称按贡献比例 6 格怼脸冷蓝「全论破」爆发！ ----
            blf = rlf - push_end_f
            ox = math.sin(blf * 4.2) * max(0.0, (14 - blf) * 2.2)
            oy = math.cos(blf * 3.7) * max(0.0, (14 - blf) * 1.6)
            cv.save(); cv.translate(ox, oy)
            if self.scrum_all_break is not None:
                draw_img_cover(cv, self.scrum_all_break, skia.Rect.MakeXYWH(-48, -36, W + 96, H + 72))
            all_calli = self.calli_allbreak_codex or load_pic(f"CUSTOM:{s['stamp']}")
            if all_calli is not None:
                p = ease_out_back(blf / 8.0)
                sc = 1.46 - 0.46 * clamp(p, 0.0, 1.08)
                fit_s = min(1220.0 / float(all_calli.width()), 640.0 / float(all_calli.height()))
                cw, ch = all_calli.width() * fit_s, all_calli.height() * fit_s
                # 精准落位于右下星穹科技承托格与中轴黄金区 (x=1220, y=735)，大字霸气且完整露出左上 GPT 超级大特写！
                cv.translate(1210, 745); cv.scale(sc, sc)
                cv.drawOval(skia.Rect.MakeXYWH(-cw * 0.48, -ch * 0.34, cw * 0.96, ch * 0.68),
                            skia.Paint(Color=skia.Color(95, 235, 255, 185),
                                       MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 42)))
                cv.drawOval(skia.Rect.MakeXYWH(-cw * 0.36, -ch * 0.22, cw * 0.72, ch * 0.44),
                            skia.Paint(Color=skia.Color(240, 252, 255, 170),
                                       MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)))
                cv.drawImageRect(all_calli, skia.Rect.MakeWH(all_calli.width(), all_calli.height()),
                                 skia.Rect.MakeXYWH(-cw * 0.5, -ch * 0.5, cw, ch), samp, None)
            cv.restore()
            if blf < 5:
                cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(255, 255, 255, int(235 * (1.0 - blf / 5.0)))))
            return

        # ==================== 阶段 B：逐轮近景特写切镜 + 飘浮观点大字 + Codex 阶梯弹条对撞消除！（图 5 & 图 6！） ====================
        cur_ev = s["events"][0]
        cur_right_ev = None
        for ev in s["events"]:
            if ev["start_f"] <= lf < ev["start_f"] + ev["n"]:
                cur_ev = ev
                break
            if ev["side"] == "right":
                cur_right_ev = ev
        if cur_ev["side"] == "right":
            cur_right_ev = cur_ev

        elf = lf - cur_ev["start_f"]
        is_left = (cur_ev["side"] == "left")
        imp_f = cur_ev.get("impact_off", 11)
        is_imp = is_left and elf >= imp_f
        imp_dt = elf - imp_f if is_imp else -1

        # 按轮次整理左右双方全部言弹与角色配对
        r_evs = [e for e in s["events"] if e["side"] == "right"]
        l_evs = [e for e in s["events"] if e["side"] == "left"]
        cur_rd = cur_ev["round"]

        ox, oy = 0.0, 0.0
        if is_imp and imp_dt < 12:
            amp_s = 30.0 * (1.0 - imp_dt / 12.0)
            ox = math.sin(imp_dt * 4.1) * amp_s
            oy = math.cos(imp_dt * 3.5) * amp_s

        # 电影级微晃运镜（正版 V3 讨论争辩实机动态呼吸感！）
        cam_dx = math.sin(gf * 0.048) * 16.0
        cam_dy = math.cos(gf * 0.038) * 10.0

        cv.save()
        cv.translate(ox + cam_dx, oy + cam_dy)
        # 1. 背景：景深虚化压暗的波普深井大厅（四周过扫 overscan 防震屏/微晃露黑边！）
        if self.a2_scrum_bg is not None:
            draw_img_cover(cv, self.a2_scrum_bg, skia.Rect.MakeXYWH(-56, -48, W + 112, H + 96))
        cv.drawRect(skia.Rect.MakeXYWH(-56, -48, W + 112, H + 96), skia.Paint(Color=skia.Color(10, 18, 42, 138)))
        if self.a2_scrum_mc is not None:
            draw_img_fit(cv, self.a2_scrum_mc, skia.Rect.MakeXYWH(790, 145, 340, 560), skia.Paint(Alphaf=0.55))

        # 2. 正版 V3 图 5 / 图 6 核心：切至当前发言人的【半屏超大近景特写】！
        #   - 右方质疑发言 (not is_left)：右半屏超大近景特写（如音之小路奏 / 前田勇树），背景左深景深！
        #   - 左方反击发言 (is_left)：左半屏超大近景特写（如银发龙娘 GPT / 空），撞破后气势拉满！
        sp_ch = cur_ev["ch"]
        # 优先取该角色对应的 3/4 侧身对立立绘做超大近景特写（GPT 用高精度 `gpt_side_clean_nobg.png` 清晰度爆表！）
        team_list = s["left_team"] if is_left else s["right_team"]
        m_hit = [m for m in team_list if m["ch"] == sp_ch]
        slide_in = (1.0 - ease_out_cubic(elf / 9.0)) * 220.0
        # 按 7 位原版 논의스크럼 立绘实测真实头顶 y_min 对齐画布黄金头顶线（彻底杜绝高个子/礼帽角色切头、矮个子挡嘴！）
        SCRUM_HEAD_Y = {"so": 162, "sh": 128, "mk": 4, "ka": 319, "ks": 64, "ni": 145, "yu": 135}
        if is_left:
            # 我方近景在左半屏（冲出推进感，参考图 5/6！）
            if sp_ch == "gpt" and self.gpt_side_clean is not None:
                c_img = self.gpt_side_clean
                sc_c = 1.32 + 0.03 * ease_out_cubic(elf / float(max(1, cur_ev["n"])))
                dw, dh = c_img.width() * sc_c, c_img.height() * sc_c
                cv.drawImageRect(c_img, skia.Rect.MakeWH(c_img.width(), c_img.height()),
                                 skia.Rect.MakeXYWH(-65 - slide_in, H - dh + 165, dw, dh), samp, None)
            elif m_hit:
                c_img = load_pic(m_hit[0]["img"], flip_x=m_hit[0]["flip"])
                if c_img is not None:
                    hy_src = SCRUM_HEAD_Y.get(sp_ch, 150)
                    sc_base = 1.30 if sp_ch == "mk" else 1.48
                    sc_c = sc_base + 0.03 * ease_out_cubic(elf / float(max(1, cur_ev["n"])))
                    dw, dh = c_img.width() * sc_c, c_img.height() * sc_c
                    target_top = 16.0 if sp_ch == "mk" else 150.0
                    top_y = target_top - hy_src * sc_c
                    dx_l = (-12.0 if sp_ch == "mk" else -135.0) - slide_in
                    cv.drawImageRect(c_img, skia.Rect.MakeWH(c_img.width(), c_img.height()),
                                     skia.Rect.MakeXYWH(dx_l, top_y, dw, dh), samp, None)
        else:
            # 反方近景在右半屏（按真实头顶精准对齐黄金线 y=150，奏/河西/读卖/前田全员零切头、零挡嘴！）
            if m_hit:
                c_img = load_pic(m_hit[0]["img"], flip_x=m_hit[0]["flip"])
                if c_img is not None:
                    hy_src = SCRUM_HEAD_Y.get(sp_ch, 150)
                    sc_c = 1.48 + 0.03 * ease_out_cubic(elf / float(max(1, cur_ev["n"])))
                    dw, dh = c_img.width() * sc_c, c_img.height() * sc_c
                    top_y = 150.0 - hy_src * sc_c
                    cv.drawImageRect(c_img, skia.Rect.MakeWH(c_img.width(), c_img.height()),
                                     skia.Rect.MakeXYWH(W - dw + 145 + slide_in, top_y, dw, dh), samp, None)

        # 3. 图 5 / 图 6 顶部标志性斜切霓虹视界光边（左蓝 / 右粉紫斜贯全屏，两端过扫防微晃断线！）
        line_c = skia.Color(48, 228, 255, 255) if is_left else skia.Color(255, 82, 185, 255)
        y_l0, y_r0 = (96, 175) if is_left else (175, 96)
        cv.drawLine(-80, y_l0, W + 80, y_r0, skia.Paint(AntiAlias=True, StrokeWidth=20.0, Color=line_c,
                                                        MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
        cv.drawLine(-80, y_l0, W + 80, y_r0, skia.Paint(AntiAlias=True, StrokeWidth=5.0, Color=skia.Color(245, 252, 255, 255)))

        # 4. 撞击瞬间：蓝红 Codex 实体言弹在中央硬碰硬撞碎（原版 HIT 爆裂 + 玻璃碎裂！）
        if is_left and not is_imp:
            p_fly = ease_out_cubic(elf / float(max(1, imp_f)))
            if self.scrum_ui_bul_red is not None:
                bw_c, bh_c = 540.0, 180.0
                cv.drawImageRect(self.scrum_ui_bul_red,
                                 skia.Rect.MakeWH(self.scrum_ui_bul_red.width(), self.scrum_ui_bul_red.height()),
                                 skia.Rect.MakeXYWH(1060 - p_fly * 80, 410, bw_c, bh_c), samp, None)
            if self.scrum_ui_bul_blue is not None:
                bw_c, bh_c = 540.0, 180.0
                cv.drawImageRect(self.scrum_ui_bul_blue,
                                 skia.Rect.MakeWH(self.scrum_ui_bul_blue.width(), self.scrum_ui_bul_blue.height()),
                                 skia.Rect.MakeXYWH(240 + p_fly * 420, 410, bw_c, bh_c), samp, None)
        elif is_left and is_imp and imp_dt < 16:
            sa = clamp(1.0 - imp_dt / 16.0)
            sc_h = 0.85 + imp_dt * 0.08
            cv.save(); cv.translate(W * 0.5, 480); cv.scale(sc_h, sc_h)
            if self.a2_scrum_hit is not None:
                cv.drawImageRect(self.a2_scrum_hit, skia.Rect.MakeWH(self.a2_scrum_hit.width(), self.a2_scrum_hit.height()),
                                 skia.Rect.MakeXYWH(-340, -340, 680, 680), samp, skia.Paint(Alphaf=sa))
            draw_screen_vfx(cv, self.vfx_shatter, skia.Rect.MakeXYWH(-560, -315, 1120, 630), alpha=sa * 0.92)
            cv.restore()

        # 5. 正版 V3 图 5 / 图 6 同款【无框超大号立体飘浮观点字幕】（在发言人对面半屏豪迈展开，高亮核心论点！）
        show_say = (not is_left) or (is_imp and imp_dt >= 1)
        if show_say:
            say_f = elf if not is_left else (imp_dt - 1)
            pop_p = ease_out_back(say_f / 7.0)
            sc_say = 0.86 + 0.14 * clamp(pop_p, 0.0, 1.05)
            meta_sp = CHAR_META[sp_ch]
            # 对面半屏黄金留白区：左方发言 -> 字幕在右半屏 (x=890)；右方发言 -> 字幕在左半屏 (x=110)！
            box_x = 875.0 if is_left else 105.0
            max_sw = 920.0
            f_say = skia.Font(TF_BOLD, 74); f_say.setEmbolden(True)
            # 优先按中文逗号语义分段换行，避免拆断双字核心词并让最后一句高亮结论完整独行！
            raw_say = cur_ev["text"]
            def split_semantic(txt: str, fnt: skia.Font, mw: float) -> list[str]:
                if "，" in txt:
                    p1, p2 = txt.rsplit("，", 1)
                    l1 = wrap_cn_lines(p1 + "，", fnt, mw, max_lines=3)
                    l2 = wrap_cn_lines(p2, fnt, mw, max_lines=2)
                    if len(l1) + len(l2) <= 4:
                        return l1 + l2
                return wrap_cn_lines(txt, fnt, mw, max_lines=4)
            lines_say = split_semantic(raw_say, f_say, max_sw)
            if len(lines_say) >= 4:
                f_say = skia.Font(TF_BOLD, 62); f_say.setEmbolden(True)
                lines_say = split_semantic(raw_say, f_say, max_sw)
            lh_say = f_say.getSize() + 20.0
            y_say0 = 328.0

            cv.save()
            cv.translate(box_x + max_sw * 0.5, y_say0 + 110)
            cv.rotate(-1.8 if is_left else 1.8)
            cv.scale(sc_say, sc_say)
            cv.translate(-(box_x + max_sw * 0.5), -(y_say0 + 110))

            # 发言人空中铭签（与第一行大字留足 24px 净空隙，彻底零压字！）
            sp_tag = f"{meta_sp['name']}  //  {'反驳击破' if is_left else '质疑观点'}"
            f_tag = skia.Font(TF_BOLD, 30); f_tag.setEmbolden(True)
            tag_w = f_tag.measureText(sp_tag)
            tc1, tc2 = meta_sp["c1"], meta_sp["c2"]
            cv.drawRoundRect(skia.Rect.MakeXYWH(box_x, y_say0 - 136, tag_w + 40, 44), 8, 8,
                             skia.Paint(Color=skia.Color(tc1[0], tc1[1], tc1[2], 242)))
            cv.drawRoundRect(skia.Rect.MakeXYWH(box_x, y_say0 - 136, tag_w + 40, 44), 8, 8,
                             skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=skia.Color(255, 255, 255, 235)))
            draw_text_outlined(cv, sp_tag, box_x + 20, y_say0 - 104, f_tag,
                               skia.Color(255, 255, 255, 255), skia.Color(0, 0, 0, 245), 3.5)

            # 正常语句纯白粗黑描边，核心关键词（如「断手」「安眠药」「血迹」等）自动亮黄/冰蓝高亮（参考图 6「不在场证明」黄字！）
            kw_hi_style = "consent" if is_left else "weak"
            kw_core = cur_ev["kw"][:4]
            for li_s, ln_s in enumerate(lines_say):
                ly_cur = y_say0 + li_s * lh_say
                # 若整句最后一行或含关键词，给核心词做高能色点睛！
                if li_s == len(lines_say) - 1 and is_left:
                    draw_a2_floating_word(cv, ln_s, box_x, ly_cur, f_say, "consent")
                elif li_s == len(lines_say) - 1 and not is_left:
                    draw_a2_floating_word(cv, ln_s, box_x, ly_cur, f_say, "weak")
                else:
                    draw_a2_floating_word(cv, ln_s, box_x, ly_cur, f_say, "white")
            cv.restore()

        cv.restore()  # 结束主近景摇摆层

        # 6. 顶部原版 V3 风格进度点 + 毫秒时间表 + 右上 STATUS（图 5 / 图 6 同款高精顶栏！）
        tb_top = skia.Rect.MakeXYWH(W * 0.5 - 190, 16, 380, 52)
        cv.drawRect(tb_top, skia.Paint(Color=skia.Color(10, 16, 32, 232)))
        cv.drawRect(tb_top, skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=line_c))
        rem_ms = max(0, int((288.0 - (gf % 9000) / float(FPS)) * 1000))
        t_str = f"{rem_ms // 60000:02d} : {(rem_ms // 1000) % 60:02d} : {rem_ms % 1000:03d}"
        draw_text_outlined(cv, t_str, W * 0.5 - 125, 56, self.f_timer, skia.Color(245, 252, 255, 255), skia.Color(0, 12, 32, 248), 3.5)
        if self.a2_ns_status is not None:
            r_st = skia.Rect.MakeXYWH(W - 440, 12, 420, 166)
            cv.drawImageRect(self.a2_ns_status, skia.Rect.MakeWH(self.a2_ns_status.width(), self.a2_ns_status.height()), r_st, samp, None)
            if self.a2_ns_hp is not None:
                cv.drawImageRect(self.a2_ns_hp, skia.Rect.MakeWH(self.a2_ns_hp.width(), self.a2_ns_hp.height()), r_st, samp, None)
            if self.a2_ns_star is not None:
                cv.drawImageRect(self.a2_ns_star, skia.Rect.MakeWH(self.a2_ns_star.width(), self.a2_ns_star.height()), r_st, samp, None)

        # 7. 下半部两侧：正版 V3 图 5 / 图 6 同款【Codex 商业级阶梯双色观点言弹堆栈 + 中央粉蓝六边形核心！】
        #    每撞掉一个观点，敌方对应红弹就彻底消除，视觉极其爽快！
        hex_cx, hex_cy = W * 0.5, 922.0
        # 左侧：我方真相派冰蓝阶梯言弹栈（全 4 轮完整堆叠，紧凑错层绝不遮挡上方飘浮观点大字！）
        alive_l = [(i, e) for i, e in enumerate(l_evs) if not (i < cur_rd or (i == cur_rd and is_imp and imp_dt >= 8))]
        standby_idx_l = 0
        for orig_i, lev in alive_l:
            is_act_l = (orig_i == cur_rd)
            bw_s = 760.0 if is_act_l else 515.0
            bh_s = bw_s * (self.scrum_ui_bul_blue.height() / float(self.scrum_ui_bul_blue.width())) if self.scrum_ui_bul_blue else 120.0
            bx_s = (hex_cx - 88.0 - bw_s) if is_act_l else (18.0 + standby_idx_l * 14.0)
            if is_act_l:
                by_s = hex_cy - bh_s * 0.5
            else:
                by_s = hex_cy - 188.0 - standby_idx_l * 82.0
                standby_idx_l += 1
            p_dim = None if is_act_l else skia.Paint(Alphaf=0.76)
            if self.scrum_ui_bul_blue is not None:
                cv.drawImageRect(self.scrum_ui_bul_blue,
                                 skia.Rect.MakeWH(self.scrum_ui_bul_blue.width(), self.scrum_ui_bul_blue.height()),
                                 skia.Rect.MakeXYWH(bx_s, by_s, bw_s, bh_s), samp, p_dim)
            # 弹尾贴发言人小头像框
            f_ch = self.faces.get(lev["ch"])
            if f_ch is not None:
                av = 76.0 if is_act_l else 48.0
                ar = skia.Rect.MakeXYWH(bx_s + (54 if is_act_l else 38), by_s + bh_s * 0.5 - av * 0.5, av, av)
                cv.save(); cv.clipRect(ar)
                cv.drawImageRect(f_ch, skia.Rect.MakeXYWH(0, 0, f_ch.width(), min(f_ch.height(), f_ch.width())), ar, samp, p_dim)
                cv.restore()
                cv.drawRect(ar, skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, Color=skia.Color(125, 245, 255, 240 if is_act_l else 160)))
            f_bt = skia.Font(TF_BOLD, 38 if is_act_l else 26); f_bt.setEmbolden(True)
            fm_bt = f_bt.getMetrics()
            by_t = (by_s + bh_s * 0.5) - (fm_bt.fAscent + fm_bt.fDescent) * 0.5
            draw_text_outlined(cv, lev["kw"], bx_s + (155 if is_act_l else 104), by_t, f_bt,
                               skia.Color(255, 255, 255, 255 if is_act_l else 215), skia.Color(6, 16, 42, 248), 4.5 if is_act_l else 3.0)

        # 右侧：敌方误导派绯红阶梯言弹栈（全 4 轮完整堆叠，撞掉一个当场消失！）
        alive_r = [(i, e) for i, e in enumerate(r_evs) if not (i < cur_rd or (i == cur_rd and is_imp and imp_dt >= 6))]
        standby_idx_r = 0
        for orig_i, rev in alive_r:
            is_act_r = (orig_i == cur_rd)
            bw_s = 760.0 if is_act_r else 515.0
            bh_s = bw_s * (self.scrum_ui_bul_red.height() / float(self.scrum_ui_bul_red.width())) if self.scrum_ui_bul_red else 120.0
            bx_s = (hex_cx + 88.0) if is_act_r else (W - 18.0 - bw_s - standby_idx_r * 14.0)
            if is_act_r:
                by_s = hex_cy - bh_s * 0.5
            else:
                by_s = hex_cy - 188.0 - standby_idx_r * 82.0
                standby_idx_r += 1
            p_dim = None if is_act_r else skia.Paint(Alphaf=0.76)
            if self.scrum_ui_bul_red is not None:
                cv.drawImageRect(self.scrum_ui_bul_red,
                                 skia.Rect.MakeWH(self.scrum_ui_bul_red.width(), self.scrum_ui_bul_red.height()),
                                 skia.Rect.MakeXYWH(bx_s, by_s, bw_s, bh_s), samp, p_dim)
            f_ch = self.faces.get(rev["ch"])
            if f_ch is not None:
                av = 76.0 if is_act_r else 48.0
                ar = skia.Rect.MakeXYWH(bx_s + bw_s - (54 if is_act_r else 38) - av, by_s + bh_s * 0.5 - av * 0.5, av, av)
                cv.save(); cv.clipRect(ar)
                cv.drawImageRect(f_ch, skia.Rect.MakeXYWH(0, 0, f_ch.width(), min(f_ch.height(), f_ch.width())), ar, samp, p_dim)
                cv.restore()
                cv.drawRect(ar, skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=3.0, Color=skia.Color(255, 115, 175, 240 if is_act_r else 160)))
            show_txt_r = rev["kw"] if is_act_r else "？？？"
            f_bt = skia.Font(TF_BOLD, 38 if is_act_r else 26); f_bt.setEmbolden(True)
            tw_r = f_bt.measureText(show_txt_r)
            fm_bt = f_bt.getMetrics()
            by_t = (by_s + bh_s * 0.5) - (fm_bt.fAscent + fm_bt.fDescent) * 0.5
            draw_text_outlined(cv, show_txt_r, bx_s + bw_s - (155 if is_act_r else 104) - tw_r, by_t, f_bt,
                               skia.Color(255, 248, 252, 255 if is_act_r else 215), skia.Color(48, 6, 22, 248), 4.5 if is_act_r else 3.0)

        # 中央 Codex 粉蓝交错碎片发光六边形核心 + 全程统一同画风金属裂纹 VS 徽标（与左粉右蓝六边形 100% 绝配！）
        if self.scrum_ui_hex is not None:
            hs = 232.0
            cv.drawImageRect(self.scrum_ui_hex,
                             skia.Rect.MakeWH(self.scrum_ui_hex.width(), self.scrum_ui_hex.height()),
                             skia.Rect.MakeXYWH(hex_cx - hs * 0.5, hex_cy - hs * 0.5, hs, hs), samp, None)
            if self.scrum_badge_vs is not None:
                draw_img_fit(cv, self.scrum_badge_vs, skia.Rect.MakeXYWH(hex_cx - 66, hex_cy - 56, 132, 112))
            else:
                f_hxl = skia.Font(TF_BOLD, 44); f_hxl.setEmbolden(True)
                draw_text_outlined(cv, "VS", hex_cx - f_hxl.measureText("VS") * 0.5, hex_cy + 16, f_hxl,
                                   skia.Color(255, 238, 125, 255), skia.Color(0, 0, 0, 250), 5.0)

        if is_imp and imp_dt < 2:
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(220, 250, 255, 195 if imp_dt == 0 else 95)))

    # ------------------------------------------------------------------
    # 小游戏 4：100% SDRA2 第三章原版恐慌论战（五阶段爆甲摇滚魔女奏 + 原版舞台 + 原版双人眼神水晶条！）
    # ------------------------------------------------------------------
    def render_armament_intro(self, cv: skia.Canvas, s: dict, lf: int):
        if self.tts_stage_bg is not None:
            draw_img_cover(cv, self.tts_stage_bg, skia.Rect.MakeWH(W, H))
        cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(18, 4, 28, 130)))
        if self.a2_tts_hud is not None:
            draw_img_cover(cv, self.a2_tts_hud, skia.Rect.MakeWH(W, H))
        p = ease_out_back(lf / 11.0)
        cv.save(); cv.translate(W * 0.5, H * 0.48); cv.scale(p, p)
        tw = self.f_title.measureText("恐慌论战 · 节奏对决")
        draw_text_outlined(cv, "恐慌论战 · 节奏对决", -tw * 0.5, -10, self.f_title, skia.Color(255, 85, 165, 255), skia.Color(0, 0, 0, 250), 9.0)
        st = "PANIC TALK ACTION  //  OTONOKOUJI KANADE"
        draw_text_outlined(cv, st, -self.f_name.measureText(st) * 0.5, 62, self.f_name, skia.Color(115, 245, 255, 255), skia.Color(0, 0, 0, 245), 5.0)
        cv.restore()

    def render_armament_play(self, cv: skia.Canvas, s: dict, lf: int, gf: int):
        win_f = s["win_f"]
        if lf >= win_f:
            wlf = lf - win_f
            self.render_strike_cutin(cv, {
                "mode": "refute", "cutin": "gpt_cutin_refute.png",
                "stamp": s["stamp"], "text": s["fin_text"], "n": s["win_n"]
            }, wlf)
            return

        t_now = lf / float(FPS)
        is_finale = (lf >= s["finale_f"])
        cur_sh = s["shields"][-1]
        broken_cnt = 0
        just_broke_dt = 999
        for sh in s["shields"]:
            if lf >= sh["break_f"]:
                broken_cnt += 1
                just_broke_dt = min(just_broke_dt, lf - sh["break_f"])
            if sh["start_f"] <= lf < sh["start_f"] + sh["n"]:
                cur_sh = sh

        stage_idx = 2 if is_finale else cur_sh["stage"]
        bpm = [120, 150, 180][stage_idx]
        beat_phase = (t_now * bpm / 60.0) % 1.0
        pulse = math.exp(-beat_phase * 5.0)

        ox, oy = 0.0, 0.0
        if 0 <= just_broke_dt < 10:
            a_s = 28.0 * (1.0 - just_broke_dt / 10.0)
            ox = math.sin(just_broke_dt * 4.0) * a_s
            oy = math.cos(just_broke_dt * 3.2) * a_s

        cv.save()
        cv.translate(ox, oy)
        # 100% SDRA2 原版第三章演唱会舞台 (챕터3 TTS-배경.png) + 过扫防护盾碎震屏露黑边！
        if self.tts_stage_bg is not None:
            draw_img_cover(cv, self.tts_stage_bg, skia.Rect.MakeXYWH(-40, -32, W + 80, H + 64))
        cv.drawRect(skia.Rect.MakeXYWH(-40, -32, W + 80, H + 64), skia.Paint(Color=skia.Color(12, 4, 24, 95 - int(pulse * 35))))

        for li in range(4):
            sx_t = 320 + li * 420
            sway = math.sin(t_now * (2.2 + li * 0.5)) * 240
            beam = skia.Path()
            beam.moveTo(sx_t, 0); beam.lineTo(sx_t + sway - 140, H); beam.lineTo(sx_t + sway + 140, H); beam.close()
            bcol = skia.Color(0, 225, 255, int(26 + pulse * 30)) if li % 2 == 0 else skia.Color(255, 45, 130, int(26 + pulse * 30))
            cv.drawPath(beam, skia.Paint(Color=bcol))

        # 32 柱随 BPM 实时暴跳的青蓝/洋红演唱会霓虹频谱背景（极大幅度增强动画律动感！）
        for bi in range(32):
            bx_s = 120 + bi * 53
            bh_s = 36 + int((110 + pulse * 145) * (0.35 + 0.65 * abs(math.sin(t_now * (4.5 + stage_idx * 1.8) + bi * 0.55))))
            scol = skia.Color(0, 225, 255, 88) if bi % 2 == 0 else skia.Color(255, 50, 145, 88)
            cv.drawRect(skia.Rect.MakeXYWH(bx_s, 735 - bh_s, 36, bh_s), skia.Paint(Color=scol))

        # 统计当前连击数与最近一次音符命中时间差（三色与蓝/粉/金 Codex 晶体音符核 100% 同色匹配！）
        hit_cnt = 0
        last_hit_dt = 9.9
        last_hit_col = skia.Color(0, 235, 255, 255)
        lane_cols = [skia.Color(0, 235, 255, 255), skia.Color(255, 58, 148, 255),
                     skia.Color(255, 212, 48, 255), skia.Color(0, 235, 255, 255)]
        for b in s["beats"]:
            dt_b = t_now - b["t"]
            if dt_b >= 0.0:
                hit_cnt += 1
                if dt_b < last_hit_dt:
                    last_hit_dt = dt_b
                    last_hit_col = lane_cols[b["lane"]]

        # 100% SDRA2 原版第三章五阶段爆甲重金属摇滚魔女音之小路奏（等比放大并稳稳紧贴对话框实心上沿 y=818，绝不飘在半空！）
        rock_idx = 4 if is_finale else min(4, int(broken_cnt * 5 / max(1, len(s["shields"]))))
        rock_img = self.kanade_rock_stages[rock_idx]
        ka_amp = self.voice_amp(cur_sh.get("vkey"), lf - cur_sh["start_f"]) if not is_finale else 0.0
        ka_hit_flash = (0.0 <= last_hit_dt < 0.14)
        if rock_img is not None:
            sc_r = 1.0 + pulse * 0.042 + (0.025 if ka_hit_flash else 0.0)
            rh = 724.0 * sc_r
            rw = rh * (rock_img.width() / float(rock_img.height()))
            hit_jx = math.sin(lf * 9.0) * 14.0 if ka_hit_flash else 0.0
            rx = W * 0.5 - rw * 0.5 + hit_jx
            # 底部始终稳稳锚定在对话框实心上沿 y=818（受击或吟唱时自然贴地弹动，绝不留悬空缝！）
            ry = 824.0 - rh - ka_amp * 8.0
            cv.save()
            cv.clipRect(skia.Rect.MakeXYWH(0, 0, W, 818))
            p_rock = skia.Paint(AntiAlias=True)
            if ka_hit_flash:
                p_rock.setColorFilter(skia.ColorFilters.Blend(skia.Color(200, 250, 255, 115), skia.BlendMode.kSrcATop))
            cv.drawImageRect(rock_img, skia.Rect.MakeWH(rock_img.width(), rock_img.height()),
                             skia.Rect.MakeXYWH(rx, ry, rw, rh),
                             skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p_rock)
            cv.restore()

        # 音符命中瞬间：从判定圈直轰上方音之小路奏胸口的冰蓝脉冲音束 + 击中爆裂星芒（bar_y=708 与名牌条 y=758 彻底零接触！）
        bar_y = 708.0
        jx = 360.0
        if 0.0 <= last_hit_dt < 0.18:
            bp_h = last_hit_dt / 0.18
            ba = int(255 * (1.0 - bp_h))
            cv.drawLine(jx, bar_y, W * 0.5, 315,
                        skia.Paint(AntiAlias=True, StrokeWidth=18 * (1.0 - bp_h) + 3, Color=skia.Color(80, 240, 255, ba),
                                   MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))
            cv.drawLine(jx, bar_y, W * 0.5, 315,
                        skia.Paint(AntiAlias=True, StrokeWidth=6 * (1.0 - bp_h) + 2, Color=skia.Color(255, 255, 255, ba)))
            cv.drawCircle(W * 0.5, 315, 25 + bp_h * 95,
                          skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7 * (1.0 - bp_h),
                                     Color=skia.Color(180, 250, 255, ba)))

        # 护盾击碎瞬间爆出玻璃碎裂 VFX！
        if 0 <= just_broke_dt < 12:
            sa = clamp(1.0 - just_broke_dt / 12.0)
            draw_screen_vfx(cv, self.vfx_shatter, skia.Rect.MakeXYWH(420, 40, 1080, 608), alpha=sa)

        # 动感电音节奏光带 + 旋转双环激光判定圈（带实时击碎小球 14 枚晶体飞溅动画！）
        cv.drawRect(skia.Rect.MakeXYWH(170, bar_y - 36, 1580, 72), skia.Paint(Color=skia.Color(8, 12, 28, 220)))
        cv.drawRect(skia.Rect.MakeXYWH(170, bar_y - 36, 1580, 72),
                    skia.Paint(Shader=skia.GradientShader.MakeLinear([(170, 0), (540, 0)], [skia.Color(0, 210, 255, 65), skia.Color(0, 0, 0, 0)])))
        cv.drawLine(170, bar_y - 36, 1750, bar_y - 36, skia.Paint(StrokeWidth=3.5, Color=skia.Color(255, 70, 155, 245)))
        cv.drawLine(170, bar_y + 36, 1750, bar_y + 36, skia.Paint(StrokeWidth=3.5, Color=skia.Color(0, 235, 255, 245)))

        # 判定圈：回归清爽通透霓虹旋转双环激光判定圈（与清爽霓虹光点风格高度统一，击中瞬间高能脉冲回弹！）
        hit_kick = 1.0 + (0.24 * (1.0 - last_hit_dt / 0.14) if 0.0 <= last_hit_dt < 0.14 else 0.0)
        cv.save(); cv.translate(jx, bar_y); cv.rotate(gf * 4.5)
        r_j = min(44.0, (34.0 + pulse * 6.0) * hit_kick)
        cv.drawCircle(0, 0, r_j, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6.5,
                                            Color=skia.Color(255, 235, 90, 255)))
        for ki in range(4):
            ka_a = ki * (math.pi * 0.5)
            cv.drawLine(math.cos(ka_a) * (r_j - 9), math.sin(ka_a) * (r_j - 9),
                        math.cos(ka_a) * (r_j + 11), math.sin(ka_a) * (r_j + 11),
                        skia.Paint(StrokeWidth=4.5, Color=skia.Color(120, 248, 255, 255)))
        cv.restore()
        cv.drawCircle(jx, bar_y, 15, skia.Paint(AntiAlias=True, Color=skia.Color(0, 235, 255, 215)))

        lead_time = 1.45
        for b_i, b in enumerate(s["beats"]):
            dt = b["t"] - t_now
            col = lane_cols[b["lane"]]
            if 0.0 <= dt <= lead_time:
                nx = jx + (dt / lead_time) * 1340.0
                # 清爽高亮霓虹光点 + 同色流畅能量光尾（简洁利落、轨道清晰！）
                cv.drawLine(nx, bar_y, nx + 62, bar_y,
                            skia.Paint(AntiAlias=True, StrokeWidth=10, Color=col,
                                       MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
                cv.drawCircle(nx, bar_y, 26, skia.Paint(Color=col, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8)))
                cv.drawCircle(nx, bar_y, 19, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 255)))
                cv.drawCircle(nx, bar_y, 13, skia.Paint(AntiAlias=True, Color=col))
            elif -0.34 <= dt < 0.0:
                # 击碎光点极致破碎爆裂：纯白爆闪 + 玻璃星爆裂网 + 18 枚同色/银白锐利玻璃三角棱片四向飞散 + 双层扩散冲击环！
                hp = -dt / 0.34
                fa = int(255 * (1.0 - hp))
                if hp < 0.30:
                    cv.drawCircle(jx, bar_y, 26 + hp * 68,
                                  skia.Paint(Color=skia.Color(255, 255, 255, int(235 * (1.0 - hp / 0.30))),
                                             MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)))
                if self.vfx_shatter is not None and hp < 0.72:
                    sh_w = 175.0 + hp * 145.0
                    sh_h = sh_w * 0.56
                    draw_screen_vfx(cv, self.vfx_shatter,
                                    skia.Rect.MakeXYWH(jx - sh_w * 0.5, bar_y - sh_h * 0.5, sh_w, sh_h),
                                    alpha=(1.0 - hp / 0.72) * 0.86)
                cv.drawCircle(jx, bar_y, 32 + hp * 84,
                              skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(2.0, 9 * (1 - hp)),
                                         Color=skia.Color(255, 245, 145, fa)))
                cv.drawCircle(jx, bar_y, 18 + hp * 56,
                              skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(1.5, 5.5 * (1 - hp)),
                                         Color=col))
                for si in range(18):
                    ang_s = (si / 18.0) * math.pi * 2.0 + (b_i * 0.43)
                    spd = 90.0 + (si % 4) * 46.0
                    sx_p = jx + math.cos(ang_s) * spd * hp
                    sy_p = bar_y + math.sin(ang_s) * spd * hp + 32.0 * hp * hp
                    sz = (12.0 - hp * 8.5) * (1.25 if si % 2 == 0 else 0.78)
                    if sz > 1.2:
                        cv.save(); cv.translate(sx_p, sy_p); cv.rotate(math.degrees(ang_s) + hp * 215.0)
                        tri = skia.Path()
                        tri.moveTo(0, -sz); tri.lineTo(sz * 0.65, sz * 0.8); tri.lineTo(-sz * 0.75, sz * 0.35); tri.close()
                        cv.drawPath(tri, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, fa) if si % 3 == 0 else col))
                        cv.drawPath(tri, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.8, Color=skia.Color(0, 0, 0, fa)))
                        cv.restore()
                if hp < 0.68:
                    sc_p = 1.25 - 0.25 * hp
                    cv.save(); cv.translate(jx, bar_y - 58 - hp * 26); cv.scale(sc_p, sc_p)
                    draw_text_outlined(cv, "PERFECT!!", -72, 0, self.f_name,
                                       skia.Color(255, 238, 88, fa), skia.Color(0, 0, 0, fa), 4.5)
                    cv.restore()

        # 终结四拍拼句卡扣合成（彻底告别并列词堆！4 块飞入严丝合缝拼成完整致命短句「未开盖的急救箱滚出了抗生素！」）
        if is_finale:
            flf_i = lf - s["finale_f"]
            toks = s["finale_tokens"]
            shown = min(len(toks), 1 + flf_i // 13)
            # 当 4 块全部就位后，合拢并爆发出整体金色光环！
            merged_p = clamp((flf_i - 48) / 10.0) if flf_i >= 48 else 0.0
            f_tok = skia.Font(TF_BOLD, 56); f_tok.setEmbolden(True)
            widths = [f_tok.measureText(t) + 36 for t in toks]
            gap_cur = 22.0 * (1.0 - ease_out_cubic(merged_p))
            tot_w = sum(widths) + gap_cur * (len(toks) - 1)
            x_cur = W * 0.5 - tot_w * 0.5
            cy_box = 568.0
            # 半透底层长拼词槽底座
            cv.drawRoundRect(skia.Rect.MakeXYWH(x_cur - 26, cy_box - 50, tot_w + 52, 96), 14, 14,
                             skia.Paint(Color=skia.Color(8, 16, 36, 222)))
            cv.drawRoundRect(skia.Rect.MakeXYWH(x_cur - 26, cy_box - 50, tot_w + 52, 96), 14, 14,
                             skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=4.5,
                                        Color=skia.Color(255, 225, 85, 255) if merged_p > 0.5 else skia.Color(70, 235, 255, 235)))
            for ti, tok in enumerate(toks):
                bw_t = widths[ti]
                if ti < shown:
                    lp_t = ease_out_back((flf_i - ti * 13) / 7.0)
                    dy_t = (1.0 - clamp(lp_t, 0.0, 1.1)) * 90.0
                    cv.save(); cv.translate(0, dy_t)
                    if merged_p < 0.85:
                        cv.drawRoundRect(skia.Rect.MakeXYWH(x_cur, cy_box - 40, bw_t, 76), 10, 10,
                                         skia.Paint(Color=skia.Color(0, 95, 195, int(215 * (1.0 - merged_p * 0.7)))))
                    draw_a2_floating_word(cv, tok, x_cur + 18, cy_box + 20, f_tok, "weak" if merged_p > 0.4 else "consent")
                    cv.restore()
                else:
                    # 未拼入的空槽位脉冲占位符
                    cv.drawRoundRect(skia.Rect.MakeXYWH(x_cur, cy_box - 40, bw_t, 76), 10, 10,
                                     skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=skia.Color(95, 165, 215, 130)))
                x_cur += bw_t + gap_cur

        # 左上原版 OTONOKOUJI KANADE 血红眼神水晶条
        if self.a2_tts_hud is not None:
            cv.drawImageRect(self.a2_tts_hud, skia.Rect.MakeXYWH(0, 0, 1920, 220),
                             skia.Rect.MakeXYWH(0, 0, 1920, 220),
                             skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)

        cv.restore()
        # 右上角 BPM、护盾与实时弹跳 COMBO 计数！
        tot_sh = max(1, len(s["shields"]))
        sh_txt = f"STAGE {stage_idx+1} ({bpm} BPM)  |  SHIELD {max(0, tot_sh - broken_cnt)}/{tot_sh}"
        draw_text_outlined(cv, sh_txt, W - 560, 62, self.f_sub_sm, skia.Color(255, 225, 95, 255), skia.Color(0, 0, 0, 245), 4.0)
        if hit_cnt > 0:
            c_sc = 1.0 + (0.18 * (1.0 - last_hit_dt / 0.14) if ka_hit_flash else 0.0)
            cv.save(); cv.translate(W - 285, 145); cv.scale(c_sc, c_sc)
            draw_text_outlined(cv, f"{hit_cnt:02d} COMBO!", -135, 0, self.f_title,
                               skia.Color(100, 245, 255, 255), skia.Color(0, 15, 45, 250), 6.0)
            cv.restore()

        if is_finale:
            sent = s.get("finale_sentence") or "".join(s["finale_tokens"])
            self.draw_sdra2_dialog_box(cv, "gpt", f"拼合致命真相：「{sent}」", [sent], lf - s["finale_f"], s["finale_n"], show_face=False)
        else:
            self.draw_sdra2_dialog_box(cv, "ka", cur_sh["say"], ["连盖子都没打开过"], lf - cur_sh["start_f"], cur_sh["n"], show_face=False)

    # ------------------------------------------------------------------
    # 小游戏 5：高潮推理漫画再现（28 格原版彩色手绘漫画 + 压轴双子原画）
    # ------------------------------------------------------------------
    def render_climax_intro(self, cv: skia.Canvas, s: dict, lf: int):
        cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(10, 22, 46, 255)))
        p = ease_out_back(lf / 11.0)
        cv.save(); cv.translate(W * 0.5, H * 0.5); cv.scale(p, p)
        tw = self.f_title.measureText(s["title"])
        draw_text_outlined(cv, s["title"], -tw * 0.5, 0, self.f_title, skia.Color(255, 235, 110, 255), skia.Color(0, 0, 0, 245), 9.0)
        st = "SDRA2 原版 28 格彩色手绘漫画 · 从黎明到鬼屋全流程梳理"
        draw_text_outlined(cv, st, -self.f_name.measureText(st) * 0.5, 68, self.f_name, skia.Color(125, 240, 255, 255), skia.Color(0, 0, 0, 240), 5.0)
        cv.restore()

    def render_climax_page(self, cv: skia.Canvas, s: dict, lf: int, gf: int):
        cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(14, 24, 46, 255)))
        p_grid = skia.Paint(StrokeWidth=1.5, Color=skia.Color(45, 95, 160, 55))
        for gx in range(0, W, 60): cv.drawLine(gx, 0, gx, H, p_grid)
        for gy in range(0, H, 60): cv.drawLine(0, gy, W, gy, p_grid)

        cv.drawRect(skia.Rect.MakeWH(W, 82), skia.Paint(Color=skia.Color(8, 14, 28, 235)))
        cv.drawRect(skia.Rect.MakeXYWH(0, 78, W, 4), skia.Paint(Color=skia.Color(0, 225, 255, 255)))
        draw_text_outlined(cv, f"CLIMAX REASONING  //  {s['title']}", 44, 56, self.f_name, skia.Color(255, 232, 95, 255), skia.Color(0, 0, 0, 245), 4.5)
        draw_text_outlined(cv, f"PAGE {s['page']} / {s['total_pages']}", W - 260, 56, self.f_name, skia.Color(120, 242, 255, 255), skia.Color(0, 0, 0, 240), 4.0)

        prog = lf / float(max(1, s["n"]))
        active_idx = min(3, int(prog * 4.0))
        boxes = [
            skia.Rect.MakeXYWH(225, 102, 705, 304),
            skia.Rect.MakeXYWH(990, 102, 705, 304),
            skia.Rect.MakeXYWH(225, 434, 705, 304),
            skia.Rect.MakeXYWH(990, 434, 705, 304),
        ]
        for idx in [i for i in range(4) if i != active_idx] + [active_idx]:
            pnum = s["panels"][idx]
            img = load_pic(f"챕터3 클라이맥스-{pnum}.png")
            r = boxes[idx]
            is_act = (idx == active_idx)
            cv.save()
            if is_act:
                cv.translate(r.centerX(), r.centerY()); cv.scale(1.06, 1.06); cv.translate(-r.centerX(), -r.centerY())
                cv.drawRect(r.makeOutset(10, 10), skia.Paint(Color=skia.Color(0, 225, 255, 195), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12)))
            cv.drawRect(r.makeOutset(5, 5), skia.Paint(Color=skia.Color(255, 255, 255, 245 if is_act else 120)))
            if img is not None:
                paint = None if is_act else skia.Paint(ColorFilter=skia.ColorFilters.Matrix([0.62,0,0,0,0, 0,0.62,0,0,0, 0,0,0.62,0,0, 0,0,0,1,0]))
                draw_img_cover(cv, img, r, paint)
            cv.drawRect(skia.Rect.MakeXYWH(r.x() + 8, r.y() + 8, 72, 34),
                        skia.Paint(Color=skia.Color(0, 195, 255, 240) if is_act else skia.Color(15, 22, 40, 200)))
            draw_text_outlined(cv, f"#{pnum:02d}", r.x() + 18, r.y() + 33, self.f_hud, skia.Color(255, 255, 255, 255), skia.Color(0, 0, 0, 220), 2.5)
            cv.restore()

        self.draw_sdra2_dialog_box(cv, "gpt", s["narration"], [], lf, s["n"], show_face=False)

    def render_climax_reveal(self, cv: skia.Canvas, s: dict, lf: int):
        if self.climax_bg_img is not None:
            draw_img_cover(cv, self.climax_bg_img, skia.Rect.MakeWH(W, H))
        else:
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(42, 6, 20, 255)))
        ox = math.sin(lf * 4.5) * max(0.0, (16 - lf) * 1.8)
        cv.save(); cv.translate(ox, 0)
        if self.climax_reveal_img is not None:
            sc = ease_out_back(lf / 12.0) * 1.05
            cv.translate(W * 0.5, 470); cv.scale(sc, sc); cv.translate(-W * 0.5, -470)
            draw_img_fit(cv, self.climax_reveal_img, skia.Rect.MakeXYWH(460, 60, 1000, 820))
        cv.restore()
        stamp = load_pic(f"CUSTOM:{s['stamp']}")
        if stamp is not None and lf >= 10:
            p = ease_out_back((lf - 10) / 9.0)
            cv.save(); cv.translate(W * 0.5, 760); cv.scale(1.4 - 0.5 * clamp(p, 0, 1.15), 1.4 - 0.5 * clamp(p, 0, 1.15))
            cv.drawImageRect(stamp, skia.Rect.MakeWH(stamp.width(), stamp.height()),
                             skia.Rect.MakeXYWH(-stamp.width() * 0.42, -stamp.height() * 0.42, stamp.width() * 0.84, stamp.height() * 0.84),
                             skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)
            cv.restore()
        if lf < 6:
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(255, 240, 160, int(235 * (1.0 - lf / 6.0)))))

    # ------------------------------------------------------------------
    # 小游戏 6：原版裁判厅王座霓虹双真凶投票轮盘
    # ------------------------------------------------------------------
    def render_vote_roulette(self, cv: skia.Canvas, s: dict, lf: int, gf: int):
        if self.vote_stage_bg is not None:
            draw_img_cover(cv, self.vote_stage_bg, skia.Rect.MakeWH(W, H))
        else:
            cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(12, 8, 24, 255)))
        cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(6, 8, 18, 95)))

        roster = ["ka", "hi", "yo", "so", "sh", "mk", "ot", "ir", "ni", "ks", "yu"]
        t_s = lf / float(FPS)
        locked = (t_s >= 5.4)
        spin_ang = (t_s * 240.0 * max(0.0, 1.0 - t_s / 5.4)) if not locked else -16.0
        cx, cy, R = W * 0.5, 535.0, 408.0

        for i, ch in enumerate(roster):
            a = math.radians(i * (360.0 / len(roster)) - 90 + spin_ang)
            px = cx + math.cos(a) * R
            py = cy + math.sin(a) * R
            is_tgt = (ch in s["targets"])
            highlight = (locked and is_tgt) or (not locked and int(t_s * 14) % len(roster) == i)
            fimg = self.faces.get(ch)
            cv.save()
            rad = 68.0 if (locked and is_tgt) else 52.0
            clip_c = skia.Path(); clip_c.addCircle(px, py, rad)
            cv.drawCircle(px, py, rad + 6, skia.Paint(Color=skia.Color(255, 40, 85, 255) if highlight else skia.Color(40, 50, 75, 220)))
            cv.save(); cv.clipPath(clip_c, doAntiAlias=True)
            if fimg is not None:
                cv.drawImageRect(fimg, skia.Rect.MakeXYWH(0, 0, fimg.width(), min(fimg.height(), fimg.width() * 1.1)),
                                 skia.Rect.MakeXYWH(px - rad, py - rad, rad * 2, rad * 2),
                                 skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)
            cv.restore()
            if locked and is_tgt:
                cv.drawLine(cx, cy, px, py, skia.Paint(StrokeWidth=12, Color=skia.Color(255, 35, 85, 185),
                                                       MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))
                cv.drawLine(cx, cy, px, py, skia.Paint(StrokeWidth=4, Color=skia.Color(255, 245, 150, 255)))
            cv.restore()

        if not locked:
            txt = "DUAL-ERROR CHECK..." if t_s > 4.0 else "VOTING TIME!!"
            draw_text_outlined(cv, txt, cx - self.f_title.measureText(txt) * 0.5, cy + 20, self.f_title,
                               skia.Color(255, 215, 70, 255) if t_s <= 4.0 else skia.Color(255, 55, 95, 255),
                               skia.Color(0, 0, 0, 250), 8.0)
        else:
            p = ease_out_back((t_s - 5.4) / 0.35)
            cv.save(); cv.translate(cx, cy + 12); cv.scale(p, p)
            cv.drawRect(skia.Rect.MakeXYWH(-335, -96, 670, 192), skia.Paint(Color=skia.Color(18, 8, 28, 242)))
            cv.drawRect(skia.Rect.MakeXYWH(-335, -96, 670, 192), skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=6, Color=skia.Color(255, 215, 65, 255)))
            t1 = "双真凶 · 判定正确！"
            t2 = "音之小路 奏  &  音之小路 响"
            draw_text_outlined(cv, t1, -self.f_title.measureText(t1) * 0.5, -10, self.f_title, skia.Color(255, 225, 75, 255), skia.Color(150, 15, 35, 250), 8.0)
            draw_text_outlined(cv, t2, -self.f_name.measureText(t2) * 0.5, 58, self.f_name, skia.Color(255, 130, 185, 255), skia.Color(0, 0, 0, 245), 5.0)
            cv.restore()

    def render_end_card(self, cv: skia.Canvas, s: dict, lf: int):
        cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(6, 12, 24, 255)))
        a = int(255 * clamp(lf / 24.0))
        if lf > s["n"] - 30:
            a = int(255 * clamp((s["n"] - lf) / 30.0))
        t1, t2, t3 = s["title"], s["subtitle"], s["credits"]
        draw_text_outlined(cv, t1, (W - self.f_title.measureText(t1)) * 0.5, 445, self.f_title, skia.Color(125, 235, 255, a), skia.Color(0, 0, 0, a), 6.0)
        draw_text_outlined(cv, t2, (W - self.f_name.measureText(t2)) * 0.5, 535, self.f_name, skia.Color(245, 250, 255, a), skia.Color(0, 0, 0, a), 4.0)
        draw_text_outlined(cv, t3, (W - self.f_sub_sm.measureText(t3)) * 0.5, 620, self.f_sub_sm, skia.Color(180, 200, 225, a), skia.Color(0, 0, 0, a), 3.0)

    def apply_cinema_blue_grade(self, cv: skia.Canvas):
        """
        全片级「达芬奇 / PS 电影冷蓝色彩协调管线」：
        1. 暗部注入通透午夜冷蓝 (Split-Toning)，轻柔收敛杂黄杂红，与原版弹丸偏蓝冷峻质感及银发龙娘冰蓝主调浑然一体；
        2. 叠加极克制的冷蓝空气柔光层 + 广角光学暗角，消除素材生硬拼贴感，全面拉升画面高级电影质感！
        """
        # 1) 轻柔冷蓝柔光调色层 (SoftLight + 暗部冷蓝提纯，不破坏纯白高光与肤色通透度！)
        cv.drawRect(skia.Rect.MakeWH(W, H),
                    skia.Paint(Color=skia.Color(28, 72, 138, 42), BlendMode=skia.BlendMode.kSoftLight))
        # 2) 极轻微冷蓝空气氛围提色 (Screen 极低不透明度让死黑暗部透出高级午夜蓝调，像正版 V3！)
        cv.drawRect(skia.Rect.MakeWH(W, H),
                    skia.Paint(Color=skia.Color(8, 22, 46, 22), BlendMode=skia.BlendMode.kScreen))
        # 3) 电影光学暗角 (Soft Cold Vignette，四周温柔收敛，自然聚焦中央人物与飞字)
        vign = skia.GradientShader.MakeRadial(
            (W * 0.5, H * 0.48), W * 0.68,
            [skia.Color(0, 0, 0, 0), skia.Color(6, 16, 36, 18), skia.Color(4, 10, 26, 78)],
            [0.0, 0.68, 1.0]
        )
        cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=vign))

    def draw_frame(self, cv: skia.Canvas, gf: int):
        cv.clear(skia.Color(0, 0, 0, 255))
        s, lf = self.find_shot(gf)
        typ = s["typ"]
        if typ == "title_card":       self.render_title_card(cv, s, lf)
        elif typ == "opening_pan":    self.render_opening_pan(cv, s, lf, gf)
        elif typ == "court":          self.render_court(cv, s, lf, gf)
        elif typ == "nonstop_intro":  self.render_nonstop_intro(cv, s, lf, gf)
        elif typ == "nonstop_stmt":   self.render_nonstop_stmt(cv, s, lf, gf)
        elif typ == "strike_cutin":   self.render_strike_cutin(cv, s, lf)
        elif typ == "rebuttal_intro": self.render_rebuttal_intro(cv, s, lf, gf)
        elif typ == "rebuttal_duel":  self.render_rebuttal_duel(cv, s, lf, gf)
        elif typ == "scrum_intro":    self.render_scrum_intro(cv, s, lf)
        elif typ == "scrum_battle":   self.render_scrum_battle(cv, s, lf, gf)
        elif typ == "armament_intro": self.render_armament_intro(cv, s, lf)
        elif typ == "armament_play":  self.render_armament_play(cv, s, lf, gf)
        elif typ == "climax_intro":   self.render_climax_intro(cv, s, lf)
        elif typ == "climax_page":    self.render_climax_page(cv, s, lf, gf)
        elif typ == "climax_reveal":  self.render_climax_reveal(cv, s, lf)
        elif typ == "vote_roulette":  self.render_vote_roulette(cv, s, lf, gf)
        elif typ == "end_card":       self.render_end_card(cv, s, lf)
        elif typ == "execution_insert":
            cv.clear(skia.Color(0, 0, 0, 255))
            return
        # 统一施加全片电影冷蓝色彩协调滤镜（原版偏蓝调色协调感！）
        self.apply_cinema_blue_grade(cv)


def create_gpu_surface():
    if not glfw.init():
        return None, None, None
    glfw.window_hint(glfw.VISIBLE, glfw.FALSE)
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    win = glfw.create_window(W, H, "sdra2_offscreen", None, None)
    if not win:
        glfw.terminate()
        return None, None, None
    glfw.make_context_current(win)
    ctx = skia.GrDirectContext.MakeGL()
    info = skia.ImageInfo.Make(W, H, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kPremul_AlphaType)
    surf = skia.Surface.MakeRenderTarget(ctx, skia.Budgeted.kNo, info)
    return win, ctx, surf


def export_previews(renderer: SDRA2Renderer):
    picks = []
    def add_first(typ: str, tag: str, frac: float = 0.5, extra_fn=None):
        for s in renderer.shots:
            if s["typ"] == typ and (extra_fn is None or extra_fn(s)):
                picks.append((tag, s["f"] + int(s["n"] * frac)))
                return

    add_first("title_card",    "01_title_card",      0.55)
    add_first("court",         "02_court_gpt",       0.45, lambda s: s["ch"] == "gpt")
    add_first("court",         "03_court_cg_pool",   0.45, lambda s: "수영장_설명1" in (s.get("cg") or ""))
    add_first("nonstop_stmt",  "04_nonstop_lock",    0.72, lambda s: s.get("weak"))
    add_first("strike_cutin",  "05_consent_cutin",   0.35, lambda s: s["mode"] == "consent")
    add_first("rebuttal_intro","06_rebuttal_kanade", 0.50)
    for s in renderer.shots:
        if s["typ"] == "rebuttal_duel":
            picks.append(("07_rebuttal_slash_split", s["f"] + s["waves"][1]["slash_f"] + 3))
            break
    for s in renderer.shots:
        if s["typ"] == "scrum_battle":
            ev_l = [e for e in s["events"] if e["side"] == "left"][0]
            picks.append(("08_scrum_4v4_clash", s["f"] + ev_l["start_f"] + ev_l["impact_off"] + 2))
            break
    for s in renderer.shots:
        if s["typ"] == "armament_play":
            picks.append(("09_armament_rhythm", s["f"] + s["shields"][1]["start_f"] + 25))
            break
    add_first("climax_page",   "10_climax_comic28",  0.38)
    add_first("climax_reveal", "11_climax_twins",    0.55)
    add_first("vote_roulette", "12_vote_dual_lock",  0.76)

    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    for tag, gf in picks:
        renderer.draw_frame(cv, gf)
        out_p = PREV_DIR / f"{tag}.png"
        surf.makeImageSnapshot().save(str(out_p), skia.kPNG)
        print(f"[PREVIEW] {out_p.name} (frame {gf})", flush=True)
    print(f"ALL {len(picks)} PREVIEWS EXPORTED -> {PREV_DIR}")


def render_range_mp4(renderer: SDRA2Renderer, f_start: int, f_end: int, out_mp4: Path, tag: str):
    t0 = time.time()
    win, ctx, surf = create_gpu_surface()
    if surf is None:
        print(f"[{tag}] GPU surface unavailable, falling back to CPU Skia surface", flush=True)
        surf = skia.Surface(W, H)
    else:
        print(f"[{tag}] Skia OpenGL GPU surface ready! Rendering frames [{f_start}, {f_end}) -> {out_mp4.name}", flush=True)

    cv = surf.getCanvas()
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgba",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "24", "-b:v", "0", "-maxrate", "3800k", "-bufsize", "7600k",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = f_end - f_start
    for idx, gf in enumerate(range(f_start, f_end), 1):
        renderer.draw_frame(cv, gf)
        if ctx is not None:
            ctx.flushAndSubmit()
        img = surf.makeImageSnapshot()
        proc.stdin.write(img.tobytes())
        if idx % 600 == 0 or idx == total:
            el = time.time() - t0
            print(f"[{tag}] {idx}/{total} frames ({idx/total*100:.1f}%, {idx/max(el,0.1):.1f} fps)", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"[{tag}] ffmpeg failed rc={rc}")
    print(f"[{tag}] DONE {out_mp4.name} in {time.time()-t0:.1f}s ({total/max(time.time()-t0,0.1):.1f} fps)", flush=True)
    sys.stdout.flush()
    os._exit(0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--previews", action="store_true")
    ap.add_argument("--range", type=str, default="")
    ap.add_argument("--out", type=str, default="")
    ap.add_argument("--tag", type=str, default="SEG")
    args = ap.parse_args()

    tl = json.loads((ROOT / "tl_sdra2_native.json").read_text(encoding="utf-8"))
    # 优先读取 100% SDRA2 原班声优音色日语 manifest
    ja_man = ROOT / "tts_ja_a2" / "voice_manifest_ja.json"
    vman_p = ja_man if ja_man.exists() else (ROOT / "tts_ja" / "voice_manifest_ja.json")
    vman = json.loads(vman_p.read_text(encoding="utf-8"))
    renderer = SDRA2Renderer(tl, vman)

    if args.previews:
        export_previews(renderer)
    elif args.range:
        a, b = [int(x) for x in args.range.split(":")]
        render_range_mp4(renderer, a, b, Path(args.out), args.tag)


if __name__ == "__main__":
    main()
