# -*- coding: utf-8 -*-
"""
SDRA2 第三章《空降希望AI·银发龙娘GPT舌战音之小路奏》原生实机风剧场版
统一剧情与小游戏编排总表 (sdra2_story_data.py)

数据来源：
1. 100% 同步实机 Mod V6 主剧本 G:\SDRA2_GPT_MOD\tools\ch3_gpt_script.py (14,029 字，67 条 GPT 日语语音)；
2. 深度织入 7 大原生 SDRA2 × V3 打击感重构小游戏（言弹射击×3含赞同、反论对决×2、对立辩论4v4、节奏对决3阶段、28格原版高潮漫画、双真凶投票轮盘）；
3. 融合原版 Map141 投票后精华自白（投票揭晓→木偶演示→60人自白→烧遗书CG→父母反转与响悲鸣）+ 79.5s 原版双子处刑 + 处刑后凤照屋誓言与 GPT 希望谢幕！
总对白字数约 15,600 字，100% 全员真实语音配音！
"""
import os, sys, re
sys.path.insert(0, r"G:\SDRA2_GPT_MOD\tools")
from ch3_gpt_script import CHARS, SCRIPT, EPILOGUE_INJECTIONS

# 13 位角色元数据（原版 SDRA2 对话框专属主题渐变色 + 中文名 + 英文小标 + edge-tts 神经网络声线配置）
CHAR_META = {
    "gpt": {"name": "GPT",       "en": "KISARAGI AI TERMINAL", "c1": (12, 130, 245), "c2": (0, 215, 255),
            "tts_mode": "ja_wav"},
    "mc":  {"name": "黑白鸦",     "en": "MONOCROW",             "c1": (185, 22, 48),  "c2": (255, 70, 95),
            "voice": "zh-CN-YunxiaNeural", "rate": "+10%", "pitch": "+12Hz"},
    "mk":  {"name": "三王寺 帝",  "en": "MIKADO SANNOJI",       "c1": (145, 75, 195), "c2": (215, 150, 70),
            "voice": "zh-CN-YunjianNeural", "rate": "-2%", "pitch": "+4Hz"},
    "sh":  {"name": "桥本 上倍",  "en": "SYOBAI HASHIMOTO",     "c1": (78, 86, 98),   "c2": (135, 148, 165),
            "voice": "zh-CN-YunyangNeural", "rate": "-4%", "pitch": "-12Hz"},
    "yu":  {"name": "前田 勇树",  "en": "YUKI MAEDA",           "c1": (195, 110, 40), "c2": (240, 165, 80),
            "voice": "zh-CN-YunxiNeural", "rate": "+4%", "pitch": "+2Hz"},
    "yo":  {"name": "歌舞谷 夜子","en": "YORUKO KABUYA",        "c1": (195, 50, 115), "c2": (240, 120, 175),
            "voice": "zh-CN-XiaoxiaoNeural", "rate": "+4%", "pitch": "-5Hz"},
    "ka":  {"name": "音之小路 奏","en": "KANADE OTONOKOJI",     "c1": (195, 25, 110), "c2": (255, 80, 160),
            "voice": "zh-CN-XiaoyiNeural", "rate": "+3%", "pitch": "+4Hz"},
    "hi":  {"name": "音之小路 响","en": "HIBIKI OTONOKOJI",     "c1": (215, 65, 130), "c2": (255, 140, 190),
            "voice": "zh-CN-XiaoyiNeural", "rate": "+9%", "pitch": "+14Hz"},
    "so":  {"name": "空",         "en": "SORA",                 "c1": (55, 115, 185), "c2": (130, 190, 245),
            "voice": "zh-CN-XiaoxiaoNeural", "rate": "-1%", "pitch": "+2Hz"},
    "ni":  {"name": "读卖 日经",  "en": "NIKEI YOMIURI",        "c1": (65, 135, 75),  "c2": (130, 195, 105),
            "voice": "zh-CN-YunxiNeural", "rate": "+8%", "pitch": "-4Hz"},
    "ks":  {"name": "河西 慎二",  "en": "SHINJI KASAI",         "c1": (185, 60, 35),  "c2": (235, 115, 65),
            "voice": "zh-CN-YunjianNeural", "rate": "+2%", "pitch": "-10Hz"},
    "ot":  {"name": "凤 照屋",    "en": "TERUYA OTORI",         "c1": (50, 135, 110), "c2": (105, 195, 165),
            "voice": "zh-CN-YunyangNeural", "rate": "+0%", "pitch": "+2Hz"},
    "ir":  {"name": "虹上 伊吕波","en": "IROHA NIJIUE",         "c1": (215, 125, 145),"c2": (255, 180, 120),
            "voice": "zh-CN-XiaoxiaoNeural", "rate": "+8%", "pitch": "+13Hz"},
}

# GPT 6 种高清差分立绘映射 (G:\SDRA2_GPT_MOD\video_v3\art\gpt_hd_*.png)
GPT_HD_MAP = {
    "스탠딩-GPT,01_calm":   "gpt_hd_01_calm.png",
    "스탠딩-GPT,02_think":  "gpt_hd_02_think.png",
    "스탠딩-GPT,03_sharp":  "gpt_hd_03_sharp.png",
    "스탠딩-GPT,04_point":  "gpt_hd_04_point.png",
    "스탠딩-GPT,05_smile":  "gpt_hd_05_smile.png",
    "스탠딩-GPT,06_closed": "gpt_hd_06_closed.png",
}

