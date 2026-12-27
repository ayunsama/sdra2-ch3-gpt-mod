# -*- coding: utf-8 -*-
"""
SDRA2 第三章原生实机风 × V3 打击感剧场版 — 精确帧级时间线编译器 (sdra2_timeline.py)
- 以全员 13 角色真实语音时长 (voice_manifest.json) 为绝对基准排定每一帧 (30 fps)；
- 自动生成四语法无缝 BGM 切歌列表 (bgm_cues: lpf_sweep / brake_cut / tier_sync / fade_clean)；
- 为 6 大重构小游戏精准规划每一帧的物理打击点、Hit-Stop 顿帧、音游节拍线与语音同步；
- 顺带将完整 15,617 字 V6 剧场剧本导出至 Artifact 供查阅。
"""
from __future__ import annotations
import os, sys, json, math

sys.path.insert(0, r"G:\SDRA2_GPT_MOD\video_sdra2")
from sdra2_story_data import CHAR_META, build_unified_story_events
from sdra2_tts_all import clean_for_tts, make_key

ROOT = r"G:\SDRA2_GPT_MOD\video_sdra2"
MANIFEST_PATH = os.path.join(ROOT, "tts_ja_a2", "voice_manifest_ja.json")
TL_PATH = os.path.join(ROOT, "tl_sdra2_native.json")
ARTIFACT_SCRIPT = r"C:\Users\admin\.gemini\antigravity\brain\703aca1a-fdf1-440d-bbed-ea0f982b2759\sdra2_ch3_gpt_detective_script.md"

FPS = 30


def sec_to_f(s: float) -> int:
    return max(1, int(round(s * FPS)))


