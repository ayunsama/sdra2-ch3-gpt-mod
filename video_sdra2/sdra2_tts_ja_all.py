# -*- coding: utf-8 -*-
"""
100% SDRA2 原班声优音色 × 全员纯正动漫日语配音合成器 (sdra2_tts_ja_all.py)
- 银发龙娘 GPT：复用已验听完美的 67 条 IndexTTS-2.5 纯正日语御姐配音；
- 其余 12 位 SDRA2 原版角色：读取 211 条精译地道动漫日语台词 (cast_ja_lines.json)，
  使用本机 GPU IndexTTS-2.5 + 直接从原版 SDRA2 游戏 Audio/SE/voice_*.mp3 筛选拼接的 12 位原班声优纯净干声参考
  (voice_refs_a2/ref_<ch>.wav；音之小路奏按情绪自动切换「表人格温柔」ref_ka.wav 与「狂气爆发」ref_ka_mad.wav！)
  配 6 档精准情绪向量逐条合成 48kHz 单声道 WAV 并生成 30fps 口型包络！
- 支持 `--demo` 参数：仅优先合成高燃动态样片所需的 20 条非 GPT 角色台词（输出 voice_manifest_demo.json）。
"""
import os, sys, json, time, subprocess
from pathlib import Path
import numpy as np
import soundfile as sf

sys.path.insert(0, r"F:\index-tts")
os.chdir(r"F:\index-tts")
from indextts.infer_v2_5 import IndexTTS2

ROOT = Path(r"G:\SDRA2_GPT_MOD\video_sdra2")
JA_GPT_DIR = Path(r"G:\SDRA2_GPT_MOD\voices_ja_wav")
REF_DIR = ROOT / "voice_refs_a2"
OUT_DIR = ROOT / "tts_ja_a2"
OUT_DIR.mkdir(parents=True, exist_ok=True)
MANIFEST_ALL = OUT_DIR / "voice_manifest_ja.json"
MANIFEST_DEMO = OUT_DIR / "voice_manifest_demo.json"
CAST_JA_JSON = ROOT / "cast_ja_lines.json"

# 6 档精准动漫情绪向量: [happy, angry, sad, afraid, disgusted, melancholic, surprised, calm]
EMO_MAP = {
    "calm":        ([0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.72], 0.80),
    "sharp":       ([0.00, 0.28, 0.00, 0.00, 0.08, 0.00, 0.05, 0.35], 0.85),
    "angry":       ([0.00, 0.65, 0.00, 0.00, 0.14, 0.00, 0.06, 0.00], 0.90),
    "afraid":      ([0.00, 0.00, 0.16, 0.58, 0.00, 0.00, 0.22, 0.00], 0.88),
    "happy":       ([0.55, 0.00, 0.00, 0.00, 0.00, 0.00, 0.12, 0.20], 0.85),
    "melancholic": ([0.00, 0.00, 0.45, 0.06, 0.00, 0.38, 0.00, 0.12], 0.85),
}


def normalize_48k(src_wav: Path, dst_wav: Path):
    af = (
        "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB:"
        "stop_periods=-1:stop_duration=0.18:stop_threshold=-45dB,"
        "loudnorm=I=-14.0:TP=-1.5:LRA=7"
    )
    r = subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(src_wav), "-af", af, "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(dst_wav)
    ], capture_output=True, text=True)
    if r.returncode != 0 or not dst_wav.exists() or dst_wav.stat().st_size < 4096:
        subprocess.run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(src_wav), "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=7",
            "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(dst_wav)
        ], check=True)


def compute_env_30fps(wav_path: Path) -> tuple[float, list[float]]:
    data, sr = sf.read(str(wav_path), dtype="float32")
    if data.ndim > 1:
        data = data.mean(axis=1)
    dur = len(data) / float(sr)
    hop = int(sr / 30)
    n_f = max(1, int(np.ceil(len(data) / hop)))
    env = []
    for i in range(n_f):
        seg = data[i * hop : (i + 1) * hop]
        rms = float(np.sqrt(np.mean(seg * seg) + 1e-12)) if len(seg) else 0.0
        env.append(round(min(1.0, rms * 5.2), 3))
    return round(dur, 4), env


def clean_for_tts(txt: str) -> str:
    import re
    s = re.sub(r"\\C\[\d+\]", "", txt)
    s = s.replace("『", "“").replace("』", "”").replace("【", "").replace("】", "，")
    s = s.replace("……", "…").replace("——", "，")
    s = re.sub(r"([A-Z]{2}\d[A-Z]{2}\d)", lambda m: " ".join(m.group(1)), s)
    if not re.search(r"[\u4e00-\u9fffA-Za-z0-9]", s):
        return ""
    return s.strip()


def make_key(ch: str, text: str) -> str:
    import hashlib
    h = hashlib.sha1(f"{ch}|{text}".encode("utf-8")).hexdigest()[:12]
    return f"tts_{ch}_{h}"