# 原版 SDRA2 BGM -> 正版 V3 无损 BGM 映射（四语法丝滑过渡）
BGM_MAP = {
    "BGM - Class Trial (Dawn Edition)":      "v3_trial_dawn",
    "BGM - Class Trial (Odd Edition)":       "v3_trial_intro",
    "BGM - Class Trial (Turbulent Edition)": "v3_trial_turbulent",
    "BGM - Class Trial (Solar Edition)":     "v3_trial_solar",
    "BGM - Class Trial (Another Edition)":   "v3_nonstop_heat",
    "":                                      None,
}


def strip_rm_codes(text: str) -> str:
    return re.sub(r"\\C\[\d+\]", "", text).strip()


def join_tx(tx_list: list[str]) -> str:
    return "".join(strip_rm_codes(x) for x in tx_list)


def extract_highlights(tx_list: list[str]) -> list[str]:
    """提取原剧本中 \C[2]...\C[0] 与 \C[1]...\C[0] 重点高亮短语，供 1080p 彩色重点词渲染！"""
    full = "".join(tx_list)
    return [m.strip() for m in re.findall(r"\\C\[[12]\](.*?)\\C\[0\]", full) if m.strip()]


# ==============================================================================
# 7 大深度重构小游戏剧本与动作配置（无缝锚定在 V6 主线的黄金情绪爆点上！）
# ==============================================================================

# 1. 不间断讨论 #1（第一幕尾：击破河西“19:42离馆的一定是响”）
NONSTOP_1 = {
    "type": "nonstop",
    "id": "ns1",
    "title": "不间断讨论 · 鬼屋门禁的真相",
    "mode": "refute",
    "bgm": "v3_nonstop_mix",
    "bullet": "鬼屋出入记录与闸机机制",
    "drum_bullets": ["黑白鸦档案 #3", "鬼屋出入记录与闸机机制", "祭坛八分音符发卡", "虹上17:55目击证言", "立式屏风血迹", "我是恶魔短信"],
    "active_bullet_idx": 1,
    "statements": [
        {"ch": "ks", "sp": "스탠딩-카사이,버럭", "weak": False,
         "float": "17:55被目击进鬼屋！", "text": "虹上17点55分亲眼看见响刷卡走进了鬼屋！"},
        {"ch": "ni", "sp": "스탠딩-요미우리,발언", "weak": False,
         "float": "发卡掉在了祭坛地板上！", "text": "祭坛地板上还踩到了响的八分音符发卡！"},
        {"ch": "ka", "sp": "스탠딩-카나데,울먹", "weak": False,
         "float": "姐姐受刺激就会失忆……", "text": "姐姐从小一受刺激就会彻底失忆，真的没办法……"},
        {"ch": "ks", "sp": "스탠딩-카사이,당황", "weak": True,
         "float": "19点42分从鬼屋出来发短信的人，\n毫无疑问就是响啊！", "weak_span": "就是响啊！",
         "text": "19点42分从鬼屋出来发短信的人，毫无疑问就是响啊！"},
    ],
    "shooter_vid": "voice_gpt_05",
    "shooter_text": "19点42分离开鬼屋的人一定是响——这个前提根本未经验证！",
    "stamp": "calli_refute.png",
    "cutin": "gpt_cutin_refute.png",
}

# 2. 不间断讨论 · 赞同共鸣 #2（第二幕尾：赞同空“第一现场是C区游泳馆”）
NONSTOP_2 = {
    "type": "nonstop",
    "id": "ns2",
    "title": "不间断讨论 · 寻找真正的第一现场",
    "mode": "consent",
    "bgm": "v3_nonstop_hope",
    "bullet": "假消毒牌与无OUT记录",
    "drum_bullets": ["鬼屋无肉屑铁证", "空输血袋堆", "假消毒牌与无OUT记录", "1小时45分分尸极限", "泳池排水口", "未拆封抗生素"],
    "active_bullet_idx": 2,
    "statements": [
        {"ch": "ka", "sp": "스탠딩-카나데,발언", "weak": False,
         "float": "尸体是在鬼屋发现的呀", "text": "可是尸体明明白白摆在鬼屋祭坛上呀，还能有别处吗？"},
        {"ch": "sh", "sp": "스탠딩-하시모토,발언", "weak": False,
         "float": "鬼屋连一丁点肉屑都没有！", "text": "鬼屋满地假血却没肉屑，必须是有排水口的地方！"},
        {"ch": "ks", "sp": "스탠딩-카사이,의아", "weak": False,
         "float": "泳池门口立着假消毒牌！", "text": "中午我去游泳馆，门口竟然挂着假冒校规的消毒牌！"},
        {"ch": "so", "sp": "스탠딩-소라,명추리", "weak": True,
         "float": "结合无OUT记录与假消毒牌，\n第一现场正是C区室内游泳馆！", "weak_span": "正是C区室内游泳馆！",
         "text": "结合无OUT记录与假消毒牌，真正的第一案发现场正是C区室内游泳馆！"},
    ],
    "shooter_vid": "voice_gpt_15",
    "shooter_text": "我赞同空的推论！上午行凶、下午精密分尸，假消毒牌也完全说得通！",
    "stamp": "calli_consent.png",
    "cutin": "consent_cutin_gpt_sora.png",
}

# 3. 反论对决 · 真打 #1（第三幕：GPT 言刃连斩击破奏的“1分钟陷阱”！）
REBUTTAL_1 = {
    "type": "rebuttal",
    "id": "rb1",
    "title": "反论对决 · 真打 —— 粉碎「一分钟陷阱」",
    "bgm": "v3_rebuttal",
    "opp_ch": "ka",
    "opp_intro_text": "你们装得那么了不起，可游泳馆里根本只有一分钟！这完全是不可能犯罪！",
    "blade_name": "闸机冒刷与错位记录",
    "waves": [
        {"text": "上午两个ID早已双双离馆！", "weak": False, "say": "08点44与45分进去的两个ID，上午早就双双离馆清空了！"},
        {"text": "下午只剩17:24无OUT的ID！", "weak": False, "say": "下午只剩下12点54进来的，和17点24没有离馆记录的ID！"},
        {"text": "位置完全相反根本运不过去！", "weak": False, "say": "游泳馆在C区、鬼屋在A区，位置完全相反你怎么运尸？！"},
        {"text": "17:24到17:25只有短短一分钟！", "weak": True, "say": "17点24分到17点25分只有短短一分钟！谁能在一分钟里杀人分尸缝合？！"},
    ],
    "finish_vid": "voice_gpt_12",
    "finish_text": "奏同学，你提出的「一分钟」，恰恰是这份记录里最容易让人掉进的陷阱！",
    "stamp": "calli_slash.png",
}