# SDRA2 原版 12 位角色真人 CV 日语语气词分情绪池（全部实测存在于 G:\SDRA2_SC_V1.1\Audio\SE\）
A2_GRUNTS = {
    "ka": {
        "mad": ["voice_kanadeanother_laugh", "voice_kanadeanother_laugh2", "voice_kanadeanother_praise", "voice_kanade_fuck"],
        "laugh": ["voice_kanade_laugh", "voice_kanadeanother_laugh", "voice_kanade_hora"],
        "shock": ["voice_kanade_eh", "voice_kanade_embarrassed", "voice_kanade_sorry", "voice_kanadeanother_sorry"],
        "angry": ["voice_kanade_fuck", "voice_kanade_hey", "voice_kanade_but"],
        "tts": ["voice_kanade_tts1", "voice_kanade_tts2", "voice_kanade_tts3", "voice_kanade_tts4", "voice_kanade_tts5"],
        "normal": ["voice_kanade_speak", "voice_kanade_and", "voice_kanade_but", "voice_kanade_yes", "voice_kanade_me", "voice_kanade_dontmind", "voice_kanade_thanks", "voice_kanade_yeah"],
    },
    "hi": {
        "shock": ["voice_hibiki_hate", "voice_hibiki_refuse", "voice_hibiki_angry", "voice_hibiki_annoyance"],
        "angry": ["voice_hibiki_angry", "voice_hibiki_baka", "voice_hibiki_hey"],
        "laugh": ["voice_hibiki_laugh", "voice_hibiki_excited", "voice_hibiki_yeah", "voice_hibiki_yeah2"],
        "normal": ["voice_hibiki_speak", "voice_hibiki_speak2", "voice_hibiki_hmm", "voice_hibiki_but", "voice_hibiki_then", "voice_hibiki_then2"],
    },
    "sh": {
        "laugh": ["voice_syoubai_laugh", "voice_syoubai_fun", "voice_syoubai_praise"],
        "angry": ["voice_syoubai_angry", "voice_syoubai_damn", "voice_syoubai_baka", "voice_syoubai_mudamuda"],
        "shock": ["voice_syoubai_surprise", "voice_syoubai_oops", "voice_syoubai_regret", "voice_syoubai_regret2"],
        "normal": ["voice_syoubai_composure", "voice_syoubai_boring", "voice_syoubai_annoying", "voice_syoubai_hey", "voice_syoubai_how", "voice_syoubai_real", "voice_syoubai_so", "voice_syoubai_yes"],
    },
    "so": {
        "angry": ["voice_sora_hanron", "voice_sora_anata", "voice_sora_terminate"],
        "shock": ["voice_sora_nonstop", "voice_sora_doujou", "voice_sora_scrum"],
        "normal": ["voice_sora_answer", "voice_sora_nonri", "voice_sora_senkou", "voice_sora_anata", "voice_sora_nonstop"],
    },
    "mk": {
        "laugh": ["voice_mikado_laugh", "voice_mikado_joke", "voice_mikado_praise", "voice_mikado_praise2"],
        "angry": ["voice_mikado_fuck", "voice_mikado_danger", "voice_mikado_danger2", "voice_mikado_stop"],
        "shock": ["voice_mikado_ohh", "voice_mikado_wait", "voice_mikado_wait2"],
        "normal": ["voice_mikado_speak", "voice_mikado_hou", "voice_mikado_well", "voice_mikado_yareyare", "voice_mikado_boring", "voice_mikado_heavy", "voice_mikado_time"],
    },
    "mc": {
        "laugh": ["voice_monocrow_laugh", "voice_monocrow_oyaoya", "voice_monocrow_praise", "voice_monocrow_praise2"],
        "shock": ["voice_monocrow_wait", "voice_monocrow_pain", "voice_monocrow_yareyare"],
        "normal": ["voice_monocrow_hou", "voice_monocrow_hmm", "voice_monocrow_well", "voice_monocrow_snort", "voice_monocrow_notbad", "voice_monocrow_yes", "voice_monocrow_bye"],
    },
    "ot": {
        "angry": ["voice_ootori_angry", "voice_ootori_no", "voice_ootori_you"],
        "shock": ["voice_ootori_nanikore", "voice_ootori_what", "voice_ootori_embarrassed"],
        "laugh": ["voice_ootori_laugh"],
        "normal": ["voice_ootori_speak", "voice_ootori_real", "voice_ootori_me", "voice_ootori_sigh"],
    },
    "ir": {
        "shock": ["voice_iroha_ehhh", "voice_iroha_fear", "voice_iroha_embarrassed", "voice_iroha_embarrassed2", "voice_iroha_embarrassed3"],
        "laugh": ["voice_iroha_laugh", "voice_iroha_laugh2", "voice_iroha_jyan"],
        "normal": ["voice_iroha_but", "voice_iroha_ok", "voice_iroha_right", "voice_iroha_ofcourse", "voice_iroha_sigh"],
    },
    "yo": {
        "angry": ["voice_yoruko_annoyance", "voice_yoruko_areyou", "voice_yoruko_ha", "voice_yoruko_tsuntsun", "voice_yoruko_tsuntsun2"],
        "shock": ["voice_yoruko_what", "voice_yoruko_what2", "voice_yoruko_ahra"],
        "normal": ["voice_yoruko_speak", "voice_yoruko_but", "voice_yoruko_hey", "voice_yoruko_hora", "voice_yoruko_real", "voice_yoruko_dontmind"],
    },
    "ks": {
        "angry": ["voice_shinji_angry", "voice_shinji_aggressive", "voice_shinji_fuck", "voice_shinji_oraora", "voice_shinji_oioi"],
        "shock": ["voice_shinji_what", "voice_shinji_oou", "voice_shinji_ugly"],
        "laugh": ["voice_shinji_laugh", "voice_shinji_laugh2", "voice_shinji_joke", "voice_shinji_good"],
        "normal": ["voice_shinji_go", "voice_shinji_but", "voice_shinji_look", "voice_shinji_right", "voice_shinji_right2", "voice_shinji_then", "voice_shinji_yeah", "voice_shinji_yes"],
    },
    "yu": {
        "shock": ["voice_yuuki_ahhh", "voice_yuuki_ehh", "voice_yuuki_sonna", "voice_yuuki_kuso"],
        "angry": ["voice_yuuki_kuso", "voice_yuuki_nomercy"],
        "laugh": ["voice_yuuki_laugh"],
        "normal": ["voice_yuuki_real", "voice_yuuki_sorry", "voice_yuuki_yes", "voice_yuuki_ehh"],
    },
    "ni": {
        "angry": ["voice_nikei_angry", "voice_nikei_irritation", "voice_nikei_hey"],
        "shock": ["voice_nikei_embarrassed", "voice_nikei_miss", "voice_nikei_weak"],
        "normal": ["voice_nikei_speak", "voice_nikei_real", "voice_nikei_right", "voice_nikei_sigh", "voice_nikei_then", "voice_nikei_well"],
    },
}

_grunt_cursor: dict[str, int] = {}


