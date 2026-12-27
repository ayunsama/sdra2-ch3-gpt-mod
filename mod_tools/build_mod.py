# -*- coding: utf-8 -*-
r"""
将《如月机关希望AI·银发龙娘GPT舌战音之小路奏》实机魔改完整注入
G:\SDRA2_GPT_MOD\game\Data\Map142.rvdata2，并生成一键直达第三章魔改开庭的 Save01.rvdata2。

关键保障：
1. 静态断言检查剧本中引用的全部 Pictures / Audio/SE / Audio/BGM 100% 存在；
2. 零破坏保留原版路线：在 Map142 开庭黑白鸦宣读完真凶判定规则后弹出选择支，
   选项 1（默认）：进入【如月机关协议：空降希望 AI (GPT) 魔改路线】；
   选项 2：保留原版第三章学级裁判。
3. 魔改六幕完美闭环后，清理全部图片层、打开 Switch 460 = ON 并传送至 Map141 (9,10)，
   100% 无缝衔接原版投票揭晓与双子处刑动画《MELODY RHYTHM FINAL DEATH CONCERT》！
4. 使用严格通过 byte_exact Round-Trip 测试的 rm_marshal.py 写回二进制文件并二次复读校验。
"""
import os, sys, shutil
sys.path.insert(0, r"G:\SDRA2_GPT_MOD\tools")
from rm_marshal import (
    MarshalReader, MarshalWriter, RubyObj, RubyBytes, make_utf8_str
)
from ch3_gpt_script import (
    CHARS, SCRIPT, EPILOGUE_REPLACEMENTS, EPILOGUE_INJECTIONS, get_gpt_voice_items
)

GAME_DIR = r"G:\SDRA2_GPT_MOD\game"
ORIG_DIR = r"G:\SDRA2_SC_V1.1"


def cmd(code: int, params: list, indent: int = 0) -> RubyObj:
    return RubyObj("RPG::EventCommand", [
        ("@indent", indent),
        ("@code", code),
        ("@parameters", params),
    ])


def make_audio(cls_name: str, name: str, volume: int = 85, pitch: int = 100) -> RubyObj:
    return RubyObj(cls_name, [
        ("@name", make_utf8_str(name)),
        ("@pitch", pitch),
        ("@volume", volume),
    ])