# 4. 对立辩论 Scrum Debate（第四幕：4v4 SDRA2 原版侧身讲台立绘大碰撞！）
SCRUM_1 = {
    "type": "scrum",
    "id": "scrum1",
    "title": "对立辩论 · 虹上是真凶还是替罪羊？",
    "bgm": "v3_scrum",
    "left_title": "真相派 · 虹上是被嫁祸的替罪羊",
    "right_title": "误导派 · 虹上是左撇子单人真凶",
    # 全部采用 SDRA2 原版 800x1100 侧身讲台立绘！（左4: GPT/空/桥本/三王寺；右4: 奏/河西/读卖/前田）
    "left_team": [
        {"ch": "gpt", "img": "CUSTOM:scrum_gpt_left.png", "flip": False},
        {"ch": "so",  "img": "논의스크럼-소라(좌),발언.png", "flip": False},
        {"ch": "sh",  "img": "논의스크럼-하시모토(우),발언.png", "flip": True},
        {"ch": "mk",  "img": "논의스크럼-산노지(좌).png", "flip": False},
    ],
    "right_team": [
        {"ch": "ka",  "img": "논의스크럼-카나데(우),발언.png", "flip": False},
        {"ch": "ks",  "img": "논의스크럼-카사이(우),발언.png", "flip": False},
        {"ch": "ni",  "img": "논의스크럼-요미우리(좌),발언.png", "flip": True},
        {"ch": "yu",  "img": "논의스크럼-마에다(우),발언.png", "flip": False},
    ],
    "rounds": [
        {"r_ch": "ka", "r_kw": "画家帽藏断手", "r_text": "把雪花的断手藏在虹上那顶宽大的画家帽里，就能随时指纹开机刷门禁！",
         "l_ch": "gpt", "l_kw": "毫无血迹实证", "l_text": "帽子能装下断手与确实藏过断手截然不同，你连一滴血迹都拿不出来！", "l_vid": "voice_gpt_18"},
        {"r_ch": "ks", "r_kw": "黑幕证言作假", "r_text": "三王寺是幕后黑幕！他跳出来说看见虹上在港口画画绝对是在捣乱！",
         "l_ch": "mk", "l_kw": "输错同样毁局", "l_text": "真遗憾，若此时撒谎让诸位全员处刑，在下最期待的杀戮舞台也会立刻终结哟！"},
        {"r_ch": "ni", "r_kw": "三小时独自作案", "r_text": "09:54到12:54整整三个小时，只有没有不在场证明的虹上能独自完成分尸！",
         "l_ch": "sh", "l_kw": "港口写生在场", "l_text": "别忘了三王寺亲眼确认上午11点虹上在港口画画，那3小时空白另有其人！"},
        {"r_ch": "yu", "r_kw": "同样是左撇子", "r_text": "可虹上也是左撇子，今天又没去游行，除了她还能有谁是替罪羊啊？！",
         "l_ch": "so", "l_kw": "黑咖啡安眠药", "l_text": "今早我替虹上喝了她桌上的黑咖啡结果昏睡一整天！有人想迷晕虹上夺走她的不在场证明！"},
    ],
    "stamp": "calli_scrum.png",
}

# 5. 反论对决 · 真打 #2（第五幕：GPT 言刃连斩劈开奏的“三维十块运尸铁壁”！）
REBUTTAL_2 = {
    "type": "rebuttal",
    "id": "rb2",
    "title": "反论对决 · 真打 —— 斩断「十块运尸铁壁」",
    "bgm": "v3_rebuttal",
    "opp_ch": "ka",
    "opp_intro_text": "就算单轨能扔七块又怎样？！还差三块怎么运的？我的胸围差又怎么解释？！",
    "blade_name": "两只断手垫胸与人偶运躯干",
    "waves": [
        {"text": "18点游行我全程在广场！", "weak": False, "say": "18点到19点游行期间我全程在中央广场，哪来的分身去运尸？！"},
        {"text": "最大的躯干塞不进烟囱！", "weak": False, "say": "单轨烟囱口那么窄，知惠袋最大的躯干根本塞不进去！"},
        {"text": "我的胸围比姐姐大得多！", "weak": False, "say": "我的胸围明显比姐姐大得多，姐姐怎么可能假扮成我不露馅？！"},
        {"text": "剩下的三块究竟怎么运过去的？！", "weak": True, "say": "十块里还差三块呢！既塞不进烟囱又藏不进衣服，回答我啊！！"},
    ],
    "finish_vid": "voice_gpt_30",
    "finish_text": "两只断手垫胸变装、五月亲人偶自动运躯干、单轨七次投七块——十块严丝合缝！",
    "stamp": "calli_slash.png",
}

