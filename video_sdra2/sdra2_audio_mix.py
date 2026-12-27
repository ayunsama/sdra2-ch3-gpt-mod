# -*- coding: utf-8 -*-
"""
SDRA2 原生实机风 × 弹丸 V3 电影级母带混音引擎 (sdra2_audio_mix.py)
- 100% 复用正版《弹丸论破 V3》27 首无损循环 BGM + 全套 V3 极致打击感 SE（开火/玻璃炸裂/电刃斩击/对撞/鼓点/警报）；
- 四语法平滑切歌：lpf_sweep (15kHz->520Hz 低通扫频) / brake_cut / tier_sync / fade_clean；
- 全员 13 位角色 272 条真实配音无缝入轨（GPT 61+ 日语情绪配音 + 12 角色差异化神经中文配音）+ Mid-Side 人声频段闪避；
- 无损嵌合 79.533 秒原版双子处刑《MELODY RHYTHM FINAL DEATH CONCERT》原声！
"""
from __future__ import annotations
import os, sys, json, time
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, r"C:\Users\admin\Documents\Codex\2026-12-22\f-03-galgame-umineko-project-cn\work\lib")
import numpy as np
import soundfile as sf
from scipy import signal, ndimage

ROOT = Path(r"G:\SDRA2_GPT_MOD\video_sdra2")
CACHE = ROOT / "cache"
TTS_DIR = ROOT / "tts_ja_a2"
DRV3 = Path(r"C:\Users\admin\Documents\Codex\2026-12-22\f-03-galgame-umineko-project-cn\work\ps3\drv3")
SDRA2_SE = Path(r"G:\SDRA2_GPT_MOD\game\Audio\SE")
SDRA2_ORIG_SE = Path(r"G:\SDRA2_SC_V1.1\Audio\SE")

SR = 48000
rng = np.random.default_rng(20261226)


def sec(a: float) -> int:
    return int(round(SR * a))


def lin(db_val: float) -> float:
    return 10.0 ** (db_val / 20.0)


def rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x * x) + 1e-12))


@lru_cache(512)
def load_tts_wav(vkey: str) -> np.ndarray | None:
    p = TTS_DIR / f"{vkey}.wav"
    if not p.exists():
        return None
    x, r = sf.read(p, dtype="float32")
    if x.ndim > 1:
        x = x.mean(axis=1)
    if r != SR:
        x = signal.resample_poly(x, SR, r).astype(np.float32)
    return x


@lru_cache(256)
def load_se_any(name: str) -> np.ndarray | None:
    p = None
    if name.startswith("V3_SE_") or name.startswith("SE1_1_"):
        cand = DRV3 / "se" / f"{name}.wav"
        if cand.exists():
            p = cand
    elif name.startswith("jingle_"):
        cand = DRV3 / "jingle" / f"{name}.wav"
        if cand.exists():
            p = cand
    else:
        for base_dir in (SDRA2_SE, SDRA2_ORIG_SE):
            for ext in (".ogg", ".wav", ".mp3"):
                cand = base_dir / f"{name}{ext}"
                if cand.exists():
                    p = cand
                    break
            if p is not None:
                break
    if p is None:
        return None
    if p.suffix.lower() == ".mp3":
        import subprocess
        res = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "2", "-ar", str(SR), "-f", "f32le", "pipe:1"],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return np.frombuffer(res.stdout, dtype=np.float32).reshape(-1, 2).copy()
    x, r = sf.read(p, dtype="float32", always_2d=True)
    if r != SR:
        x = signal.resample_poly(x, SR, r, axis=0).astype(np.float32)
    return x


def add_buf(buf: np.ndarray, x: np.ndarray, t_sec: float, target_db: float,
            fi: float = 0.004, fo: float = 0.022, pan: float = 0.0, peak_norm: bool = False):
    if t_sec < 0:
        cut = sec(-t_sec)
        if cut >= len(x):
            return
        x = x[cut:]
        t_sec = 0.0
    st = sec(t_sec)
    if st >= len(buf) or len(x) == 0:
        return
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    x = x[: min(len(x), len(buf) - st)].copy()
    if len(x) == 0:
        return
    ref = float(np.abs(x).max()) if peak_norm else rms(x)
    x *= lin(target_db) / (ref + 1e-6)
    ni = min(len(x), sec(fi))
    no = min(len(x), sec(fo))
    if ni > 1:
        x[:ni] *= np.sin(np.linspace(0, np.pi / 2, ni, dtype=np.float32))[:, None]
    if no > 1:
        x[-no:] *= np.cos(np.linspace(0, np.pi / 2, no, dtype=np.float32))[:, None]
    ang = (np.clip(pan, -1.0, 1.0) + 1.0) * (np.pi / 4.0)
    gains = np.array([np.cos(ang) * 1.4142, np.sin(ang) * 1.4142], dtype=np.float32)
    buf[st : st + len(x)] += x * gains