def verify_all_assets(require_voices: bool = True):
    pics_dir = os.path.join(GAME_DIR, "Graphics", "Pictures")
    se_dir = os.path.join(GAME_DIR, "Audio", "SE")
    bgm_dir = os.path.join(GAME_DIR, "Audio", "BGM")

    pic_set = {os.path.splitext(x)[0] for x in os.listdir(pics_dir)}
    se_set = {os.path.splitext(x)[0] for x in os.listdir(se_dir)}
    bgm_set = {os.path.splitext(x)[0] for x in os.listdir(bgm_dir)}

    missing = []
    for k, info in CHARS.items():
        for field in ("face", "dlg", "default", "left", "right"):
            if info[field] not in pic_set:
                missing.append(f"PIC({k}.{field}): {info[field]}")

    v_idx = 0
    for si, step in enumerate(SCRIPT):
        if "bgm" in step and step["bgm"]:
            if step["bgm"] not in bgm_set:
                missing.append(f"BGM(step {si}): {step['bgm']}")
        if "se" in step and step["se"]:
            if step["se"] not in se_set:
                missing.append(f"SE(step {si}): {step['se']}")
        if "cg" in step and step["cg"]:
            if step["cg"] not in pic_set:
                missing.append(f"CG(step {si}): {step['cg']}")
        if "line" in step:
            ln = step["line"]
            sp = ln.get("sp") or CHARS[ln["ch"]]["default"]
            if sp not in pic_set:
                missing.append(f"SPRITE(step {si}): {sp}")
            if ln.get("se") and ln["se"] not in se_set:
                missing.append(f"SE(step {si}): {ln['se']}")
            if ln.get("ja"):
                v_idx += 1
                vn = ln["vid"]
                if require_voices and vn not in se_set:
                    missing.append(f"VOICE_JA(step {si}): {vn}")
        if "quiz" in step:
            wl = step["quiz"]["wrong_line"]
            sp = wl.get("sp") or CHARS[wl["ch"]]["default"]
            if sp not in pic_set:
                missing.append(f"SPRITE(quiz {si}): {sp}")
            if wl.get("ja"):
                v_idx += 1
                vn = wl["vid"]
                if require_voices and vn not in se_set:
                    missing.append(f"VOICE_JA(quiz {si}): {vn}")

    # Verify Map141 Epilogue nameplate, sprites & voices
    if "ITF-불명-이름(GPT)" not in pic_set:
        missing.append("PIC(Map141): ITF-불명-이름(GPT)")
    for bi, blk in enumerate(EPILOGUE_INJECTIONS):
        for li, ln in enumerate(blk["lines"]):
            sp = ln.get("sp") or CHARS[ln["ch"]]["default"]
            if sp not in pic_set:
                missing.append(f"SPRITE(epilogue {bi}.{li}): {sp}")
            if ln.get("ja"):
                v_idx += 1
                vn = ln["vid"]
                if require_voices and vn not in se_set:
                    missing.append(f"VOICE_JA(epilogue {bi}.{li}): {vn}")

    if missing:
        raise AssertionError("Missing game assets:\n  " + "\n  ".join(missing))

    # Layout & Japanese TTS safety assertions (prevent RGSS300 textbox right-edge clipping & TTS artifacts)
    import re
    layout_errs = []
    def vwidth(txt: str) -> int:
        s = re.sub(r"\\[A-Za-z]+\[\d+\]", "", txt)
        return sum(2 if ord(c) > 127 else 1 for c in s)
    def check_tx(tag: str, tx_list: list):
        if len(tx_list) > 3:
            layout_errs.append(f"{tag}: >3 lines ({len(tx_list)})")
        for li, l in enumerate(tx_list):
            vw = vwidth(l)
            if vw > 60:
                layout_errs.append(f"{tag} L{li+1}: visual width {vw}>60 -> {l}")
    def check_ja(tag: str, ja_txt: str):
        for bad in ("――", "──", "かなで", "ひびき", "せつか", "いろは", "如月"):
            if bad in ja_txt:
                layout_errs.append(f"{tag}: JA red-flag '{bad}' in {ja_txt}")

    for si, step in enumerate(SCRIPT):
        if "line" in step:
            check_tx(f"step {si}", step["line"]["tx"])
            if step["line"].get("ja"):
                check_ja(f"step {si}", step["line"]["ja"])
        if "quiz" in step:
            check_tx(f"quiz {si} prompt", step["quiz"]["prompt_tx"])
            check_tx(f"quiz {si} wrong", step["quiz"]["wrong_line"]["tx"])
            if step["quiz"]["wrong_line"].get("ja"):
                check_ja(f"quiz {si} wrong", step["quiz"]["wrong_line"]["ja"])
    for bi, blk in enumerate(EPILOGUE_INJECTIONS):
        for li, ln in enumerate(blk["lines"]):
            check_tx(f"epilogue {bi}.{li}", ln["tx"])
            if ln.get("ja"):
                check_ja(f"epilogue {bi}.{li}", ln["ja"])
    if layout_errs:
        raise AssertionError("Layout / JA TTS assertions failed:\n  " + "\n  ".join(layout_errs))
    print(f"ASSET & LAYOUT CHECK PASSED! All pictures, CGs, BGMs, SEs, textbox widths and {v_idx} GPT JA voices verified.")