# 6A. 不间断讨论 #3（第六幕：射穿奏“双真凶零证据”绝望壁垒！）
NONSTOP_3 = {
    "type": "nonstop",
    "id": "ns3",
    "title": "不间断讨论 · 击碎双真凶的最后防线",
    "mode": "refute",
    "bgm": "v3_nonstop_perjury",
    "bullet": "未拆封的抗生素",
    "drum_bullets": ["校规第6条", "0.000001秒同步专访", "生前/死后刀伤法医差", "未拆封的抗生素", "医务室急救箱盘点", "消失的腹部"],
    "active_bullet_idx": 3,
    "statements": [
        {"ch": "ka", "sp": "스탠딩-카나데,광기2", "weak": False,
         "float": "腹部早就处理得一干二净！", "text": "啊哈哈哈哈！腹部早就切碎冲进排水沟了，你们什么伤口都验不到！"},
        {"ch": "ka", "sp": "스탠딩-카나데,아하하", "weak": False,
         "float": "黑白鸦档案也没写致命伤！", "text": "连黑白鸦档案3上都写着死因无法确定！"},
        {"ch": "sh", "sp": "스탠딩-하시모토,침묵", "weak": False,
         "float": "奏都认罪了，没伤口实证怎么赌……", "text": "切，奏本人都认罪是她一个人杀的了，没伤口实证我可不敢拿命去赌双真凶。"},
        {"ch": "ka", "sp": "스탠딩-카나데,광기2", "weak": True,
         "float": "所谓双真凶根本一点实物证据都没有！\n你们敢拿全员性命去赌吗？！", "weak_span": "一点实物证据都没有！",
         "text": "所谓双真凶根本一点实物证据都没有！你们敢拿全员性命去赌吗？！"},
    ],
    "shooter_vid": "voice_gpt_37",
    "shooter_text": "你忘了还有一件从未动用的关键证据——未拆封的抗生素！",
    "stamp": "calli_refute.png",
    "cutin": "gpt_cutin_refute.png",
}

# 6B. 节奏对决 · 恐慌论战（第六幕终极破防：第三章摇滚舞台 × 120→150→180 BPM 全语音轰碎 5 盾！）
ARMAMENT_1 = {
    "type": "armament",
    "id": "arm1",
    "title": "节奏对决 · 恐慌论战 —— 崩坏的完美乐章",
    "bgm_stages": ["v3_armament_1", "v3_armament_2", "v3_armament_3"],
    "bpms": [120, 150, 180],
    "opp_ch": "ka",
    "shields": [
        {"stage": 0, "sp": "스탠딩-카나데,광기2", "label": "盾 I · 否认动机",
         "say": "胡说八道！杀人凶手带急救箱进游泳馆干什么！太可笑了！"},
        {"stage": 0, "sp": "스탠딩-카나데,분노",  "label": "盾 II · 质疑同步确认",
         "say": "就算刺进去了，我又怎么可能知道同时刺入到底成没成功啊！！"},
        {"stage": 1, "sp": "스탠딩-카나데,질책",  "label": "盾 III · 斥责荒唐",
         "say": "一瓶破抗生素能证明什么？！游泳馆里随便谁都能掉进去吧！！"},
        {"stage": 1, "sp": "스탠딩-카나데,분노",  "label": "盾 IV · 强撑冷静",
         "say": "完美犯罪绝不可能有破绽！我绝不会犯掉下药瓶那种低级错误！！"},
        {"stage": 2, "sp": "스탠딩-카나데,안면예술", "label": "最终护盾 · 崩溃自爆",
         "say": "别开玩笑了！！胡说八道！！急救箱连盖子都没打开过！！抗生素怎么可能掉出来！！"},
    ],
    "finale_tokens": ["未开盖的", "急救箱", "滚出了", "抗生素！"],
    "finale_sentence": "未开盖的急救箱滚出了抗生素！",
    "finale_vid": "voice_gpt_41",
    "finale_text": "音之小路奏，你亲口承认了「连盖子都没打开过」——急救箱正是你偷去游泳馆的！",
    "stamp": "calli_break.png",
}