def synth_text_blips(buf: np.ndarray, t_sec: float, dur: float, lv: float = -30.5, pan: float = 0.0):
    """原版弹丸文字逐字滚动微音效（极柔和清脆的高频轻点，不喧宾夺主、还原 A2 实机灵魂）。"""
    span = min(max(0.0, dur - 0.35), 2.8)
    if span < 0.25:
        return
    step = 0.068
    t_cur = 0.22
    blip_n = sec(0.018)
    tb = np.arange(blip_n, dtype=np.float32) / SR
    blip = (np.sin(2.0 * np.pi * 1680.0 * tb) * np.exp(-tb * 180.0)).astype(np.float32)
    while t_cur < span:
        add_buf(buf, blip, t_sec + t_cur, lv, fi=0.001, fo=0.006, pan=pan, peak_norm=True)
        t_cur += step


def add_voice(buf: np.ndarray, vkey: str | None, t_sec: float, lv: float = -15.0, pan: float = 0.0,
              is_gpt: bool = False, text_dur: float = 0.0):
    if not vkey:
        return
    if vkey.startswith("a2se:"):
        # 原版 SDRA2 真人 CV 日语语气词（清晰饱满、零机械感！）
        se_name = vkey[5:]
        x2 = load_se_any(se_name)
        if x2 is not None and len(x2) >= 64:
            x = x2.mean(axis=1) if x2.ndim > 1 else x2
            sos_hp = signal.butter(2, 90, btype="highpass", fs=SR, output="sos")
            x = signal.sosfilt(sos_hp, x).astype(np.float32)
            # 截断最长 2.2s 防个别超长素材串到下一句
            x = x[: sec(2.2)]
            add_buf(buf, x, t_sec, lv + 1.2, fi=0.004, fo=0.04, pan=pan, peak_norm=False)
        if text_dur > 0.6:
            synth_text_blips(buf, t_sec, text_dur, lv=-31.5, pan=pan)
        return
    x = load_tts_wav(vkey)
    if x is None or len(x) < 64:
        return
    sos_hp = signal.butter(2, 85, btype="highpass", fs=SR, output="sos")
    x = signal.sosfilt(sos_hp, x).astype(np.float32)
    y = np.tanh(x / (rms(x) + 1e-5) * 0.28).astype(np.float32)
    add_buf(buf, y, t_sec, lv, fi=0.003, fo=0.015, pan=pan, peak_norm=False)
    if is_gpt:
        # 如月机关远程全息轻微空间感反射（清冽通透）
        add_buf(buf, y, t_sec + 0.040, lv - 22.5, fi=0.004, fo=0.04, pan=-0.35)
        add_buf(buf, y, t_sec + 0.082, lv - 27.0, fi=0.004, fo=0.05, pan=0.35)


def add_se(buf: np.ndarray, name: str, t_sec: float, lv: float = -12.0,
           max_dur: float = 4.5, pan: float = 0.0, peak_norm: bool = True):
    x = load_se_any(name)
    if x is None or len(x) == 0:
        return
    x = x[: sec(max_dur)]
    add_buf(buf, x, t_sec, lv, fi=0.002, fo=min(0.06, len(x) / SR * 0.15), pan=pan, peak_norm=peak_norm)


def synth_riser(buf: np.ndarray, t_sec: float, dur: float, lv: float, f0: float = 160.0, f1: float = 1480.0):
    """渐进式蓄力升调扫频（全论破三连蓄力冲刺专用！）。"""
    n = max(16, sec(dur))
    t = np.linspace(0, dur, n, dtype=np.float32)
    freqs = f0 * ((f1 / f0) ** (t / max(dur, 1e-3)))
    phase = 2.0 * np.pi * np.cumsum(freqs) / SR
    env = (t / max(dur, 1e-3)) ** 1.65
    tone = (np.sin(phase) * 0.65 + np.sin(2.0 * phase) * 0.25 + np.sin(3.0 * phase) * 0.12)
    nz = rng.standard_normal(n).astype(np.float32) * 0.35
    sos = signal.butter(2, [400, 4800], btype="bandpass", fs=SR, output="sos")
    nz = signal.sosfilt(sos, nz).astype(np.float32)
    sig = ((tone + nz) * env).astype(np.float32)
    add_buf(buf, sig, t_sec, lv, fi=0.02, fo=0.015, pan=0.0)