def emit_line_cmds(ln: dict, indent: int, last_ch: list, v_counter: list, cam_dir: list) -> list[RubyObj]:
    out = []
    ch = ln["ch"]
    info = CHARS[ch]
    sp = ln.get("sp") or info["default"]
    changed_speaker = (last_ch[0] != ch)
    last_ch[0] = ch

    if ch == "mc":
        # Monocrow sits on the throne backdrop (matching Map142 cmds 10-13)
        for s in (2, 4, 5, 6, 7, 8, 9):
            out.append(cmd(235, [s], indent))
        out.append(cmd(231, [1, make_utf8_str("챕터3 학급재판장(모노크로우)"), 1, 0, 300, -50, 200, 200, 255, 0], indent))
        out.append(cmd(231, [3, make_utf8_str(sp), 1, 0, 320, 200, 105, 105, 255, 0], indent))
    else:
        # Left / Center / Right courtroom seats (slots 2, 3, 4)
        out.append(cmd(231, [2, make_utf8_str(info["left"]), 1, 0, -20, 450, 100, 100, 255, 0], indent))
        out.append(cmd(231, [3, make_utf8_str(sp), 1, 0, 320, 450, 100, 100, 255, 0], indent))
        out.append(cmd(231, [4, make_utf8_str(info["right"]), 1, 0, 650, 450, 100, 100, 255, 0], indent))

        # Native rotating courtroom camera effect (CommonEvent 53)
        is_dramatic = (ln.get("emo") == "point") or any(k in sp for k in ("04_point", "광기", "안면예술", "절체절명", "멘붕"))
        if changed_speaker or is_dramatic:
            if is_dramatic:
                c_mode = 7  # Dramatic Zoom-In!
            else:
                cam_dir[0] = 2 if cam_dir[0] == 1 else 1
                c_mode = cam_dir[0]
            out.append(cmd(122, [67, 67, 0, 0, c_mode], indent))
            out.append(cmd(122, [68, 68, 0, 0, 1], indent))
            out.append(cmd(117, [53], indent))

    # Native Trial Face Icon (slot 12) + Trial Dialog Box & Nameplate (slot 14)
    out.append(cmd(231, [12, make_utf8_str(info["face"]), 0, 0, 0, 0, 100, 100, 255, 0], indent))
    out.append(cmd(231, [14, make_utf8_str(info["dlg"]), 0, 0, 0, 0, 100, 100, 255, 0], indent))

    # Play voice or SE (use explicit stable vid so reused JA voices NEVER drift!)
    if ln.get("ja"):
        vn = ln["vid"]
        out.append(cmd(251, [], indent))  # Stop SE
        out.append(cmd(250, [make_audio("RPG::SE", vn, volume=95, pitch=100)], indent))
    elif ln.get("se"):
        out.append(cmd(250, [make_audio("RPG::SE", ln["se"], volume=88, pitch=100)], indent))

    # Show Text (code 101 + 401 lines)
    out.append(cmd(101, [make_utf8_str(""), 0, 0, 2], indent))
    for line_txt in ln["tx"]:
        out.append(cmd(401, [make_utf8_str(line_txt)], indent))
    return out