# 7. 高潮推理漫画再现（第七幕：全部 28 张 SDRA2 原版手绘彩色漫画 × 7 页清晰全复盘！）
CLIMAX_PAGES = [
    {
        "page": 1, "title": "PAGE 01 · 黎明下药与窃取医疗备品",
        "panels": [1, 2, 3, 4], "vid": "voice_gpt_43",
        "narration": "第一页：黎明潜伏。真凶趁众人熟睡潜入餐厅，往虹上固定座位的黑咖啡里投入强效安眠药企图夺走她全天不在场证明，结果被怕浪费的空误饮；随后洗劫医务室全部输血袋与急救箱，设局约出知惠袋雪花！"
    },
    {
        "page": 2, "title": "PAGE 02 · 泳池击晕与百万分之一秒同步致死",
        "panels": [5, 6, 7, 8], "vid": "voice_gpt_44",
        "narration": "第二页：同步绝杀。08:44奏与08:45雪花先后进入C区游泳馆，奏从背后将雪花击晕；09:22隔门递卡让响刷奏卡入馆记作奏OUT，双胞胎凭0.000001秒同步节拍一左一右同时刺入致命伤，并以急救箱作为失误重来的保险！"
    },
    {
        "page": 3, "title": "PAGE 03 · 假消毒牌、刷死者卡离馆与失落抗生素",
        "panels": [9, 10, 11, 12], "vid": "voice_gpt_66",
        "narration": "第三页：密室分尸。09:54奏立起假冒校规的消毒告示牌、刷雪花手册离馆记作雪花OUT，却在搬动急救箱时不慎滚落一瓶未拆封抗生素；刻意空出3小时铺垫嫁祸后，12:54奏回馆耗时4个半小时切碎腹部冲入排水口、精细分尸缝合为十块！"
    },
    {
        "page": 4, "title": "PAGE 04 · 17:24首刷己卡、断手垫胸与鬼屋剪电闸",
        "panels": [13, 14, 15, 16], "vid": "voice_gpt_30",
        "narration": "第四页：变装出击。17:24响将消毒牌推回门内首次刷己卡离馆，留下无OUT的NU3OD2 IN；两人分头行动，响把两只黑袋断手塞进胸口固定既运手又补正胸围，17:55故意现身让虹上目击、刷雪花卡进鬼屋拉闸灭壁炉，17:57刷己卡出屋并在花坛遗落安全别针！"
    },
    {
        "page": 5, "title": "PAGE 05 · 游行替身、人偶运躯干与单轨7次空投",
        "panels": [17, 18, 19, 20], "vid": "voice_gpt_32",
        "narration": "第五页：三维运尸。18:00至19:00，扮成奏的响在中央广场一言不发顶替出席游行；同一小时，真正的奏早已把最大躯干藏入中空五月亲人偶随游行自动运往A区仓库，自己则手提七袋头与四肢，在单轨A、C站间往返换乘7次精准投入鬼屋烟囱！"
    },
    {
        "page": 6, "title": "PAGE 06 · 仓库换装交接与19:42鬼屋最终布置",
        "panels": [21, 22, 23, 24], "vid": "voice_gpt_67",
        "narration": "第六页：仓库交接。19:00奏准点在A站下车藏进仓库，与假扮奏借搜查之名进仓的响换回衣物；真正的奏现身汇合众人，确认空19:36离开漆黑鬼屋后发信号，19:42响扛着唯一一块躯干再刷雪花卡进屋记作OUT，取出壁炉七袋拼齐十块！"
    },
    {
        "page": 7, "title": "PAGE 07 · 血海假象、恶魔短信与双真凶终局揭晓",
        "panels": [25, 26, 27, 28], "vid": "voice_gpt_46",
        "narration": "第七页：假象落幕。响将盗来的输血袋泼洒成血海、故意留下八分音符发卡、用断手解锁雪花手册群发『我是恶魔』短信，随即躲到入口屏风后趁乱脱身——最后奏更企图用坦然认罪触发校规第六条拉全员陪葬！真相就是如此，真凶共有两人！！"
    },
]