def synth_note_shatter(buf: np.ndarray, t_sec: float, combo_idx: int = 0, lv: float = -8.6, pan: float = 0.0):
    """恐慌论战判定点精准击碎晶体音符爆裂音（清脆玻璃晶体多碎片崩裂 + 随连击升调晶音 + 紧凑打击 Sub Punch！）。"""
    dur = 0.24
    n = max(16, sec(dur))
    t = np.linspace(0, dur, n, dtype=np.float32)
    scale = [1.0, 1.122, 1.260, 1.498, 1.682, 2.0]
    f_base = 920.0 * scale[combo_idx % len(scale)]
    # 1) 晶莹高频音叉主音 + 金属泛音
    ping = (np.sin(2 * np.pi * f_base * t) * np.exp(-t * 24.0) * 0.68 +
            np.sin(2 * np.pi * (f_base * 2.01) * t) * np.exp(-t * 36.0) * 0.44 +
            np.sin(2 * np.pi * (f_base * 3.17) * t) * np.exp(-t * 52.0) * 0.28)
    # 2) 多颗高速溅射玻璃碎片微叮当（错落 5ms~55ms 激发极强真实“碎裂”听感！）
    shards = np.zeros(n, dtype=np.float32)
    for k, (delay_s, f_sh) in enumerate([(0.004, 4120.0), (0.015, 5680.0), (0.029, 3490.0), (0.044, 6420.0), (0.062, 4890.0)]):
        idx0 = sec(delay_s)
        if idx0 < n:
            ts = t[:n - idx0]
            shards[idx0:] += np.sin(2 * np.pi * f_sh * ts) * np.exp(-ts * 45.0) * (0.24 - k * 0.03)
    # 3) 高频玻璃崩裂爆发白噪瞬态 + 低频打击核
    snap = rng.standard_normal(n).astype(np.float32) * np.exp(-t * 48.0) * 0.85
    sos = signal.butter(2, 3200, btype="highpass", fs=SR, output="sos")
    snap = signal.sosfilt(sos, snap).astype(np.float32)
    thump = np.sin(2 * np.pi * (165.0 * np.exp(-t * 18.0) + 52.0) * t) * np.exp(-t * 28.0) * 0.48
    add_buf(buf, (ping + shards + snap + thump).astype(np.float32), t_sec, lv, fi=0.001, fo=0.02, pan=pan, peak_norm=True)


def synth_swoosh(buf: np.ndarray, t_sec: float, dur: float = 0.18, lv: float = -19.0, lr: float = 1.0):
    n = max(16, sec(dur))
    wn = rng.standard_normal(n).astype(np.float32)
    sos = signal.butter(3, [260, 3200], btype="bandpass", fs=SR, output="sos")
    y = signal.sosfilt(sos, wn).astype(np.float32)
    v = np.linspace(0, 1, n, dtype=np.float32)
    env = np.maximum(0.0, np.sin(v * np.pi)) ** 1.35
    add_buf(buf, y * env, t_sec, lv, fi=0.004, fo=0.014, pan=lr * 0.42, peak_norm=True)


def synth_kick(buf: np.ndarray, t_sec: float, dur: float = 0.28, lv: float = -12.0, hz0: float = 185.0, hz1: float = 42.0):
    n = max(16, sec(dur))
    x = np.arange(n, dtype=np.float32) / SR
    y = np.sin(2 * np.pi * (hz1 * x + (hz0 - hz1) * dur * (1 - np.exp(-x * 16 / dur)) / 16)) * np.exp(-x * 6 / dur)
    add_buf(buf, y.astype(np.float32), t_sec, lv, fi=0.001, fo=0.03, pan=0.0, peak_norm=True)


def synth_blade_slash(buf: np.ndarray, t_sec: float, lv: float = -10.0, pan: float = 0.0):
    """V3 极致言刃斩击复合音效：高频冷金属啸叫 + 气浪破空 + V3_SE_302 劈裂脆响 + 次低音冲击！"""
    n = sec(0.24)
    t = np.arange(n, dtype=np.float32) / SR
    # 金属高频下扫泛音
    chirp = np.sin(2 * np.pi * (3800 * t * np.exp(-t * 9.0) + 1200 * t)) * np.exp(-t * 14.0)
    wn = rng.standard_normal(n).astype(np.float32)
    sos = signal.butter(3, [1400, 9000], btype="bandpass", fs=SR, output="sos")
    air = signal.sosfilt(sos, wn).astype(np.float32) * np.exp(-t * 11.0)
    add_buf(buf, (chirp * 0.55 + air * 0.75).astype(np.float32), t_sec - 0.03, lv - 2.0, fi=0.002, fo=0.03, pan=pan, peak_norm=True)
    add_se(buf, "V3_SE_302", t_sec, lv, 0.65, pan=pan)
    synth_kick(buf, t_sec + 0.015, 0.22, lv - 1.5, 210, 46)