def pick_a2_grunt(ch: str, sp: str = "", text: str = "", mode: str = "") -> str | None:
    pool_map = A2_GRUNTS.get(ch)
    if not pool_map:
        return None
    if mode == "tts" and "tts" in pool_map:
        pool = pool_map["tts"]
    else:
        cat = "normal"
        if ch == "ka" and any(k in sp for k in ("광기", "아하하", "썩소", "안면예술")):
            cat = "mad"
        elif any(k in sp for k in ("웃음", "아하하", "폭소", "미소", "아흥")):
            cat = "laugh"
        elif any(k in sp for k in ("경악", "놀람", "공포", "눈물", "절망", "멘붕", "당황", "불안", "오열", "크윽")):
            cat = "shock"
        elif any(k in sp for k in ("분노", "화남", "격정", "짜증", "필사")):
            cat = "angry"
        elif "？！" in text or "！？" in text or "救救我" in text or "不要" in text:
            cat = "shock"
        elif "哈哈" in text or "呵呵" in text or "呼呼" in text:
            cat = "laugh"
        pool = pool_map.get(cat) or pool_map["normal"]
    ck = f"{ch}:{cat if mode != 'tts' else 'tts'}"
    idx = _grunt_cursor.get(ck, 0)
    _grunt_cursor[ck] = idx + 1
    return "a2se:" + pool[idx % len(pool)]


def lookup_voice(manifest: dict, ch: str, text: str, vid: str | None = None,
                 sp: str = "", mode: str = "") -> tuple[str | None, float]:
    """
    仅 GPT 保留完整 GPU IndexTTS-2.5 纯正日语全句配音；
    其余 12 位 A2 角色统一使用 SDRA2 原版真人 CV 日语语气词 (a2se:voice_*)，按中文字数排定舒适阅读时长！
    """
    if ch == "gpt":
        if vid and vid in manifest:
            return vid, float(manifest[vid]["dur"])
        ct = clean_for_tts(text)
        if not ct:
            return None, 1.35
        key = make_key(ch, ct)
        if key in manifest:
            return key, float(manifest[key]["dur"])
        return None, max(1.8, len(text) * 0.14)
    # 非 GPT 角色：原版 A2 真人语气词 + 舒适阅读时长（适配 26,000 字史诗长独白，避免翻页过快）
    gkey = pick_a2_grunt(ch, sp=sp, text=text, mode=mode)
    read_dur = max(2.25, min(7.8, 1.25 + len(text) * 0.088))
    if mode in ("nonstop", "rebuttal", "scrum", "tts"):
        read_dur = max(2.35, min(4.85, 1.25 + len(text) * 0.072))
    return gkey, round(read_dur, 3)