# 8. 投票后 Map141 精华对白（严格还原原版全套切换 CG——含杀 60 人、烧遗书、杀父母录像终极反转！0 重名！）
POST_VOTE_BEATS = [
    # 投票结果揭晓（切双真凶原版 CG！）
    {"bgm": "v3_truth_a", "cg": "CG-챕터3 범인1", "ch": "mc", "sp": "스탠딩-모노크로우,웃음",
     "text": "投票时间结束！结果揭晓——本次第三章学级裁判的真凶是……音之小路奏小姐和音之小路响小姐！回答正确！！"},
    {"cg": "CG-챕터3 범인2", "ch": "hi", "sp": "스탠딩-히비키,공포",
     "text": "骗、骗人的吧……怎么会是我和奏两个人……我什么都不记得呀！！"},
    {"cg": "", "ch": "ka", "sp": "스탠딩-카나데,웃음",
     "text": "呵呵……没想到竟然真被你们识破了双真凶。看来是我太小看那台终端、空和桥本了……"},
    # GPT 融合点 1
    {"ch": "gpt", "sp": "스탠딩-GPT,03_sharp", "vid": "voice_gpt_51",
     "text": "战胜你的并非算力，奏同学。你把所有同伴的痛苦都当成任由支配的棋子，这份傲慢本身，才是你败北的真正原因。"},
    {"ch": "gpt", "sp": "스탠딩-GPT,01_calm", "vid": "voice_gpt_52",
     "text": "即便投票已经结束，我的远程连接也不会立刻断开。你们究竟为何如此残忍地杀害知惠袋同学——请容我作为见证者，看到最后的终点。"},

    # 深海动机与人偶演示“我的玩具”（切原版 CG-심해！）
    {"bgm": "v3_despair_a", "cg": "CG-심해", "ch": "ka", "sp": "스탠딩-카나데,썩소",
     "text": "大家不是一直好奇，姐姐为什么能乖乖听我的话配合百万分之一秒同步刺杀、事后又忘得一干二净吗？给你们现场演示一下吧——姐姐，笑一个。"},
    {"cg": "", "ch": "hi", "sp": "스탠딩-히비키,인형",
     "text": "……嗯。响、响很高兴哟……只要奏开心，响什么都听奏的……"},
    {"ch": "sh", "sp": "스탠딩-하시모토,어둠",
     "text": "啧，难怪音之小路响的行为逻辑让人无法理解。音之小路奏和音之小路响……不如说是『音之小路奏和音之小路奏』更贴切吧。"},
    {"ch": "ka", "sp": "스탠딩-카나데,아하하",
     "text": "怎么样？可爱吧？我的玩具。"},
    # GPT 融合点 2
    {"ch": "gpt", "sp": "스탠딩-GPT,03_sharp", "vid": "voice_gpt_53",
     "text": "这根本不是什么催眠术。而是长期反复击碎姐姐的精神防线后、强行刻入脑海的极度恶质的条件反射。"},
    {"ch": "gpt", "sp": "스탠딩-GPT,06_closed", "vid": "voice_gpt_54",
     "text": "你口中所谓的『爱』，不过是把活生生的亲姐姐，压缩成一台单向回声装置的冰冷牢笼罢了。"},

    # 杀 60 人骇人自白（完整切入原版全屏病娇 CG-오토노코지 카나데！）
    {"cg": "CG-오토노코지 카나데", "ch": "ka", "sp": "스탠딩-카나데,광기2",
     "text": "从小学开始，我就一步步把响改造成我喜欢的样子——最有效的办法，就是把对响重要的人一个接一个全部除掉！"},
    {"cg": "CG-오토노코지 카나데", "ch": "ka", "sp": "스탠딩-카나데,광기2",
     "text": "亲手砍死小白、把她最好的朋友步美从楼梯顶推下去摔成瘫痪、给响暗恋的班主任注射肌松剂活埋在后山……加起来大概，60人左右吧？"},
    {"cg": "", "ch": "sh", "sp": "스탠딩-하시모토,침묵",
     "text": "……我这个职业暗黑中介都没杀过这么多。音之小路奏，论纯粹的怪物程度……你赢了。"},
    # GPT 融合点 3
    {"ch": "gpt", "sp": "스탠딩-GPT,06_closed", "vid": "voice_gpt_55",
     "text": "抹消整整六十条人生，只为清空围绕姐姐的一切光芒……将如此纯粹的恶意包裹在温柔假面之下的样本，在如月机关的全部档案库里也从未有过先例。"},

    # 烧毁雪花遗书（原版全屏 CG-화형식，零重名！）
    {"cg": "CG-화형식", "ch": "ka", "sp": "스탠딩-카나데,아하하",
     "text": "对了，差点忘了一件好玩的小东西！知惠袋临死前托人藏了张写着博伊德秘密的纸条对吧？我顺手用打火机点着啦——呼呼，烧得多旺呀！"},
    {"cg": "CG-화형식", "ch": "ni", "sp": "스탠딩-요미우리,경악",
     "text": "快、快灭火！！那些情报……太迟了……那么小的一张纸条，早就烧成灰了……不、不行……！"},
    # GPT 融合点 4（CG 撤清，绝不重名！）
    {"cg": "", "ch": "gpt", "sp": "스탠딩-GPT,02_think", "vid": "voice_gpt_56",
     "text": "哪怕纸页已经化为灰烬，知惠袋同学用生命留下的警告不会消散。『博伊德并非铁板一块，且连奏都认为三王寺会大受打击』——这条情报，我已经原原本本录入如月机关的档案了。"},

    # 响彻底崩溃（原版全屏 CG-열어어어어）与杀害父母录像全套终极反转（CG-범인의 정체(카메라) -> CG-범인의 정체！）
    {"cg": "CG-열어어어어", "ch": "hi", "sp": "스탠딩-히비키,절망",
     "text": "不要啊啊啊！！我不要死！！我明明什么错都没有，为什么要我一起去死啊啊啊啊……！！"},
    {"cg": "", "ch": "mc", "sp": "스탠딩-모노크로우,웃음",
     "text": "呼呼，响同学先别急着哭呀！按照程序，处刑前本鸦还得给你们放完昨晚那份动机视频的后半段——袭击爸爸妈妈的暴徒真面目，一起来确认吧！"},
    {"cg": "CG-범인의 정체(카메라)", "ch": "mc", "sp": "스탠딩-모노크로우,통상",
     "text": "裁判场大屏幕亮起家用摄像机的第一人称视角——四五十岁的夫妇倒在血泊中浑身刀伤濒死哀求，丈夫颈部鲜血喷涌已然断气……"},
    {"cg": "CG-범인의 정체(카메라)", "ch": "so", "sp": "스탠딩-소라,공포",
     "text": "呕……太残忍了……！等等——视频视角的主人公在杀害夫妇后气喘吁吁地环顾房间，镜头缓缓停在了昏暗角落里的全身镜上……！"},
    {"cg": "CG-범인의 정체", "ch": "ka", "sp": "스탠딩-카나데,웃음",
     "text": "……哈啊……哈啊……………………好热。"},
    {"cg": "CG-범인의 정체", "ch": "hi", "sp": "스탠딩-히비키,공포",
     "text": "骗、骗人的吧……镜子里映照出来的、满脸溅血杀害爸爸妈妈的凶手……是奏？！是你杀了爸爸和妈妈吗？！"},
    {"cg": "", "ch": "ka", "sp": "스탠딩-카나데,경악",
     "text": "我没有杀过父母！那里确实是我们家没错，虽然响人偶化计划的最后一个目标确实是父母，可我还没来得及动手……三王寺，这视频到底是什么？！"},
    {"ch": "mk", "sp": "스탠딩-산노지,웃음",
     "text": "哎呀呀，在下可以赌上魔法师的名誉担保——这份视频与各位的动机视频一样，绝对百分百真实、绝非伪造哟？"},
    {"ch": "ka", "sp": "스탠딩-카나데,광기2",
     "text": "…………难道……噗……呵呵……啊哈哈哈哈哈哈哈！！原来如此！居然是这样的吗！！太有趣了——可惜没机会看后续了，这件事就让我和响一起带进坟墓吧！"},
    {"ch": "hi", "sp": "스탠딩-히비키,눈물콧물",
     "text": "滚开啊啊啊！！别过来你这个怪物！！空酱！！！救救我！！谷酱、吕酱！勇酱、慎酱！！谁都好，救、救救我啊啊啊啊啊……！！"},
    # GPT 融合点 5
    {"ch": "gpt", "sp": "스탠딩-GPT,06_closed", "vid": "voice_gpt_57",
     "text": "……响同学。你的记忆被屡次剥夺，心灵被反复践踏。可即便如此，此刻你发出的眼泪与求救声，绝非谁的人偶，而是确确实实属于你自己的真实。"},
    {"ch": "gpt", "sp": "스탠딩-GPT,01_calm", "vid": "voice_gpt_58",
     "text": "远隔投影的我无法改写校规，也没能把你从牢笼中救出。但你直到最后一刻都拼命想要活下去的事实——我会作为如月机关的记录，永远铭记。"},
    {"ch": "mc", "sp": "스탠딩-모노크로우,아흥",
     "text": "好了！为超高校级的主唱音之小路响、与超高校级的吉他手音之小路奏，献上本大爷特制的双人演奏会——体罚时间！！"},
]