def read_looped_v3_bgm(lib: dict, track_key: str, src_sec: float, length_sec: float) -> np.ndarray:
    need = sec(length_sec)
    if need <= 0 or track_key == "silence" or track_key not in lib["bgm"]:
        return np.zeros((max(0, need), 2), dtype=np.float32)
    meta = lib["bgm"][track_key]
    wav_p = DRV3.parent / meta["file"]
    x, r = sf.read(wav_p, dtype="float32", always_2d=True)
    if r != SR:
        x = signal.resample_poly(x, SR, r, axis=0).astype(np.float32)
    ls = sec(meta.get("loop_start") or 2.0)
    le = min(len(x), sec(meta.get("loop_end") or len(x) / SR))
    if le <= ls + SR:
        ls, le = 0, len(x)
    pos = min(sec(src_sec), max(0, le - SR // 4))
    chunks = []
    got = 0
    xfade = min(sec(0.035), (le - ls) // 8)
    first = True
    while got < need:
        seg = x[pos:le] if first else x[ls:le]
        first = False
        take = min(len(seg), need - got)
        piece = seg[:take].copy()
        if chunks and xfade > 4 and len(piece) > xfade and len(chunks[-1]) > xfade:
            fi_w = np.sin(np.linspace(0, np.pi / 2, xfade, dtype=np.float32))[:, None]
            fo_w = np.cos(np.linspace(0, np.pi / 2, xfade, dtype=np.float32))[:, None]
            chunks[-1][-xfade:] = chunks[-1][-xfade:] * fo_w + piece[:xfade] * fi_w
            piece = piece[xfade:]
            got -= xfade
        chunks.append(piece)
        got += len(piece)
    return np.concatenate(chunks, axis=0)[:need]


def apply_lpf_sweep_tail(x: np.ndarray, tail_sec: float = 1.2) -> np.ndarray:
    n_tail = min(len(x), sec(tail_sec))
    if n_tail < 256:
        return x
    y = x.copy()
    seg = y[-n_tail:].copy()
    freqs = np.geomspace(15000.0, 520.0, 8)
    filtered = [seg]
    for fc in freqs[1:]:
        sos = signal.butter(2, fc, btype="lowpass", fs=SR, output="sos")
        filtered.append(signal.sosfilt(sos, seg, axis=0).astype(np.float32))
    prog = np.linspace(0.0, len(filtered) - 1.0001, n_tail, dtype=np.float32)
    idx0 = np.floor(prog).astype(int)
    frac = (prog - idx0)[:, None]
    out_seg = np.empty_like(seg)
    for k in range(len(filtered) - 1):
        m = idx0 == k
        if np.any(m):
            out_seg[m] = filtered[k][m] * (1.0 - frac[m]) + filtered[k + 1][m] * frac[m]
    fade = np.cos(np.linspace(0, np.pi / 2, n_tail, dtype=np.float32))[:, None]
    y[-n_tail:] = out_seg * fade
    return y


def apply_brake_tail(x: np.ndarray, brake_sec: float = 0.20) -> np.ndarray:
    n_b = min(len(x), sec(brake_sec))
    if n_b < 64:
        return x
    y = x.copy()
    sos = signal.butter(2, 680.0, btype="lowpass", fs=SR, output="sos")
    low = signal.sosfilt(sos, y[-n_b:], axis=0).astype(np.float32)
    w = np.linspace(0, 1, n_b, dtype=np.float32)[:, None]
    y[-n_b:] = (y[-n_b:] * (1 - w) + low * w) * ((1 - w) ** 1.8)
    return y


def build_master_mix():
    t_start = time.time()
    lib = json.loads((DRV3 / "audio_library.json").read_text(encoding="utf-8"))
    tl = json.loads((ROOT / "tl_sdra2_native.json").read_text(encoding="utf-8"))
    fps = tl["fps"]
    total_frames = tl["total_frames"]
    total_sec = total_frames / fps
    total_samples = int(round(total_sec * SR))

    print(f"[MIX] Allocating {total_sec:.2f}s ({total_sec/60:.2f} min) 48kHz stereo stems...", flush=True)
    speech = np.zeros((total_samples, 2), dtype=np.float32)
    fx = np.zeros((total_samples, 2), dtype=np.float32)
    bgm = np.zeros((total_samples, 2), dtype=np.float32)
    exec_stem = np.zeros((total_samples, 2), dtype=np.float32)

    for z in tl["shots"]:
        typ = z["typ"]
        t0 = z["f"] / fps
        dur = z["n"] / fps

        if typ == "title_card":
            add_se(fx, "SE-trialstart", t0 + 0.05, -10.5, 2.5)
            synth_swoosh(fx, t0 + 1.4, 0.25, -15.5, 1.0)

        elif typ == "opening_pan":
            # 开场 6.0s 三段精准运镜：
            # 1) 0.00..0.36 正面顺时针甩转 180°；
            # 2) 0.36..0.72 硬切角色背影顺时针 90° + 0.48 卡点爆发「議論開始」光带与主旋律！
            # 3) 0.72..1.00 硬切正面微移 25° + 左侧大号弹仓丝滑滑入机械咔哒音！
            synth_kick(fx, t0 + 0.03, 0.38, -11.5, 130, 38)
            synth_swoosh(fx, t0 + dur * 0.06, 0.95, -11.5, 1.0)
            # 0.36 硬切背面俯角运镜转场脉冲
            add_se(fx, "V3_SE_341", t0 + dur * 0.36, -14.5, 0.45, pan=0.0)
            synth_swoosh(fx, t0 + dur * 0.38, 0.80, -13.0, 1.0)
            # 0.48 精准卡点「議 論 開 始」光带激光爆发 + 主旋律 BGM！
            add_se(fx, "V3_SE_337", t0 + dur * 0.48, -8.2, 2.2)
            add_se(fx, "SE-trialstart", t0 + dur * 0.48, -11.8, 1.8)
            synth_kick(fx, t0 + dur * 0.48, 0.52, -9.2, 205, 40)
            # 0.72 硬切回正面微移 25° + 左侧大号左轮滑入并逐发选出 3 枚初始言弹（同步精准咔哒 + 上膛锁定音！）
            n_pan_f = max(1, z["n"])
            f_seg3 = int(n_pan_f * 0.72)
            n_3 = max(1, n_pan_f - f_seg3)
            step3 = max(10, int(n_3 * 0.22))
            for i_b in range(3):
                bt_3 = t0 + (f_seg3 + 6 + i_b * step3) / fps
                add_se(fx, "V3_SE_300", bt_3, -11.5, 0.32, pan=-0.35 + i_b * 0.12)
                synth_note_shatter(fx, bt_3 + 0.02, combo_idx=i_b + 1, lv=-17.0, pan=-0.18 + i_b * 0.10)
            lk_3 = t0 + (f_seg3 + 6 + 3 * step3) / fps
            add_se(fx, "V3_SE_341", lk_3, -11.0, 0.70, pan=-0.08)

        elif typ == "court":
            ch = z["ch"]
            pan = -0.08 if ch in ("gpt", "so", "yo", "sh") else (0.08 if ch in ("ka", "hi", "mk") else 0.0)
            is_gpt = (ch == "gpt")
            add_voice(speech, z.get("vkey"), t0 + 0.10, lv=-14.6 if z.get("dramatic") else -15.2, pan=pan, is_gpt=is_gpt, text_dur=dur)
            if z.get("changed"):
                synth_swoosh(fx, t0 + 0.02, 0.13, -24.5, 1.0 if (z["ang_to"] > z["ang_from"]) else -1.0)
            if z.get("shake"):
                synth_kick(fx, t0 + 0.02, 0.32, -13.5, 175, 42)
            if z.get("flash"):
                add_se(fx, "V3_SE_341", t0 + 0.02, -16.0, 0.65)
            if z.get("se") in ("SE-chime", "SE-trialstart", "SE-bullet(hit)", "TALK-충격", "TALK-경악", "hanron_kanade"):
                add_se(fx, z["se"], t0 + 0.03, -15.0, 1.4, pan=pan)

        elif typ == "nonstop_intro":
            # 精准卡点左轮转动逐发选出 4 枚言弹 (lf=6, 18, 30, 42 -> 0.20s, 0.60s, 1.00s, 1.40s) + lf=54 (1.80s) 锁定上膛！
            n_bul = min(4, len(z.get("drum_bullets") or [1, 2, 3, 4]))
            for i_s in range(n_bul):
                bt_s = t0 + (6 + i_s * 12) / fps
                add_se(fx, "V3_SE_300", bt_s, -11.5, 0.32, pan=-0.35 + i_s * 0.12)
                synth_note_shatter(fx, bt_s + 0.02, combo_idx=i_s + 1, lv=-16.5, pan=-0.15 + i_s * 0.08)
            lock_t = t0 + (6 + n_bul * 12) / fps
            add_se(fx, "V3_SE_341", lock_t, -10.5, 0.85, pan=-0.10)
            add_se(fx, "V3_SE_302", lock_t + 0.04, -12.0, 0.55, pan=0.05)

        elif typ == "nonstop_stmt":
            ch = z["ch"]
            pan = 0.12 if ch in ("ka", "hi") else -0.06
            add_voice(speech, z.get("vkey"), t0 + 0.08, lv=-14.8, pan=pan, is_gpt=(ch == "gpt"))
            add_se(fx, "V3_SE_300", t0 + 0.04, -17.5, 0.30, pan=-0.2)
            if z.get("weak") and z.get("fire_f", -1) > 0:
                ft = t0 + z["fire_f"] / fps
                add_se(fx, "V3_SE_340", ft - 0.45, -13.5, 0.45, pan=0.0)
                add_se(fx, "V3_SE_302", ft, -9.5, 0.70, pan=-0.1)
                synth_kick(fx, ft, 0.30, -11.0, 210, 44)

        elif typ == "strike_cutin":
            if z["mode"] == "consent":
                add_se(fx, "V3_SE_338", t0 + 0.02, -9.0, 1.8)
                add_se(fx, "V3_SE_342", t0 + 0.18, -11.5, 1.4)
            else:
                add_se(fx, "V3_SE_337", t0 + 0.02, -8.5, 2.4)
                synth_kick(fx, t0 + 0.08, 0.55, -9.5, 195, 38)
            add_voice(speech, z.get("vkey"), t0 + 0.20, lv=-14.2, pan=0.0, is_gpt=True)

        elif typ == "rebuttal_intro":
            add_se(fx, "V3_SE_368", t0, -9.5, 1.2)
            # 叠加原版 SDRA2 音之小路奏标志性反论呼啸气势
            add_se(fx, "hanron_kanade", t0 + 0.05, -15.5, 1.2, pan=0.22)
            synth_swoosh(fx, t0 + 0.15, 0.26, -12.5, 1.0)
            add_se(fx, "V3_SE_341", t0 + 0.45, -12.0, 0.9)
            add_voice(speech, z.get("vkey"), t0 + 0.42, lv=-14.5, pan=0.16, is_gpt=False)

        elif typ == "rebuttal_duel":
            for w in z["waves"]:
                wt = t0 + w["start_f"] / fps
                st = t0 + w["slash_f"] / fps
                add_voice(speech, w.get("vkey"), wt + 0.08, lv=-14.8, pan=0.18, is_gpt=False)
                # 极致言刃斩碎复合音效 + 弱点弹二连交叉斩！
                synth_blade_slash(fx, st, lv=-9.5, pan=-0.05)
                if w["weak"]:
                    synth_blade_slash(fx, st + 0.14, lv=-8.5, pan=0.08)
            ft = t0 + z["win_f"] / fps
            add_se(fx, "V3_SE_337", ft, -8.0, 2.5)
            synth_kick(fx, ft + 0.04, 0.65, -9.0, 205, 36)
            add_voice(speech, z.get("fin_vkey"), ft + 0.22, lv=-14.2, pan=-0.08, is_gpt=True)

        elif typ == "scrum_intro":
            for ti in (0.00, 0.18, 0.36, 0.54):
                synth_kick(fx, t0 + ti, 0.24, -10.5, 195, 45)
            add_se(fx, "V3_SE_368", t0 + 0.85, -9.0, 1.4)
            add_se(fx, "V3_SE_341", t0 + 1.05, -11.5, 1.0)

        elif typ == "scrum_battle":
            for ev in z["events"]:
                et = t0 + ev["start_f"] / fps
                is_left = (ev["side"] == "left")
                add_voice(speech, ev.get("vkey"), et + 0.08, lv=-14.6, pan=(-0.18 if is_left else 0.18), is_gpt=(ev["ch"] == "gpt"))
                if is_left:
                    imp_t = et + ev.get("impact_off", 11) / fps
                    synth_swoosh(fx, et + 0.02, 0.24, -14.0, 1.0)
                    add_se(fx, "V3_SE_337", imp_t, -9.5, 1.4, pan=0.0)
                    synth_kick(fx, imp_t, 0.36, -10.0, 190, 40)
                else:
                    synth_swoosh(fx, et + 0.02, 0.22, -15.5, -1.0)
            rt0 = t0 + z["rush_f"] / fps
            # 2.80s 终极蓝红火箭推力大比拼渐进音效：持续上升 Riser + 加速密集连打推力脉冲 -> 2.80s 顶到屏幕最右尽头核爆「全论破」！
            synth_riser(fx, rt0 + 0.04, 2.72, -10.8, 120.0, 1680.0)
            push_times = [0.05, 0.34, 0.62, 0.88, 1.12, 1.34, 1.54, 1.72, 1.88, 2.02, 2.15, 2.27, 2.38, 2.48, 2.57, 2.65, 2.72]
            for pi_r, pt_r in enumerate(push_times):
                lv_k = -12.8 + pi_r * 0.28
                synth_kick(fx, rt0 + pt_r, 0.18, lv_k, 145 + pi_r * 6, 42)
                add_se(fx, "V3_SE_300", rt0 + pt_r, lv_k - 1.2, 0.14, pan=-0.25 + (pi_r / float(len(push_times))) * 0.55)
            # 2.80s 火箭顶爆屏幕尽头瞬间 -> 核爆级终极全论破击破！
            add_se(fx, "V3_SE_368", rt0 + 2.76, -7.8, 1.1)
            add_se(fx, "V3_SE_337", rt0 + 2.80, -6.8, 2.8)
            add_se(fx, "V3_SE_302", rt0 + 2.81, -7.5, 0.9)
            synth_kick(fx, rt0 + 2.80, 0.75, -7.2, 240, 32)
            add_se(fx, "V3_SE_338", rt0 + 2.92, -8.5, 2.0)

        elif typ == "armament_intro":
            add_se(fx, "V3_SE_368", t0, -9.5, 1.2)
            add_se(fx, "V3_SE_341", t0 + 0.45, -11.5, 1.0)

        elif typ == "armament_play":
            for b_idx, b in enumerate(z["beats"]):
                bt = t0 + b["t"]
                pan_b = -0.22 + b["lane"] * 0.14
                # 每个音符判定命中：强化版水晶碎裂爆音 + 叠加 V3 真实玻璃碎裂瞬态，爽感爆棚！
                synth_note_shatter(fx, bt, combo_idx=b_idx, lv=-8.6, pan=pan_b)
                if b["break_shield"]:
                    add_se(fx, "V3_SE_302", bt, -8.5, 0.65, pan=0.0)
                    add_se(fx, "V3_SE_337", bt + 0.02, -8.8, 1.25, pan=0.0)
                    synth_kick(fx, bt, 0.32, -9.0, 215, 38)
                else:
                    add_se(fx, "V3_SE_300", bt, -11.5, 0.18, pan=pan_b)
                    add_se(fx, "V3_SE_337", bt + 0.008, -15.2, 0.24, pan=pan_b)
            for sh in z["shields"]:
                st = t0 + sh["start_f"] / fps
                add_voice(speech, sh.get("vkey"), st + 0.08, lv=-14.5, pan=0.16, is_gpt=False)
                bt_br = t0 + sh["break_f"] / fps
                add_se(fx, "V3_SE_337", bt_br, -10.5, 1.1, pan=0.0)
                # 阶段升级瞬间融入 SDRA2 原版奏标志性病娇狂笑原声！
                if sh["idx"] == 2:
                    add_se(fx, "voice_kanade_tts3", bt_br + 0.12, -16.5, 2.2, pan=0.20)
            wt = t0 + z["win_f"] / fps
            add_se(fx, "V3_SE_337", wt, -8.0, 2.5)
            synth_kick(fx, wt + 0.04, 0.70, -8.5, 215, 36)
            add_voice(speech, z.get("fin_vkey"), wt + 0.22, lv=-14.2, pan=0.0, is_gpt=True)

        elif typ == "climax_intro":
            add_se(fx, "V3_SE_341", t0 + 0.05, -12.0, 1.1)

        elif typ == "climax_page":
            add_se(fx, "V3_SE_300", t0 + 0.06, -15.5, 0.45)
            add_voice(speech, z.get("vkey"), t0 + 0.18, lv=-14.6, pan=0.0, is_gpt=True)

        elif typ == "climax_reveal":
            add_se(fx, "V3_SE_337", t0 + 0.05, -8.5, 2.4)
            add_se(fx, "V3_SE_338", t0 + 0.35, -10.0, 2.0)
            synth_kick(fx, t0 + 0.08, 0.65, -9.5, 195, 38)

        elif typ == "vote_roulette":
            for ti in range(22):
                add_se(fx, "V3_SE_300", t0 + 0.30 + ti * 0.15, -15.0 + ti * 0.16, 0.18, pan=(-0.3 if ti % 2 == 0 else 0.3))
            add_se(fx, "V3_SE_368", t0 + 4.10, -9.0, 1.2)
            add_se(fx, "V3_SE_340", t0 + 4.85, -11.0, 0.7)
            add_se(fx, "V3_SE_337", t0 + 5.55, -8.0, 2.4)
            synth_kick(fx, t0 + 5.55, 0.65, -9.0, 195, 38)
            add_se(fx, "V3_SE_338", t0 + 6.15, -9.5, 1.8)

        elif typ in ("execution_insert", "vote_insert", "exec_start_insert"):
            ex_wav, ex_sr = sf.read(z["audio_path"], dtype="float32", always_2d=True)
            if ex_sr != SR:
                ex_wav = signal.resample_poly(ex_wav, SR, ex_sr, axis=0).astype(np.float32)
            st = sec(t0)
            take = min(len(ex_wav), total_samples - st)
            gain_db = -1.6 if typ == "execution_insert" else -2.0
            exec_stem[st : st + take] = ex_wav[:take] * lin(gain_db)

        elif typ == "end_card":
            add_se(fx, "SE-chime", t0 + 0.15, -13.0, 3.2)

    # 2. 渲染四语法无缝循环 V3 BGM 轨
    bgm_cues = tl["bgm_cues"]
    print(f"[MIX] Rendering {len(bgm_cues)} smooth V3 BGM segments...", flush=True)
    for ci, cue in enumerate(bgm_cues):
        f0 = cue["f"]
        f1 = bgm_cues[ci + 1]["f"] if ci + 1 < len(bgm_cues) else total_frames
        next_trans = bgm_cues[ci + 1]["trans"] if ci + 1 < len(bgm_cues) else "fade_clean"
        t0_s = f0 / fps
        dur_s = (f1 - f0) / fps
        if dur_s <= 0.05 or cue["track"] == "silence":
            continue
        extra_tail = 1.25 if next_trans == "lpf_sweep" else (0.22 if next_trans == "brake_cut" else 0.6)
        raw_b = read_looped_v3_bgm(lib, cue["track"], cue.get("src_s", 0.0), dur_s + extra_tail)
        if len(raw_b) == 0:
            continue
        raw_b *= lin(cue.get("vol_db", -16.5)) / (rms(raw_b) + 1e-6)
        fi_s = 0.08 if cue["trans"] in ("brake_cut", "tier_sync") else 0.70
        ni = min(len(raw_b), sec(fi_s))
        if ni > 2:
            raw_b[:ni] *= np.sin(np.linspace(0, np.pi / 2, ni, dtype=np.float32))[:, None]
        if next_trans == "lpf_sweep":
            raw_b = apply_lpf_sweep_tail(raw_b, tail_sec=1.25)
        elif next_trans == "brake_cut":
            raw_b = apply_brake_tail(raw_b[: sec(dur_s)], brake_sec=0.20)
            add_se(fx, "V3_SE_368", f1 / fps - 0.04, -14.5, 0.8)
        elif next_trans == "tier_sync":
            no = min(len(raw_b), sec(0.18))
            raw_b = raw_b[: sec(dur_s + 0.16)]
            raw_b[-no:] *= np.cos(np.linspace(0, np.pi / 2, no, dtype=np.float32))[:, None]
        else:
            no = min(len(raw_b), sec(0.95))
            raw_b[-no:] *= np.cos(np.linspace(0, np.pi / 2, no, dtype=np.float32))[:, None]

        st = sec(t0_s)
        take = min(len(raw_b), total_samples - st)
        bgm[st : st + take] += raw_b[:take]

    # 3. Mid-Side 人声频段闪避（全员 272 条人声清晰通透，BGM 自动在说话时平滑退让 5-7 dB！）
    hop = 480
    n_hops = total_samples // hop
    sp_env = np.sqrt(np.mean(speech[: n_hops * hop].reshape(n_hops, hop, 2) ** 2, axis=(1, 2)) + 1e-10)
    sp_env = ndimage.gaussian_filter1d(sp_env, sigma=8)
    duck_db = np.clip((20.0 * np.log10(sp_env + 1e-9) + 34.0) * (-0.36), -7.2, 0.0)
    duck_gain = np.interp(np.arange(total_samples), np.arange(n_hops) * hop, 10.0 ** (duck_db / 20.0)).astype(np.float32)

    mid = (bgm[:, 0] + bgm[:, 1]) * 0.5
    side = (bgm[:, 0] - bgm[:, 1]) * 0.5
    bgm_ducked = np.stack([mid * duck_gain + side * (0.55 + 0.45 * duck_gain),
                           mid * duck_gain - side * (0.55 + 0.45 * duck_gain)], axis=1)

    # 4. 合并母带 + 宽带柔和限幅
    master = speech + fx + bgm_ducked + exec_stem
    peak = float(np.abs(master).max())
    if peak > 0.90:
        master = np.tanh(master * (0.92 / peak) * 1.08) * 0.92
    out_wav = CACHE / "mix_sdra2_native.wav"
    sf.write(out_wav, master, SR, subtype="PCM_16")
    print(f"[MIX] Master WAV ready -> {out_wav} ({out_wav.stat().st_size//1024//1024} MB, peak={np.abs(master).max():.3f}, rms={rms(master):.3f}) in {time.time()-t_start:.1f}s")


if __name__ == "__main__":
    build_master_mix()