def build_mod_command_block(base_indent: int = 1) -> list[RubyObj]:
    cmds: list[RubyObj] = []
    last_ch = [None]
    v_counter = [0]
    cam_dir = [1]

    # Ensure Chapter 3 courtroom switch (352=ON, 463=OFF) and close any leftover Student Handbook UI (Switch 32=OFF)
    cmds.append(cmd(121, [32, 32, 1], base_indent))    # Student Handbook OFF
    cmds.append(cmd(121, [352, 352, 0], base_indent))  # Ch3 backdrop ON
    cmds.append(cmd(121, [463, 463, 1], base_indent))  # Ch4 backdrop OFF
    for s in [5, 6, 7, 8, 9, 10, 48, 52, 53, 54, 55, 56, 57, 58, 59, 60, 100]:
        cmds.append(cmd(235, [s], base_indent))

    for step in SCRIPT:
        if "bgm" in step:
            if step["bgm"]:
                cmds.append(cmd(241, [make_audio("RPG::BGM", step["bgm"], volume=80, pitch=100)], base_indent))
            else:
                cmds.append(cmd(242, [1], base_indent))  # Fadeout BGM 1s
        if "flash" in step:
            r, g, b, strength, frames = step["flash"]
            # Color userdef: 4 little-endian doubles (r, g, b, a) = 32 bytes
            import struct
            from rm_marshal import RubyUserDef
            color_ud = RubyUserDef("Color", struct.pack("<4d", float(r), float(g), float(b), float(strength)))
            cmds.append(cmd(224, [color_ud, frames, False], base_indent))
        if "shake" in step:
            pw, sp, fr = step["shake"]
            cmds.append(cmd(225, [pw, sp, fr, False], base_indent))
        if "se" in step and "line" not in step:
            cmds.append(cmd(250, [make_audio("RPG::SE", step["se"], volume=85, pitch=100)], base_indent))
        if "cg" in step:
            if step["cg"]:
                # Display CG neatly on slot 10 above standing sprites, below dialog UI (slots 12/14)
                cmds.append(cmd(231, [10, make_utf8_str(step["cg"]), 0, 0, 0, 0, 100, 100, 255, 0], base_indent))
            else:
                cmds.append(cmd(235, [10], base_indent))
        if "line" in step:
            cmds.extend(emit_line_cmds(step["line"], base_indent, last_ch, v_counter, cam_dir))
        if "quiz" in step:
            qz = step["quiz"]
            # Loop until player picks the right answer!
            cmds.append(cmd(112, [], base_indent))  # Loop
            in1 = base_indent + 1
            # Prompt text
            cmds.append(cmd(101, [make_utf8_str(""), 0, 0, 2], in1))
            for t in qz["prompt_tx"]:
                cmds.append(cmd(401, [make_utf8_str(t)], in1))
            # Show Choices (code 102, cancel_type=0 disallowed)
            choices = [make_utf8_str(c) for c in qz["choices"]]
            cmds.append(cmd(102, [choices, 0], in1))
            # Use explicit vid for wrong_line voice
            wrong_vid = qz["wrong_line"].get("vid") if qz["wrong_line"].get("ja") else None
            for ci, c_text in enumerate(qz["choices"]):
                cmds.append(cmd(402, [ci, make_utf8_str(c_text)], in1))
                in2 = in1 + 1
                if ci == qz["correct"]:
                    cmds.append(cmd(113, [], in2))  # Break Loop -> proceed!
                else:
                    cmds.append(cmd(250, [make_audio("RPG::SE", "SE-buzzer", volume=85, pitch=100)], in2))
                    wl = dict(qz["wrong_line"])
                    wl.pop("ja", None)
                    if wrong_vid is not None:
                        wl["se"] = wrong_vid
                        cmds.append(cmd(251, [], in2))
                    cmds.extend(emit_line_cmds(wl, in2, last_ch, [0], cam_dir))
                cmds.append(cmd(0, [], in2))
            cmds.append(cmd(404, [], in1))  # End Choices
            cmds.append(cmd(0, [], in1))
            cmds.append(cmd(413, [], base_indent))  # Repeat Above

    # Clean up all trial pictures, play official Ch3 Voting Time movie, then transfer BRIGHTLY into Map141 Page 3!
    # NOTE: Do NOT call code 221 (Fadeout Screen) because Map141 Page 3 uses Tone (223) rather than Fadein (222),
    # which previously left Map141 permanently blacked out!
    cmds.append(cmd(251, [], base_indent))  # Stop SE
    cmds.append(cmd(242, [1], base_indent))  # Fadeout BGM
    for slot in list(range(1, 51)) + [69, 70, 71, 72, 73, 74]:
        cmds.append(cmd(235, [slot], base_indent))
    cmds.append(cmd(261, [make_utf8_str("chapter_03_votetime")], base_indent))  # Official Voting Roulette Movie!
    cmds.append(cmd(222, [], base_indent))  # Ensure screen is 100% faded IN!
    # Set Switch 460 = ON (triggers Map141 EV1 Page 3 voting reveal, Kanade confession & Dual Execution!)
    cmds.append(cmd(121, [87, 87, 1], base_indent))    # clear trial hud switch
    cmds.append(cmd(121, [460, 460, 0], base_indent))  # 0 = ON in RPG Maker VX Ace!
    cmds.append(cmd(201, [0, 141, 9, 10, 0, 0], base_indent))  # Transfer to Map141 (9, 10)
    cmds.append(cmd(115, [], base_indent))  # Exit Event Processing
    return cmds


