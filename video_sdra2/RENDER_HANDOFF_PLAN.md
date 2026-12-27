# 主渲染机交接与全片重渲染执行计划书（V9 · 26,000纯汉字动态升级版）

> **适用环境**：拥有完整 `G:\SDRA2_GPT_MOD\` 生产目录、NVIDIA GPU、`skia-python`、`glfw` 与 `ffmpeg` 的主渲染机。
> **同步目标**：拉取仓库 `main` 最新提交后，将本次剧本扩充、人名修正、动态切图、中文素材与处刑前穿帮修复同步到渲染目录，完成约 **61 分钟 1080p 剧场版** 重渲染与抽帧验收。

---

## 一、仓库内已完成改动汇总（主机器无需重复修改）

1. **剧本与字数升级（`26,209` 纯汉字，约 `61.1` 分钟）**
   - 保留 GPT 全部 **76 条日语台词与音频键**（`voice_gpt_01..76`）一字未动；
   - `POST_VOTE_BEATS` 与 `POST_EXEC_BEATS` 依据原版 `Map141.rvdata2` Page 4 忠实译制，完整还原音之小路奏长自白；
   - 同步更新了完整阅读版剧本 `script/SDRA2_Ch3_GPT_V7_Full_Script.md`。
2. **人名与称呼规范修复**
   - 修正 `CHAR_META["yu"]` 名牌与英文标：`前田 勇树` → **`前田 勇气`** (`YUUKI MAEDA`)；
   - 全剧非双子角色的台词称呼统一回归原剧本的**姓氏称呼**（读卖、虹上、前田、河西、歌舞谷、凤）。
3. **关键穿帮 Bug 修复（投票后、处刑前）**
   - **原 Bug**：`video_sdra2/sdra2_story_data.py` 中 `POST_VOTE_BEATS` 开头 3 句（选中凶手后、处刑动画之前）误挂了 `CG-챕터3 범인1` 与 `CG-챕터3 범인2`——这两张图实际是**音之小路奏戴着处刑项圈、浑身溅血狂笑的处刑画面**，导致处刑前严重穿帮剧透。
   - **已修复**：已将该 3 句替换为无剧透的庭审红玻裁决卡 `학급재판 개시-챕터3 범인1` / `학급재판 개시-챕터3 범인2` 与干净庭审特写（`""`）；`CG-챕터3 범인1/2` 不再在处刑前触发。
   - **已清理**：移除了庭审对话中误插的响节奏对决立绘 `챕터3 TTS 1-1..1-完`（已从 `sdra2_story_data.py`、`sdra2_render.py` 及 `orig_cgs/` 删除）。
4. **原版素材补齐与 12 张中文化重制（`video_sdra2/orig_cgs/`，共 40 张 PNG）**
   - 含第三章原版核心 CG、开庭准备与红玻裁决卡、双真凶剪影/空对峙图、遗书图、黑白回想裁判场底图；
   - **12 张原图已完成简体中文像素级重制**：4 张短信截图（`채팅,챕터3(1)/(2-1)/(2-2)/(치에부쿠로5)`）、3 张言弹清单（`말탄환리스트(챕터3)-1/2/3`）、5 张言弹徽章（`말탄환-모노크로우 파일3`、`챕터3 찬론말탄환-*`）；
   - 修复了原剧本 12 个拼写不匹配的原版立绘名，目前对话与小游戏立绘缺失数均为 **0**。
5. **渲染器 5 项动态视觉升级（`video_sdra2/sdra2_render.py` & `sdra2_timeline.py`）**
   - 新增 `ORIG_CG_DIR` 自动加载 `video_sdra2/orig_cgs/`；
   - **动态左上角头像框**（`get_dynamic_face`）：实时裁切当前台词立绘头部，不再锁死 1 张静态头像；
   - **动态左右陪衬角色**（`_init_dynamic_shot_state`）：随剧情更新左右同学最近一次表情；
   - **黑白回想裁判场**：奏自白回忆段（45 句）自动切换 `회상배경-학급재판장(챕터3).png` + 暗角滤镜；
   - **全屏 CG 5 种交替运镜**（推镜/左横移/拉镜/右横移/特写下移）+ 打破 8~12 句长连续死图（单图连续停滞压缩至 ≤4 句）；
   - **角标字体修复**：新增 `self.f_badge`（`msyhbd.ttc` 加粗 `22px`）避免 `impact.ttf` 渲染中文角标出现 `□□`；
   - **定制左轮弹仓完整保留**：`gpt_revolver_hud_clean.png` / `gpt_revolver_frame_only.png` / `gpt_revolver_cylinder.png` / `gpt_bullet_mid.png` 逻辑原封不动。

---

## 二、主渲染机执行步骤（Checklist）

### Step 1：拉取仓库并安全同步到 `G:\SDRA2_GPT_MOD\`
```powershell
git pull origin main
```
- 将仓库以下文件同步到 `G:\SDRA2_GPT_MOD\`：
  - `mod_tools/ch3_gpt_script.py` → `G:\SDRA2_GPT_MOD\tools\ch3_gpt_script.py`
  - `video_sdra2/sdra2_story_data.py` → `G:\SDRA2_GPT_MOD\video_sdra2\sdra2_story_data.py`
  - `video_sdra2/sdra2_timeline.py` → `G:\SDRA2_GPT_MOD\video_sdra2\sdra2_timeline.py`
  - `video_sdra2/sdra2_render.py` → `G:\SDRA2_GPT_MOD\video_sdra2\sdra2_render.py`
  - `video_sdra2/orig_cgs\*` → `G:\SDRA2_GPT_MOD\video_sdra2\orig_cgs\`
- **严禁覆盖或删除** `G:\SDRA2_GPT_MOD\video_sdra2\art\`、`video_v3\art\`、`tts_ja_a2\`、`game\Graphics\Pictures\` 以及原版直嵌缓存 `orig_vote_1080p.mp4`、`orig_exec_start_1080p.mp4`、`exec_dual_1080p.mp4`！

### Step 2：确认特异化定制弹仓资产（如有新版替换）
- 检查 `G:\SDRA2_GPT_MOD\video_sdra2\art\` 下的 4 个弹仓组件是否为用户最新定制版：
  - `gpt_revolver_hud_clean.png`
  - `gpt_revolver_frame_only.png`
  - `gpt_revolver_cylinder.png`
  - `gpt_bullet_mid.png`
- 如果替换了新版弹仓尺寸/构图，需在 `sdra2_render.py` 的 `draw_unified_dragon_drum()`（约 L1170）与 `draw_nonstop_hud()`（约 L1265）重新校准转轮圆心 `(0.1670, 0.4977)`、内胆半径与三枚言弹倾角。

### Step 3：清理旧分段渲染缓存并重新编译时间线与母带音轨
1. **删除旧的 GPU 分段缓存**（否则 `sdra2_encode.py` 会直接复用旧画面！）：
   ```powershell
   Remove-Item "G:\SDRA2_GPT_MOD\video_sdra2\cache\seg_r*.mp4" -ErrorAction SilentlyContinue
   ```
2. **重新编译帧级时间线**：
   ```powershell
   python G:\SDRA2_GPT_MOD\video_sdra2\sdra2_timeline.py
   ```
   - 核对输出总时长约 `60~62 min`，且 `tl_sdra2_native.json` 中包含 `flashback` 字段。
3. **重新生成 48kHz 母带音轨**：
   ```powershell
   python G:\SDRA2_GPT_MOD\video_sdra2\sdra2_audio_mix.py
   ```
   - 确认输出 `G:\SDRA2_GPT_MOD\video_sdra2\cache\mix_sdra2_native.wav` 与时间线总时长完全对齐。

### Step 4：全片渲染前必做 6 点抽帧验收
先用 `sdra2_render.py` 抽取以下 6 个关键时间点单帧预览图，肉眼确认无误后再跑 60 分钟全片：
1. **中文短信悬浮卡片**（恶魔短信 `채팅,챕터3(2-2)`）：中文清晰、角标无 `□□`；
2. **横版中文言弹条**（`花坛安全别针`）：无残留英文字母、位置不遮挡主角脸；
3. **定制左轮弹仓 & 不间断讨论**：转轮圆心对齐、三发弹名无越界；
4. **投票后处刑前（`POST_VOTE_BEATS` 第 1~3 句）**：确认显示红玻裁决卡 `학급재판 개시-챕터3 범인1/2`，**绝无处刑项圈/溅血穿帮图**；
5. **奏自白黑白回想段**：确认背景切为 `회상배경-학급재판장(챕터3).png` + 左上角动态头像随狂气表情实时切换；
6. **处刑后尾声**：`前田 勇气` 名牌与 `读卖/虹上/前田/河西/歌舞谷` 称呼全部正确。

### Step 5：启动双路 GPU 全片渲染与无损封装
```powershell
python G:\SDRA2_GPT_MOD\video_sdra2\sdra2_encode.py
```
- 成品输出路径：`G:\SDRA2_GPT_MOD\video_sdra2\outputs\SDRA2_第三章_空降希望AI_GPT_原生实机V3重构剧场版_1080p.mp4`
- 封装完成后检查：总时长与音画同步（特别抽查 `vote_insert`、`exec_start_insert`、`execution_insert` 三个直嵌段前后衔接处）、以及 `POST_VOTE_BEATS` 开头与 `POST_EXEC_BEATS` 结尾。

### Step 6（可选）：同步重新打包实机 Mod
```powershell
python G:\SDRA2_GPT_MOD\tools\build_mod.py
```