def pick_demo_ids() -> set[str]:
    """收集样片所需全部非 GPT 角色的台词 id。"""
    sys.path.insert(0, str(ROOT))
    from sdra2_story_data import NONSTOP_1, NONSTOP_2, REBUTTAL_1, SCRUM_1, ARMAMENT_1
    ids = set()
    ids.add(make_key("ka", clean_for_tts("如月机关的远程推理终端……真是令人安心呢。那GPT小姐，您是从外界全程监控了岛上的一切，早就把案发过程看得一清二楚了吗？")))
    for st in NONSTOP_1["statements"]:
        ids.add(make_key(st["ch"], clean_for_tts(st["text"])))
    for st in NONSTOP_2["statements"][2:]:
        ids.add(make_key(st["ch"], clean_for_tts(st["text"])))
    ids.add(make_key("ka", clean_for_tts(REBUTTAL_1["opp_intro_text"])))
    for w in REBUTTAL_1["waves"]:
        ids.add(make_key("ka", clean_for_tts(w["say"])))
    for rd in SCRUM_1["rounds"]:
        ids.add(make_key(rd["r_ch"], clean_for_tts(rd["r_text"])))
        if not rd.get("l_vid"):
            ids.add(make_key(rd["l_ch"], clean_for_tts(rd["l_text"])))
    for sh in ARMAMENT_1["shields"]:
        ids.add(make_key("ka", clean_for_tts(sh["say"])))
    return ids


def run_all(demo_only: bool = False):
    t0 = time.time()
    assert CAST_JA_JSON.exists(), f"Missing {CAST_JA_JSON}!"
    cast_lines = json.loads(CAST_JA_JSON.read_text(encoding="utf-8"))
    if demo_only:
        dids = pick_demo_ids()
        target_lines = [it for it in cast_lines if it["id"] in dids]
        print(f"[A2-JA-TTS] DEMO mode: {len(target_lines)} target cast lines (A2 original voice refs!)", flush=True)
    else:
        target_lines = cast_lines
        print(f"[A2-JA-TTS] FULL mode: {len(target_lines)} cast lines (A2 original voice refs!)", flush=True)

    # 1. 准备全部 67 条 GPT 日语语音（直接复用 48kHz 版本）
    gpt_vids = sorted(JA_GPT_DIR.glob("voice_gpt_*.wav"))
    prev_ja_dir = ROOT / "tts_ja"
    for gp in gpt_vids:
        dst = OUT_DIR / gp.name
        if not (dst.exists() and dst.stat().st_size > 4096):
            prev = prev_ja_dir / gp.name
            if prev.exists() and prev.stat().st_size > 4096:
                dst.write_bytes(prev.read_bytes())
            else:
                normalize_48k(gp, dst)
    print(f"[A2-JA-TTS] All {len(gpt_vids)} GPT JA wavs ready!", flush=True)

    # 2. GPU 合成缺口非 GPT 角色 A2 原班音色日语台词
    todo = [it for it in target_lines if not ((OUT_DIR / f"{it['id']}.wav").exists() and (OUT_DIR / f"{it['id']}.wav").stat().st_size > 4096)]
    print(f"[A2-JA-TTS] Cast lines to synthesize on GPU: {len(todo)}/{len(target_lines)}", flush=True)

    if todo:
        print("[A2-JA-TTS] Loading IndexTTS-2.5 (bf16 CUDA)...", flush=True)
        tts = IndexTTS2(
            cfg_path=r"F:\index-tts\checkpoints\config.yaml",
            model_dir=r"F:\index-tts\checkpoints",
            use_bf16=True,
            use_cuda_kernel=False,
        )
        print(f"[A2-JA-TTS] Model loaded in {time.time()-t0:.1f}s!", flush=True)

        raw_tmp = OUT_DIR / "_tmp_raw.wav"
        for i, item in enumerate(todo, 1):
            tid = item["id"]
            ch = item["ch"]
            ja_txt = item["ja"].replace("――", "、").replace("──", "、").strip()
            emo_key = item.get("emo", "calm")
            if emo_key not in EMO_MAP:
                emo_key = "calm"
            evec, alpha = EMO_MAP[emo_key]

            # 音之小路奏按情绪自动切换「表人格温柔」vs「狂气黑化爆发」原版干声参考！
            if ch == "ka" and emo_key in ("angry", "sharp"):
                ref_wav = REF_DIR / "ref_ka_mad.wav"
            else:
                ref_wav = REF_DIR / f"ref_{ch}.wav"
            assert ref_wav.exists(), f"Missing A2 voice ref: {ref_wav}"

            t1 = time.time()
            tts.infer(
                spk_audio_prompt=str(ref_wav),
                text=ja_txt,
                output_path=str(raw_tmp),
                lang="JA",
                emo_vector=evec,
                emo_alpha=alpha,
                verbose=False,
                max_text_tokens_per_segment=120,
            )
            dst_wav = OUT_DIR / f"{tid}.wav"
            normalize_48k(raw_tmp, dst_wav)
            print(f"  [{i:03d}/{len(todo)}] OK {tid} ({ch}/{emo_key} -> {ref_wav.stem}, {time.time()-t1:.1f}s)", flush=True)
        try:
            raw_tmp.unlink()
        except OSError:
            pass

    # 3. 写出 manifest
    manifest = {}
    total_dur = 0.0
    for gp in gpt_vids:
        vid = gp.stem
        wp = OUT_DIR / gp.name
        dur, env = compute_env_30fps(wp)
        total_dur += dur
        manifest[vid] = {"path": str(wp), "dur": dur, "env": env, "kind": "ja_gpt"}
    for item in target_lines:
        tid = item["id"]
        wp = OUT_DIR / f"{tid}.wav"
        dur, env = compute_env_30fps(wp)
        total_dur += dur
        manifest[tid] = {"path": str(wp), "dur": dur, "env": env, "kind": "ja_cast_a2", "ch": item["ch"]}

    out_m = MANIFEST_DEMO if demo_only else MANIFEST_ALL
    out_m.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    print(f"[A2-JA-TTS] ALL DONE! {len(manifest)} A2-ORIGINAL-VOICE JA lines ready -> {out_m.name} in {(time.time()-t0)/60:.1f}m!", flush=True)


if __name__ == "__main__":
    run_all(demo_only=("--demo" in sys.argv))