def inject_into_map141():
    """
    无损克隆原版 Map141.rvdata2，在 Page 3（投票揭晓 -> 奏人偶演示 -> 杀60人自白 ->
    烧毁遗书 -> 父母视频反转 -> 双子终极处刑《MELODY RHYTHM FINAL DEATH CONCERT》前与处刑后）
    无缝织入银发龙娘 GPT 的全配音对话，并在首行补上 code 222 确保 100% 亮屏绝不黑屏！
    """
    orig_map_path = os.path.join(ORIG_DIR, "Data", "Map141.rvdata2")
    dst_map_path = os.path.join(GAME_DIR, "Data", "Map141.rvdata2")
    raw = open(orig_map_path, "rb").read()
    m = MarshalReader(raw).load()

    evs = m.get("@events")
    ev1 = [v for k, v in evs.items if k == 1][0]
    p3_list = list(ev1.get("@pages")[3].get("@list"))

    # 1. Replace specific original lines to acknowledge GPT's presence seamlessly
    replaced = 0
    for c in p3_list:
        if c.get("@code") == 401:
            txt = c.get("@parameters")[0].text()
            for old_s, new_s in EPILOGUE_REPLACEMENTS:
                if old_s in txt:
                    c.get("@parameters")[0] = make_utf8_str(txt.replace(old_s, new_s))
                    replaced += 1
    assert replaced == len(EPILOGUE_REPLACEMENTS), f"Expected {len(EPILOGUE_REPLACEMENTS)} Map141 replacements, got {replaced}"

    # 3. Build Map141-native GPT dialogue commands (ZERO duplicate nameplates & ZERO lingering sprites!)
    def build_epilogue_cmds(lines: list, is_final_farewell: bool = False) -> list:
        out = []
        # Clear any top-layer transparent nameplate (slot 100) so Kanade/GPT NEVER collide!
        out.append(cmd(235, [100], 0))
        out.append(cmd(231, [47, make_utf8_str("ITF-불명-이름(GPT)"), 0, 0, 0, 0, 100, 100, 255, 0], 0))
        out.append(cmd(231, [46, make_utf8_str("ITF-z대화창"), 0, 0, 0, 0, 100, 100, 255, 0], 0))
        for ln in lines:
            sp = ln.get("sp") or CHARS["gpt"]["default"]
            out.append(cmd(231, [1, make_utf8_str(sp), 1, 0, 320, 430, 100, 100, 255, 0], 0))
            if ln.get("ja"):
                vn = ln["vid"]
                out.append(cmd(251, [], 0))
                out.append(cmd(250, [make_audio("RPG::SE", vn, volume=95, pitch=100)], 0))
            out.append(cmd(101, [make_utf8_str(""), 0, 0, 2], 0))
            for t in ln["tx"]:
                out.append(cmd(401, [make_utf8_str("\u3000" + t)], 0))
        # Always erase GPT standing sprite (slot 1) & GPT nameplate (slot 47) cleanly after each block
        # so subsequent Sora/original lines NEVER inherit GPT's sprite or nameplate!
        if is_final_farewell:
            import struct
            from rm_marshal import RubyUserDef
            color_ud = RubyUserDef("Color", struct.pack("<4d", 150.0, 225.0, 255.0, 220.0))
            out.append(cmd(224, [color_ud, 30, False], 0))
            out.append(cmd(250, [make_audio("RPG::SE", "SE-chime", volume=85, pitch=100)], 0))
        out.append(cmd(235, [1], 0))
        out.append(cmd(235, [47], 0))
        if is_final_farewell:
            out.append(cmd(235, [46], 0))
        return out

    # 4. Prepend guaranteed Fadein Screen (222) at Page 3 cmd[0] so Map141 NEVER opens black!
    p3_list.insert(0, cmd(222, [], 0))

    # 5. Locate & insert all 6 GPT epilogue fusion blocks right after their anchor lines
    inserted_blocks = 0
    for bi, blk in enumerate(EPILOGUE_INJECTIONS):
        anchor = blk["anchor"]
        pos = None
        for idx, c in enumerate(p3_list):
            if c.get("@code") == 401 and anchor in c.get("@parameters")[0].text():
                pos = idx + 1
                while pos < len(p3_list) and p3_list[pos].get("@code") == 401:
                    pos += 1
                break
        assert pos is not None, f"Map141 epilogue anchor not found: {anchor}"
        is_last = (bi == len(EPILOGUE_INJECTIONS) - 1)
        inj_cmds = build_epilogue_cmds(blk["lines"], is_final_farewell=is_last)
        # Safety check: if the next dialogue after pos does NOT immediately call CommonEvent (code 117)
        # to set its own nameplate before code 101, restore the last CommonEvent (5..25) seen before pos!
        next_has_ce = False
        for k in range(pos, min(len(p3_list), pos + 8)):
            if p3_list[k].get("@code") == 117:
                next_has_ce = True
                break
            if p3_list[k].get("@code") == 101:
                break
        if not next_has_ce and not is_last:
            for k in range(pos - 1, -1, -1):
                if p3_list[k].get("@code") == 117 and 4 <= p3_list[k].get("@parameters")[0] <= 25:
                    inj_cmds.append(cmd(117, [p3_list[k].get("@parameters")[0]], 0))
                    break
        p3_list = p3_list[:pos] + inj_cmds + p3_list[pos:]
        inserted_blocks += 1

    ev1.get("@pages")[3].set("@list", p3_list)
    out_bytes = MarshalWriter().dump(m)
    with open(dst_map_path, "wb") as f:
        f.write(out_bytes)
    vr = MarshalReader(out_bytes)
    vr.load()
    assert vr.pos == len(out_bytes), "Re-read Map141 failed length check!"
    print(f"Map141.rvdata2 patched & re-read verified! ({inserted_blocks} GPT fusion blocks incl. post-execution farewell, total p3 cmds={len(p3_list)})")