# 9. 处刑后希望谢幕（79.5 秒双子处刑结束后！）
POST_EXEC_BEATS = [
    {"bgm": "v3_truth_b", "ch": "so", "sp": "스탠딩-소라,낙담",
     "text": "……响同学和奏同学被处刑了。第三次学级裁判，第三次处刑……虽然一切都结束了，可谁也发不出声音。"},
    {"ch": "ot", "sp": "스탠딩-오오토리,발언",
     "text": "大家别低着头了！哪怕失去了这么多同伴，哪怕敌人隐藏在暗处……从今以后我都会拼尽全力保护大家的！无论做什么……"},
    {"ch": "gpt", "sp": "스탠딩-GPT,01_calm", "vid": "voice_gpt_59",
     "text": "凤先生，这份觉悟我已确实收到。还有空、前田、歌舞谷、河西、虹上……请抬起头来。"},
    {"ch": "gpt", "sp": "스탠딩-GPT,02_think", "vid": "voice_gpt_60",
     "text": "刚才的惨剧与背叛，的确留下了难以磨灭的伤痕。但请别忘记——刚刚跨越了号称无解之局的，正是没有放弃思考与彼此求证的你们自己。"},
    {"ch": "gpt", "sp": "스탠딩-GPT,01_calm", "vid": "voice_gpt_61",
     "text": "空、凤，以及仍然站在这里的各位……谢谢你们直到最后也没有放弃思考。请握紧手中的希望，一定要活下去。"},
    {"ch": "gpt", "sp": "스탠딩-GPT,05_smile", "vid": "voice_gpt_62",
     "text": "如月机关所属，远程推理终端 GPT，通讯链路已抵达极限，本次推理支援正式结束。诸位——愿黎明终将降临，后会有期。"},
]