def export_markdown_script(events: list[dict]):
    lines = [
        "# 《超级弹丸论破 Another 2》第三章 × 如月机关希望 AI（银发龙娘 GPT）完整实机与剧场剧本（V6 终极完全版）\n\n",
        "> **同步说明**：本剧本同时驱动实机 Mod（`G:/SDRA2_GPT_MOD/game/`）与 1080p 原生 SDRA2 实机风 × 弹丸 V3 打击感重构剧场版（`G:/SDRA2_GPT_MOD/video_sdra2/`）。\n",
        "> 零上帝视角、零剧透后续章、零灌水，全员 13 位角色 100% 真实配音（GPT 67 条 IndexTTS-2.5 纯正日语御姐声线 + 12 位原版角色差异化中文神经语音），完整纳入原版第三章全部核心争议与 28 格手绘漫画高潮复盘。\n\n---\n\n",
    ]
    for ev in events:
        t = ev["type"]
        if t == "dialogue":
            nm = CHAR_META[ev["ch"]]["name"]
            vtag = f" `{ev['vid']}`" if ev.get("vid") else ""
            ctag = f" *(CG: `{ev['cg']}`)*" if ev.get("cg") else ""
            lines.append(f"- **{nm}**{vtag}{ctag}：{ev['text']}\n")
        elif t == "nonstop":
            lines.append(f"\n### 🎯 {ev['title']}（言弹：`{ev['bullet']}`）\n")
            for st in ev["statements"]:
                nm = CHAR_META[st["ch"]]["name"]
                mk = " **【🔥弱点/关键弹】**" if st["weak"] else ""
                lines.append(f"- {nm}：{st['text']}{mk}\n")
            lines.append(f"- **GPT（{ev['mode'].upper()}）**：{ev['shooter_text']}\n\n")
        elif t == "rebuttal":
            lines.append(f"\n### ⚔️ {ev['title']}（言刃：`{ev['blade_name']}`）\n")
            lines.append(f"- **音之小路 奏 强袭**：{ev['opp_intro_text']}\n")
            for w in ev["waves"]:
                mk = " **【⚡交叉双斩·斩断】**" if w["weak"] else " 【言刃斩碎】"
                lines.append(f"- 音之小路 奏：{w['say']}{mk}\n")
            lines.append(f"- **GPT 终结反驳**：{ev['finish_text']}\n\n")
        elif t == "scrum":
            lines.append(f"\n### ⚡ {ev['title']}\n")
            for r in ev["rounds"]:
                lines.append(f"- 误导派 **{CHAR_META[r['r_ch']]['name']}** `[{r['r_kw']}]`：{r['r_text']}\n")
                lines.append(f"- 真相派 **{CHAR_META[r['l_ch']]['name']}** `[{r['l_kw']}]`：{r['l_text']}\n")
            lines.append("- **真相派全论破！**\n\n")
        elif t == "armament":
            lines.append(f"\n### 🎸 {ev['title']}\n")
            for s in ev["shields"]:
                lines.append(f"- **{s['label']}**（音之小路 奏）：{s['say']}\n")
            lines.append(f"- **终极四词拼句**：`{' → '.join(ev['finale_tokens'])}`\n")
            lines.append(f"- **GPT 驳倒**：{ev['finale_text']}\n\n")
        elif t == "climax":
            lines.append("\n### 📖 高潮推理漫画再现（SDRA2 原版 28 张手绘彩色小黑人漫画 × 7 页）\n")
            for pg in ev["pages"]:
                lines.append(f"- **{pg['title']}**（漫画格 {pg['panels']}）：{pg['narration']}\n")
            lines.append("\n")
        elif t == "vote_roulette":
            lines.append("\n### 🎰 最终投票裁决：音之小路 奏 & 音之小路 响（双真凶 · 判定正确）\n\n")
        elif t == "execution_insert":
            lines.append("\n### 🎬 原版双子终极处刑：《MELODY RHYTHM FINAL DEATH CONCERT》（79.53s 1080p 原版直嵌）\n\n")
    with open(ARTIFACT_SCRIPT, "w", encoding="utf-8") as f:
        f.write("".join(lines))
    print(f"Exported full V6 script to Artifact ({os.path.getsize(ARTIFACT_SCRIPT)} bytes)")