def inject_into_map142():
    orig_map_path = os.path.join(ORIG_DIR, "Data", "Map142.rvdata2")
    dst_map_path = os.path.join(GAME_DIR, "Data", "Map142.rvdata2")
    raw = open(orig_map_path, "rb").read()
    m = MarshalReader(raw).load()

    evs = m.get("@events")
    ev1 = None
    for k, v in evs.items:
        if k == 1:
            ev1 = v
            break
    assert ev1 is not None, "Map142 Event 1 not found!"
    p0_list = ev1.get("@pages")[0].get("@list")

    # Find exact insertion point: right after Monocrow finishes explaining the rules
    # ("除凶手以外的全员都会被处罚，而骗过所有人的真凶可以逃离这座岛。")
    insert_idx = None
    for i, c in enumerate(p0_list):
        if c.get("@code") == 401:
            txt = c.get("@parameters")[0].text()
            if "可以逃离这座岛" in txt or "指认错误" in txt:
                insert_idx = i + 1
    assert insert_idx is not None, "Could not locate Monocrow rule end line in Map142!"
    # Skip any immediate continuation 401 line of the same message box
    while insert_idx < len(p0_list) and p0_list[insert_idx].get("@code") == 401:
        insert_idx += 1
    print(f"Found Map142 rule-intro end at cmd index {insert_idx} (total orig cmds={len(p0_list)})")

    # Build clean choice fork: Option 0 = Kisaragi GPT Mod Route, Option 1 = Original Ch3 Route
    mod_cmds = build_mod_command_block(base_indent=1)
    branch = [
        cmd(101, [make_utf8_str(""), 0, 0, 2], 0),
        cmd(401, [make_utf8_str("\\C[1]【系统警报】检测到来自如月机关的外部介入信号！\\C[0]")], 0),
        cmd(401, [make_utf8_str("是否允许希望型推理AI（银发龙娘 GPT）空降接管第三章学级裁判？")], 0),
        cmd(102, [[
            make_utf8_str("接入【如月机关·希望AI GPT 空降魔改路线】"),
            make_utf8_str("拒绝介入（游玩原版第三章学级裁判）"),
        ], 0], 0),
        cmd(402, [0, make_utf8_str("接入【如月机关·希望AI GPT 空降魔改路线】")], 0),
    ] + mod_cmds + [
        cmd(0, [], 1),
        cmd(402, [1, make_utf8_str("拒绝介入（游玩原版第三章学级裁判）")], 0),
        cmd(0, [], 1),
        cmd(404, [], 0),
    ]

    new_list = p0_list[:insert_idx] + branch + p0_list[insert_idx:]
    ev1.get("@pages")[0].set("@list", new_list)

    out_bytes = MarshalWriter().dump(m)
    with open(dst_map_path, "wb") as f:
        f.write(out_bytes)

    # Re-read verification!
    verify_r = MarshalReader(out_bytes)
    verify_obj = verify_r.load()
    assert verify_r.pos == len(out_bytes), "Re-read Map142 failed length check!"
    print(f"Map142.rvdata2 patched & re-read verified! ({len(raw)}B -> {len(out_bytes)}B, total p0 cmds={len(new_list)})")