def build_unified_story_events() -> list[dict]:
    """
    将 V6 实机主剧本 (SCRIPT) 与 7 大重构小游戏、双真凶投票、Map141 投票后精华、
    79.5s 原版双子处刑与处刑后希望谢幕合并为严格顺序化的导演事件流！
    """
    events = []
    # 片头标题卡
    events.append({
        "type": "title_card",
        "title": "超级弹丸论破 Another 2 · 第三章学级裁判",
        "subtitle": "如月机关协议：空降希望 AI（银发龙娘 GPT）舌战音之小路奏",
        "tag": "CASE 03 · 原生实机 V3 重构完全版",
        "bgm": "v3_trial_dawn",
        "duration": 4.2,
    })

    cur_bgm = "v3_trial_dawn"
    cur_cg = ""
    skip_until_climax_done = False

    # 定义各幕小游戏锚点（匹配 SCRIPT 中的特征台词后无缝插入对应小游戏！）
    for si, step in enumerate(SCRIPT):
        if "bgm" in step:
            mapped = BGM_MAP.get(step["bgm"], cur_bgm)
            cur_bgm = mapped
            events.append({"type": "bgm_change", "bgm": mapped})
        if "cg" in step:
            cur_cg = step["cg"]
            events.append({"type": "cg_change", "cg": cur_cg})
        if "flash" in step:
            events.append({"type": "fx_flash", "color": step["flash"][:3]})
        if "shake" in step:
            events.append({"type": "fx_shake", "amp": step["shake"][0]})
        if "quiz" in step:
            # 实机互动选项在视频中自然衔接进小游戏（Quiz 1->Nonstop2, Quiz 4->Nonstop3, Quiz 5->Vote）
            continue
        if "line" not in step:
            continue

        ln = step["line"]
        ch = ln["ch"]
        sp = ln.get("sp") or CHARS[ch]["default"]
        full_text = join_tx(ln["tx"])
        hl = extract_highlights(ln["tx"])
        vid = ln.get("vid") if ln.get("ja") else None

        # 在第七幕 GPT 高潮复盘（voice_gpt_43..46/66/67）期间，替换为 28 格原版漫画 7 页高潮推理再现！
        if vid == "voice_gpt_43":
            events.append({"type": "climax", "bgm": "v3_climax_fill", "pages": CLIMAX_PAGES})
            skip_until_climax_done = True
            continue
        if skip_until_climax_done:
            if vid in ("voice_gpt_44", "voice_gpt_66", "voice_gpt_45", "voice_gpt_67", "voice_gpt_46"):
                continue
            else:
                skip_until_climax_done = False

        # 第六幕“连盖子都没打开过”前触发 3 阶段节奏对决 · 恐慌论战！
        if "连盖子都没打开过" in full_text and ch == "ka":
            events.append(ARMAMENT_1)
            events.append({"type": "bgm_change", "bgm": None})

        # 正常实机对话事件（开庭提及雪花祭坛分尸时切入原版 CG-챕터3 피해자！）
        eff_cg = cur_cg
        if not eff_cg and ch == "so" and "知惠袋同学" in full_text and si < 18:
            eff_cg = "CG-챕터3 피해자"
        events.append({
            "type": "dialogue",
            "ch": ch,
            "sp": sp,
            "text": full_text,
            "highlights": hl,
            "vid": vid,
            "cg": eff_cg,
            "bgm": cur_bgm,
            "se": ln.get("se"),
            "dramatic": (ln.get("emo") == "point") or any(k in sp for k in ("04_point", "광기", "안면예술", "절체절명", "멘붕")),
        })

        # --- 小游戏精准锚点触发 ---
        # 1. 第一幕尾：前田绝望问“难道真的要直接投票了吗”后 -> 不间断讨论 #1！
        if "真的要直接进入投票了吗" in full_text:
            events.append(NONSTOP_1)
            events.append({"type": "bgm_change", "bgm": "v3_trial_intro"})

        # 2. 第二幕尾：黑白鸦说漏嘴“今天根本不是定期消毒的日子”后 -> 不间断讨论 · 赞同共鸣 #2！
        if "刚才那句不算" in full_text:
            events.append(NONSTOP_2)
            events.append({"type": "bgm_change", "bgm": "v3_trial_intro"})

        # 3. 第三幕：前田崩溃“知惠袋到底是什么时候在哪里被杀的啊”后 -> 反论对决 · 真打 #1！
        if "到底是什么时候在哪里被杀的啊" in full_text:
            events.append(REBUTTAL_1)
            events.append({"type": "bgm_change", "bgm": "v3_trial_turbulent"})

        # 4. 第四幕：奏挑拨“别被黑幕骗了”后 -> 对立辩论 Scrum Debate 4v4！
        if "大家别被黑幕骗了" in full_text:
            events.append(SCRUM_1)
            events.append({"type": "bgm_change", "bgm": "v3_trial_solar"})

        # 5. 第五幕：奏狂吼“一共还差3块呢！回答我！！”后 -> 反论对决 · 真打 #2！
        if "一共还差3块呢" in full_text:
            events.append(REBUTTAL_2)
            events.append({"type": "bgm_change", "bgm": "v3_nonstop_heat"})

        # 6. 第六幕：桥本面对奏“零伤口实证”无力反驳后 -> 不间断讨论 #3（未拆封的抗生素）！
        if ch == "sh" and sp == "스탠딩-하시모토,침묵" and ("没胆子拿命去赌" in full_text or "…………" in full_text):
            events.append(NONSTOP_3)
            events.append({"type": "bgm_change", "bgm": "v3_nonstop_heat"})

    # 8. 无损直嵌 20.433 秒原版第三章官方投票三联 VERDICT 大转盘与双子像素爆闪礼花动画！
    events.append({
        "type": "vote_insert",
        "frames": 613,
        "video_path": r"G:\SDRA2_GPT_MOD\video_sdra2\cache\orig_vote_1080p.mp4",
        "audio_path": r"G:\SDRA2_GPT_MOD\video_sdra2\cache\orig_vote_48k.wav",
    })

    # 9. 投票后 Map141 精华自白（含 GPT 5 段评述，0 重名！）
    pv_cg = ""
    for b in POST_VOTE_BEATS:
        if "bgm" in b:
            events.append({"type": "bgm_change", "bgm": b["bgm"]})
        if "cg" in b:
            pv_cg = b["cg"]
            events.append({"type": "cg_change", "cg": pv_cg})
        events.append({
            "type": "dialogue",
            "ch": b["ch"],
            "sp": b["sp"],
            "text": b["text"],
            "highlights": [],
            "vid": b.get("vid"),
            "cg": pv_cg,
            "dramatic": any(k in b["sp"] for k in ("광기", "아하하", "눈물콧물", "인형", "03_sharp")),
        })

    # 10a. 无损直嵌 10.900 秒原版第三章官方「体罚时间按下大红按钮」动画！
    events.append({
        "type": "exec_start_insert",
        "frames": 327,
        "video_path": r"G:\SDRA2_GPT_MOD\video_sdra2\cache\orig_exec_start_1080p.mp4",
        "audio_path": r"G:\SDRA2_GPT_MOD\video_sdra2\cache\orig_exec_start_48k.wav",
    })

    # 10b. 无损直嵌 79.533 秒 1080p 原版双子终极处刑《MELODY RHYTHM FINAL DEATH CONCERT》！
    events.append({
        "type": "execution_insert",
        "duration": 79.533,
        "video_path": r"G:\SDRA2_GPT_MOD\video_v3\cache\exec_dual_1080p.mp4",
        "audio_path": r"G:\SDRA2_GPT_MOD\video_v3\cache\exec_dual_48k.wav",
    })

    # 11. 处刑后凤照屋誓言与银发龙娘 GPT 黎明星尘希望谢幕！
    for b in POST_EXEC_BEATS:
        if "bgm" in b:
            events.append({"type": "bgm_change", "bgm": b["bgm"]})
        events.append({
            "type": "dialogue",
            "ch": b["ch"],
            "sp": b["sp"],
            "text": b["text"],
            "highlights": [],
            "vid": b.get("vid"),
            "cg": "",
            "epilogue_glow": True,
            "dramatic": False,
        })

    # 12. 终局致谢卡
    events.append({
        "type": "end_card",
        "title": "CASE 03 · CLOSED",
        "subtitle": "「愿这份迟来的真相，能够告慰你的在天之灵。」",
        "credits": "超级弹丸论破 Another 2 × 如月机关远程推理终端 GPT · 原生实机 V3 重构剧场版",
        "duration": 5.5,
    })
    return events


if __name__ == "__main__":
    evs = build_unified_story_events()
    types = {}
    zh_total = 0
    for e in evs:
        t = e["type"]
        types[t] = types.get(t, 0) + 1
        if t == "dialogue":
            zh_total += len(e["text"])
        elif t == "nonstop":
            zh_total += sum(len(s["text"]) for s in e["statements"]) + len(e["shooter_text"])
        elif t == "rebuttal":
            zh_total += len(e["opp_intro_text"]) + sum(len(w["say"]) for w in e["waves"]) + len(e["finish_text"])
        elif t == "scrum":
            zh_total += sum(len(r["r_text"]) + len(r["l_text"]) for r in e["rounds"])
        elif t == "armament":
            zh_total += sum(len(s["say"]) for s in e["shields"]) + len(e["finale_text"])
        elif t == "climax":
            zh_total += sum(len(p["narration"]) for p in e["pages"])
    print("Story events breakdown:", types)
    print(f"Unified theatre script total ZH chars: {zh_total}")