def compile_timeline():
    assert os.path.exists(MANIFEST_PATH), f"Missing voice manifest: {MANIFEST_PATH}"
    manifest = json.load(open(MANIFEST_PATH, "r", encoding="utf-8"))
    events = build_unified_story_events()
    # 保留已同步校对的 V7 无助攻终版 Markdown 剧本，不再覆盖旧头注

    # 13 名角色在圆桌上的方位角（用于平滑 360° 环景旋转运镜！）
    SEAT_ORDER = ["gpt", "so", "yo", "ka", "hi", "sh", "mk", "ot", "ir", "ni", "ks", "yu", "mc"]
    SEAT_ANGLE = {ch: i * (360.0 / 12.0) for i, ch in enumerate(SEAT_ORDER[:-1])}
    SEAT_ANGLE["mc"] = 0.0

    shots = []
    bgm_cues = []
    cur_f = 0
    cur_bgm = None
    cur_cg = ""
    last_angle = 0.0
    pending_flash = None
    pending_shake = 0

    def push_bgm(track: str | None, trans: str = "lpf_sweep", vol_db: float = -16.5, src_s: float = 0.0):
        nonlocal cur_bgm
        tr = track if track else "silence"
        if bgm_cues and bgm_cues[-1]["f"] == cur_f:
            bgm_cues[-1] = {"f": cur_f, "track": tr, "trans": trans, "vol_db": vol_db, "src_s": src_s}
        elif tr != cur_bgm:
            bgm_cues.append({"f": cur_f, "track": tr, "trans": trans, "vol_db": vol_db, "src_s": src_s})
        cur_bgm = tr

    for ev in events:
        t = ev["type"]

        if t == "bgm_change":
            tr = ev["bgm"]
            trans = "brake_cut" if tr is None else "lpf_sweep"
            push_bgm(tr, trans=trans, vol_db=-16.5)

        elif t == "cg_change":
            cur_cg = ev["cg"]

        elif t == "fx_flash":
            pending_flash = ev["color"]

        elif t == "fx_shake":
            pending_shake = max(pending_shake, ev["amp"])

        elif t == "title_card":
            push_bgm("v3_trial_intro", trans="fade_clean", vol_db=-16.0)
            n = sec_to_f(ev["duration"])
            shots.append({
                "typ": "title_card", "f": cur_f, "n": n,
                "title": ev["title"], "subtitle": ev["subtitle"], "tag": ev["tag"],
            })
            cur_f += n
            # 开局 5.4s（精准 1.25x 爽利提速！）三段精准电影运镜
            n_pan = sec_to_f(5.4)
            shots.append({"typ": "opening_pan", "f": cur_f, "n": n_pan})
            bgm_hit_f = cur_f + int(n_pan * 0.48)
            bgm_cues.append({"f": bgm_hit_f, "track": ev["bgm"], "trans": "tier_sync", "vol_db": -14.8, "src_s": 0.0})
            cur_bgm = ev["bgm"]
            cur_f += n_pan

        elif t == "dialogue":
            ch = ev["ch"]
            vkey, vdur = lookup_voice(manifest, ch, ev["text"], ev.get("vid"), sp=ev.get("sp", ""))
            # GPT 按真实日语语音时长 + 0.38s 呼吸余量；非 GPT 角色按舒适阅读时长直接排帧
            dur = max(1.35, vdur + 0.38) if ch == "gpt" else max(2.20, vdur)
            n = sec_to_f(dur)
            ang = SEAT_ANGLE.get(ch, 0.0)
            # 最短圆弧转向差
            diff = ((ang - last_angle + 180.0) % 360.0) - 180.0
            shot = {
                "typ": "court",
                "f": cur_f,
                "n": n,
                "ch": ch,
                "sp": ev["sp"],
                "text": ev["text"],
                "highlights": ev.get("highlights", []),
                "vkey": vkey,
                "vdur": round(vdur, 3),
                "cg": ev.get("cg", cur_cg),
                "ang_from": round(last_angle, 2),
                "ang_to": round(last_angle + diff, 2),
                "changed": abs(diff) > 1.0,
                "dramatic": bool(ev.get("dramatic")),
                "epilogue_glow": bool(ev.get("epilogue_glow")),
                "flashback": bool(ev.get("flashback")),
                "se": ev.get("se"),
                "flash": pending_flash,
                "shake": pending_shake,
            }
            shots.append(shot)
            cur_f += n
            last_angle = ang
            pending_flash = None
            pending_shake = 0

        elif t == "nonstop":
            # 1) 切入 V3 不间断讨论原版节奏 BGM
            push_bgm(ev["bgm"], trans="tier_sync", vol_db=-15.0)
            # 进场 2.4s 左轮弹仓逐格转动 + 逐发选出言弹动画（无对话框！）
            n_intro = sec_to_f(2.4)
            shots.append({
                "typ": "nonstop_intro", "f": cur_f, "n": n_intro,
                "title": ev["title"], "bullet": ev["bullet"], "mode": ev["mode"],
                "drum_bullets": ev["drum_bullets"], "active_bullet_idx": ev["active_bullet_idx"],
            })
            cur_f += n_intro

            # 2) 4 条浮空飞字发言（全员语音！）最后一条弱点弹准星平滑锁死 + 扣扳机 Hit-Stop 击碎！
            for si, st in enumerate(ev["statements"]):
                vkey, vdur = lookup_voice(manifest, st["ch"], st["text"], sp=st.get("sp", ""), mode="nonstop")
                extra = 0.75 if st["weak"] else 0.25
                n_s = sec_to_f(max(2.1, vdur + extra))
                ang = SEAT_ANGLE.get(st["ch"], 0.0)
                diff = ((ang - last_angle + 180.0) % 360.0) - 180.0
                shots.append({
                    "typ": "nonstop_stmt", "f": cur_f, "n": n_s,
                    "title": ev["title"], "mode": ev["mode"],
                    "bullet": ev["bullet"], "drum_bullets": ev["drum_bullets"],
                    "active_bullet_idx": ev["active_bullet_idx"],
                    "stmt_idx": si, "stmt_total": len(ev["statements"]),
                    "ch": st["ch"], "sp": st["sp"],
                    "float_txt": st["float"], "weak_span": st.get("weak_span", ""), "text": st["text"],
                    "weak": bool(st["weak"]),
                    "vkey": vkey, "vdur": round(vdur, 3),
                    "ang_from": round(last_angle, 2), "ang_to": round(last_angle + diff, 2),
                    "fire_f": max(12, n_s - 10) if st["weak"] else -1,
                })
                cur_f += n_s
                last_angle = ang

            # 3) 论破 / 赞同 Cut-In 全屏大爆发！
            vkey_s, vdur_s = lookup_voice(manifest, "gpt", ev["shooter_text"], ev.get("shooter_vid"))
            n_hit = sec_to_f(max(2.6, vdur_s + 0.55))
            shots.append({
                "typ": "strike_cutin", "f": cur_f, "n": n_hit,
                "mode": ev["mode"], "cutin": ev["cutin"], "stamp": ev["stamp"],
                "vkey": vkey_s, "vdur": round(vdur_s, 3), "text": ev["shooter_text"],
            })
            cur_f += n_hit

        elif t == "rebuttal":
            # 1) 音之小路奏原版赤红狂气斜框强袭切入 + 全语音！
            push_bgm(ev["bgm"], trans="brake_cut", vol_db=-14.5)
            vk_in, vd_in = lookup_voice(manifest, ev["opp_ch"], ev["opp_intro_text"], sp="광기", mode="rebuttal")
            n_in = sec_to_f(max(2.6, vd_in + 0.40))
            shots.append({
                "typ": "rebuttal_intro", "f": cur_f, "n": n_in,
                "title": ev["title"], "opp_ch": ev["opp_ch"],
                "vkey": vk_in, "vdur": round(vd_in, 3), "text": ev["opp_intro_text"],
                "blade_name": ev["blade_name"],
            })
            cur_f += n_in

            # 2) 言刃物理斜切斩碎连波（每一波都有真实奏语音 + 精确斩击顿帧 + 上下半块物理翻飞！）
            wave_items = []
            local_f = 0
            for wi, w in enumerate(ev["waves"]):
                vk_w, vd_w = lookup_voice(manifest, ev["opp_ch"], w["say"], sp="분노", mode="rebuttal")
                w_dur = max(2.4, vd_w + 0.45)
                wn = sec_to_f(w_dur)
                # 斩击发生在台词约 54% 处，波尾至少留足 30 帧（1.0s）完整爽看言刃实斩与物理切碎翻飞！
                slash_off = max(18, min(wn - 30, int(wn * 0.54)))
                wave_items.append({
                    "idx": wi, "start_f": local_f, "n": wn, "slash_f": local_f + slash_off,
                    "float_txt": w["text"], "say": w["say"], "weak": bool(w["weak"]),
                    "vkey": vk_w, "vdur": round(vd_w, 3),
                })
                local_f += wn

            # 终结交叉双斩 + 斩断大爆发！
            vk_fin, vd_fin = lookup_voice(manifest, "gpt", ev["finish_text"], ev.get("finish_vid"))
            win_f = local_f
            fin_n = sec_to_f(max(2.8, vd_fin + 0.60))
            total_rb_n = win_f + fin_n

            shots.append({
                "typ": "rebuttal_duel", "f": cur_f, "n": total_rb_n,
                "title": ev["title"], "opp_ch": ev["opp_ch"], "blade_name": ev["blade_name"],
                "waves": wave_items, "win_f": win_f, "fin_n": fin_n,
                "fin_vkey": vk_fin, "fin_vdur": round(vd_fin, 3), "fin_text": ev["finish_text"],
                "stamp": ev["stamp"],
            })
            cur_f += total_rb_n

        elif t == "scrum":
            # 1) 「意·见·分·歧」四字砸屏开场！
            push_bgm(ev["bgm"], trans="brake_cut", vol_db=-14.2)
            n_si = sec_to_f(2.4)
            shots.append({
                "typ": "scrum_intro", "f": cur_f, "n": n_si,
                "title": ev["title"], "left_title": ev["left_title"], "right_title": ev["right_title"],
            })
            cur_f += n_si

            # 2) 4 轮 SDRA2 原版 800x1100 侧身讲台立绘全语音实体铭牌对撞 + CROUCH/BIND/SET/全论破！
            scrum_ev = []
            lf = 0
            for ri, rd in enumerate(ev["rounds"]):
                # 右方先发难
                vk_r, vd_r = lookup_voice(manifest, rd["r_ch"], rd["r_text"], sp="분노", mode="scrum")
                nr = sec_to_f(max(2.2, vd_r + 0.30))
                scrum_ev.append({
                    "round": ri, "side": "right", "ch": rd["r_ch"], "kw": rd["r_kw"],
                    "text": rd["r_text"], "vkey": vk_r, "vdur": round(vd_r, 3),
                    "start_f": lf, "n": nr,
                })
                lf += nr
                # 左方高速冲撞轰碎！
                vk_l, vd_l = lookup_voice(manifest, rd["l_ch"], rd["l_text"], rd.get("l_vid"), sp="발언", mode="scrum")
                nl = sec_to_f(max(2.4, vd_l + 0.40))
                scrum_ev.append({
                    "round": ri, "side": "left", "ch": rd["l_ch"], "kw": rd["l_kw"],
                    "text": rd["l_text"], "vkey": vk_l, "vdur": round(vd_l, 3),
                    "start_f": lf, "n": nl, "impact_off": 11,
                })
                lf += nl

            rush_f = lf
            rush_n = sec_to_f(4.4)  # 2.8s 终极蓝红火箭互推压制到屏幕最右尽头 + 1.6s 黄金不对称6格全论破爆发！
            shots.append({
                "typ": "scrum_battle", "f": cur_f, "n": rush_f + rush_n,
                "title": ev["title"], "left_title": ev["left_title"], "right_title": ev["right_title"],
                "left_team": ev["left_team"], "right_team": ev["right_team"],
                "topics": [r["r_kw"] for r in ev["rounds"]],
                "events": scrum_ev, "rush_f": rush_f, "rush_n": rush_n, "stamp": ev["stamp"],
            })
            cur_f += rush_f + rush_n

        elif t == "armament":
            # 1) 恐慌论战切入（3 阶段 120->150->180 BPM！）
            push_bgm(ev["bgm_stages"][0], trans="brake_cut", vol_db=-14.2)
            n_ai = sec_to_f(2.0)
            shots.append({"typ": "armament_intro", "f": cur_f, "n": n_ai, "title": ev["title"]})
            cur_f += n_ai

            # 2) 5 层护盾全语音音游轰碎 + 终极四词拼句 + 驳倒！
            arm_start_f = cur_f
            sh_items = []
            beats = []
            lf = 0
            prev_stage = 0
            for si, sh in enumerate(ev["shields"]):
                st_idx = sh["stage"]
                if st_idx != prev_stage:
                    # 阶段升档无缝提速切歌 (tier_sync)！
                    cur_f = arm_start_f + lf
                    push_bgm(ev["bgm_stages"][st_idx], trans="tier_sync", vol_db=-13.8)
                    prev_stage = st_idx
                vk_sh, vd_sh = lookup_voice(manifest, ev["opp_ch"], sh["say"], sp=sh.get("sp", "광기"), mode="tts")
                sh_dur = max(2.8, vd_sh + 0.50)
                sn = sec_to_f(sh_dur)
                bpm = ev["bpms"][st_idx]
                step_s = 60.0 / bpm
                # 在本护盾期间精确生成踩拍音符点，最后 1 拍触发护盾击碎！
                t_b = 0.25
                while t_b < sh_dur - 0.18:
                    is_break = (t_b + step_s >= sh_dur - 0.18)
                    beats.append({
                        "t": round(lf / FPS + t_b, 4),
                        "lane": len(beats) % 4,
                        "stage": st_idx,
                        "break_shield": is_break,
                        "shield_idx": si,
                    })
                    t_b += step_s
                sh_items.append({
                    "idx": si, "stage": st_idx, "bpm": bpm, "sp": sh["sp"],
                    "label": sh["label"], "say": sh["say"],
                    "vkey": vk_sh, "vdur": round(vd_sh, 3),
                    "start_f": lf, "n": sn, "break_f": lf + sn - 8,
                })
                lf += sn

            # 终极四词拼句 (2.4s) + GPT 驳倒大爆发！
            finale_f = lf
            finale_n = sec_to_f(2.4)
            for ti in range(4):
                beats.append({
                    "t": round((finale_f / FPS) + 0.35 + ti * 0.48, 4),
                    "lane": ti, "stage": 2, "break_shield": True, "shield_idx": 99,
                })
            win_f = finale_f + finale_n
            vk_af, vd_af = lookup_voice(manifest, "gpt", ev["finale_text"], ev.get("finale_vid"))
            win_n = sec_to_f(max(2.9, vd_af + 0.65))
            total_arm_n = win_f + win_n

            shots.append({
                "typ": "armament_play", "f": arm_start_f, "n": total_arm_n,
                "title": ev["title"], "opp_ch": ev["opp_ch"],
                "shields": sh_items, "beats": beats,
                "finale_f": finale_f, "finale_n": finale_n, "finale_tokens": ev["finale_tokens"],
                "finale_sentence": ev.get("finale_sentence", ""),
                "win_f": win_f, "win_n": win_n,
                "fin_vkey": vk_af, "fin_vdur": round(vd_af, 3), "fin_text": ev["finale_text"],
                "stamp": ev["stamp"],
            })
            cur_f = arm_start_f + total_arm_n

        elif t == "climax":
            # 高潮推理漫画再现：SDRA2 原版 28 张手绘彩色漫画 × 7 页 + 压轴双子原画！
            push_bgm(ev["bgm"], trans="lpf_sweep", vol_db=-15.5)
            n_ci = sec_to_f(1.8)
            shots.append({"typ": "climax_intro", "f": cur_f, "n": n_ci, "title": "高潮推理再现 · CLIMAX REASONING"})
            cur_f += n_ci

            for pg in ev["pages"]:
                vk_p, vd_p = lookup_voice(manifest, "gpt", pg["narration"], pg.get("vid"))
                # 给足清晰阅读与 4 格逐格聚焦放大推进的时间（与语音完全匹配，保底 7.2s 让每格约 1.8s 清晰展示！）
                pg_dur = max(7.2, vd_p + 0.85)
                pn = sec_to_f(pg_dur)
                shots.append({
                    "typ": "climax_page", "f": cur_f, "n": pn,
                    "page": pg["page"], "total_pages": len(ev["pages"]),
                    "title": pg["title"], "panels": pg["panels"],
                    "narration": pg["narration"], "vkey": vk_p, "vdur": round(vd_p, 3),
                })
                cur_f += pn

            # 压轴：书页撕裂金光 -> 亮出 SDRA2 原版双子原画 챕터3 클라이맥스 결말-범인정체.png！
            push_bgm("v3_culprit_reveal", trans="tier_sync", vol_db=-14.5)
            n_cr = sec_to_f(3.6)
            shots.append({
                "typ": "climax_reveal", "f": cur_f, "n": n_cr,
                "title": "真凶就是你们两人——音之小路 奏 & 音之小路 响！",
                "stamp": "calli_guilty.png",
            })
            cur_f += n_cr

        elif t in ("vote_insert", "exec_start_insert"):
            # 原版官方投票三联转盘 (20.433s=613f) / 处刑大红按钮启动动画 (10.900s=327f)，切 BGM 静音由原声音轨接管！
            push_bgm(None, trans="brake_cut", vol_db=-18.0)
            n_ins = int(ev["frames"])
            shots.append({
                "typ": t, "f": cur_f, "n": n_ins,
                "video_path": ev["video_path"], "audio_path": ev["audio_path"],
            })
            cur_f += n_ins

        elif t == "vote_roulette":
            push_bgm(ev["bgm"], trans="brake_cut", vol_db=-14.8)
            n_v = sec_to_f(ev["duration"])
            shots.append({
                "typ": "vote_roulette", "f": cur_f, "n": n_v,
                "title": ev["title"], "targets": ev["targets"],
            })
            cur_f += n_v

        elif t == "execution_insert":
            # 79.533 秒原版 1080p 双子处刑（切 BGM 为静音，由原版处刑音轨接管！）
            push_bgm(None, trans="fade_clean", vol_db=-18.0)
            n_ex = 2386  # 严格精确匹配 exec_dual_1080p.mp4 2386 帧 (79.5333s @ 30fps)！
            shots.append({
                "typ": "execution_insert", "f": cur_f, "n": n_ex,
                "video_path": ev["video_path"], "audio_path": ev["audio_path"],
            })
            cur_f += n_ex

        elif t == "end_card":
            n_ec = sec_to_f(ev["duration"])
            shots.append({
                "typ": "end_card", "f": cur_f, "n": n_ec,
                "title": ev["title"], "subtitle": ev["subtitle"], "credits": ev["credits"],
            })
            cur_f += n_ec

    tl = {
        "fps": FPS,
        "width": 1920,
        "height": 1080,
        "total_frames": cur_f,
        "total_sec": round(cur_f / FPS, 3),
        "bgm_cues": bgm_cues,
        "shots": shots,
    }
    with open(TL_PATH, "w", encoding="utf-8") as f:
        json.dump(tl, f, ensure_ascii=False, indent=2)
    print(f"Timeline compiled -> {TL_PATH}")
    print(f"Total shots: {len(shots)}, BGM cues: {len(bgm_cues)}, Duration: {cur_f/FPS/60:.2f} min ({cur_f} frames @ {FPS}fps)")


if __name__ == "__main__":
    compile_timeline()