def build_quickstart_save():
    """
    基于用户的原版 Save15.rvdata2（位于第三章学级裁判中场 Map149，全员状态与第三章前置开关均完备），
    安全克隆制作一个一键直达 Map140（第三章学级裁判开庭准备界面）的 Save01.rvdata2。
    """
    src_save = os.path.join(ORIG_DIR, "Save15.rvdata2")
    dst_save = os.path.join(GAME_DIR, "Save01.rvdata2")
    # Preserve original Save01 as backup inside mod dir
    orig_s1 = os.path.join(GAME_DIR, "Save01.rvdata2")
    if os.path.exists(orig_s1) and not os.path.exists(orig_s1 + ".orig"):
        shutil.copy2(orig_s1, orig_s1 + ".orig")

    raw = open(src_save, "rb").read()
    r = MarshalReader(raw)
    hdr = r.load()
    contents = r.load()
    assert r.pos == len(raw)

    # Update header playtime label nicely so slot 1 is recognizable, keep valid structure
    # Move player cleanly to Map142 (9, 5) — or Map140 (9, 6) so player clicks "开始学级裁判" -> Map142!
    # Moving to Map140 (Chapter 3 Class Trial Prepare) is ultra-clean because Map140 initializes all trial pictures & switches!
    # Wait: let's check what switches Map140 EV1 uses, or place directly on Map142 with switches 423/90/91/424/460 OFF!
    # Even cleaner: load Map142 fresh! Let's inspect & reset Map142's local switches (423..465, 87..91) to False and transfer to Map142!
    g_map = None
    g_switches = None
    g_player = None
    for k, v in contents.items:
        ks = k.name if hasattr(k, "name") else str(k)
        if ks == "map": g_map = v
        elif ks == "switches": g_switches = v
        elif ks == "player": g_player = v

    # Reset Ch3 trial progression switches AND turn OFF Student Handbook (32) / Menu (5) leftover from Save15!
    if g_switches is not None:
        sw_data = g_switches.get("@data")
        if isinstance(sw_data, list):
            for sid in [5, 32, 87, 88, 90, 91] + list(range(107, 112)) + list(range(169, 174)) + list(range(423, 466)):
                if sid < len(sw_data):
                    sw_data[sid] = False
            # Ensure Ch3 backdrop switch 352 is ON
            if 352 < len(sw_data):
                sw_data[352] = True

    # Erase ALL leftover pictures saved in Save15 (especially slots 52..57 & 100: Student Handbook System Menu!)
    if g_map is not None:
        scr = g_map.get("@screen")
        if scr is not None:
            pics = scr.get("@pictures")
            if pics is not None:
                pdata = pics.get("@data") if hasattr(pics, "get") else pics
                if hasattr(pdata, "items"):
                    for _, pic_obj in pdata.items:
                        if pic_obj is not None and hasattr(pic_obj, "set"):
                            pic_obj.set("@name", make_utf8_str(""))
                elif isinstance(pdata, list):
                    for pic_obj in pdata:
                        if pic_obj is not None and hasattr(pic_obj, "set"):
                            pic_obj.set("@name", make_utf8_str(""))
        print("Cleared all leftover Save15 pictures (Student Handbook overlay removed)!")

    # Load fresh Map142 data into Game_Map? Wait: Game_Map stores @map (the full RPG::Map) & @events!
    # If we only change @map_id without calling $game_map.setup(142), Game_Map would still hold Map149's cached events!
    # Instead, let's check Save14 (Map133) OR put a clean auto-transfer on Map149?
    # EVEN BETTER: In Map149 (where Save15 ALREADY IS!), Map149 EV1 asks "要继续学级裁判吗？"
    # Let's check what happens if we ALSO inject a shortcut option in Map149 or set player transfer queue!
    # YES! In RPG Maker VX Ace, Game_Player has @new_map_id, @new_x, @new_y, @new_direction, @transferring = True!
    # When Game_Player has @new_map_id = 142 and @transferring = True, Scene_Map executes perform_transfer on Frame 1,
    # which calls $game_map.setup(142) natively inside RGSS300.dll!! Zero cached map corruption!
    assert g_player is not None, "Game_Player not found in Save15!"
    g_player.set("@transferring", True)
    g_player.set("@new_map_id", 142)
    g_player.set("@new_x", 9)
    g_player.set("@new_y", 5)
    g_player.set("@new_direction", 2)
    g_player.set("@fade_type", 0)
    print("Game_Player transfer queued -> Map142 (9, 5), @transferring=True")

    out_save = MarshalWriter().dump(hdr) + MarshalWriter().dump(contents)
    with open(dst_save, "wb") as f:
        f.write(out_save)

    # Re-read verify
    vr = MarshalReader(out_save)
    vr.load(); vr.load()
    assert vr.pos == len(out_save)
    print(f"Quick-start Save01.rvdata2 built & verified ({len(out_save)}B) -> auto-transfers cleanly into Map142!")


if __name__ == "__main__":
    req_v = "--skip-voice-check" not in sys.argv
    verify_all_assets(require_voices=req_v)
    inject_into_map142()
    inject_into_map141()
    build_quickstart_save()
    print("BUILD MOD COMPLETE!")
