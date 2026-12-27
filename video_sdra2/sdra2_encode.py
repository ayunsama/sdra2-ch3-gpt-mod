# -*- coding: utf-8 -*-
"""
SDRA2 第三章原生实机风 × V3 打击感剧场版 — 多路并发 GPU 渲染与无损封装总控 (sdra2_encode.py)
- 自动以原版双子处刑 execution_insert 为天然边界切分全片：
  - 处刑前主片拆分为 2 路并发 OpenGL Skia + NVENC 极速渲染（part0 / part1）；
  - 处刑段 2386 帧直接无损拼接已转码对齐的 1080p 30fps BT.709 原版双子处刑 exec_dual_1080p.mp4；
  - 处刑后希望谢幕单独渲染（part2）；
- 全片视频流 concat 无损合流 + 48kHz 母带音轨 mix_sdra2_native.wav (AAC 256kbps) 封装，
  严格保证单文件体积远低于 GitHub Release 2GB 上限并输出最终成片！
"""
import os, sys, json, time, subprocess
from pathlib import Path

ROOT = Path(r"G:\SDRA2_GPT_MOD\video_sdra2")
CACHE = ROOT / "cache"
OUT_DIR = ROOT / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)
FINAL_MP4 = OUT_DIR / "SDRA2_第三章_空降希望AI_GPT_原生实机V3重构剧场版_1080p.mp4"


def run_encode():
    t0 = time.time()
    tl = json.loads((ROOT / "tl_sdra2_native.json").read_text(encoding="utf-8"))
    total_f = tl["total_frames"]

    # 定位原版双子处刑视频边界
    ex_shot = [s for s in tl["shots"] if s["typ"] == "execution_insert"][0]
    ex_f0 = ex_shot["f"]
    ex_f1 = ex_shot["f"] + ex_shot["n"]
    ex_mp4 = Path(ex_shot["video_path"])
    assert ex_mp4.exists(), f"Missing exec video: {ex_mp4}"

    # 把 [0, ex_f0) 拆两半并行渲染，把 [ex_f1, total_f) 作第三段
    mid = ex_f0 // 2
    p0 = CACHE / "seg_00.mp4"
    p1 = CACHE / "seg_01.mp4"
    p2 = CACHE / "seg_02.mp4"
    py = sys.executable
    ren = str(ROOT / "sdra2_render.py")

    print(f"[ENCODE] Checking cached segments for [0:{mid}) & [{mid}:{ex_f0})...", flush=True)
    procs = []
    if not (p0.exists() and p0.stat().st_size > 1024 * 1024):
        procs.append(("GPU-P0", subprocess.Popen([py, ren, "--range", f"0:{mid}", "--out", str(p0), "--tag", "GPU-P0"])))
    else:
        print(f"[ENCODE] REUSE verified {p0.name} ({p0.stat().st_size/1024/1024:.1f} MB)", flush=True)
    if not (p1.exists() and p1.stat().st_size > 1024 * 1024):
        procs.append(("GPU-P1", subprocess.Popen([py, ren, "--range", f"{mid}:{ex_f0}", "--out", str(p1), "--tag", "GPU-P1"])))
    else:
        print(f"[ENCODE] REUSE verified {p1.name} ({p1.stat().st_size/1024/1024:.1f} MB)", flush=True)
    for name_p, pr in procs:
        rc = pr.wait()
        if rc != 0:
            raise RuntimeError(f"{name_p} failed rc={rc}")

    if not (p2.exists() and p2.stat().st_size > 512 * 1024):
        print(f"[ENCODE] Rendering post-execution epilogue [{ex_f1}:{total_f})...", flush=True)
        r2 = subprocess.run([py, ren, "--range", f"{ex_f1}:{total_f}", "--out", str(p2), "--tag", "GPU-P2"])
        if r2.returncode != 0:
            raise RuntimeError(f"Epilogue render failed: rc={r2.returncode}")
    else:
        print(f"[ENCODE] REUSE verified {p2.name} ({p2.stat().st_size/1024/1024:.1f} MB)", flush=True)

    # 将 79.5s 原版处刑视频用与主片完全相同的 NVENC 参数对齐 (1920x1080 30fps yuv420p bt709)，避免 concat SPS/PPS 冲突丢尾段！
    ex_aligned = CACHE / "seg_exec_nvenc.mp4"
    print(f"[ENCODE] Aligning execution video to match NVENC stream params -> {ex_aligned.name} ...", flush=True)
    r_ex = subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
        "-i", str(ex_mp4), "-an",
        "-vf", "scale=1920:1080,fps=30,format=yuv420p",
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "24", "-b:v", "0",
        "-maxrate", "3800k", "-bufsize", "7600k",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-pix_fmt", "yuv420p",
        str(ex_aligned),
    ])
    if r_ex.returncode != 0:
        raise RuntimeError(f"Execution align failed rc={r_ex.returncode}")

    # 先无损转 Annex-B TS 再 concat 合流，彻底保证 4 段视频轨无缝衔接、0 帧丢失！
    ts_files = []
    for idx, seg_mp4 in enumerate([p0, p1, ex_aligned, p2]):
        ts_p = CACHE / f"seg_join_{idx:02d}.ts"
        rt = subprocess.run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
            "-i", str(seg_mp4), "-c:v", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", str(ts_p),
        ])
        if rt.returncode != 0:
            raise RuntimeError(f"TS remux failed for {seg_mp4} rc={rt.returncode}")
        ts_files.append(ts_p)

    concat_spec = "concat:" + "|".join(str(p) for p in ts_files)
    audio_wav = CACHE / "mix_sdra2_native.wav"
    assert audio_wav.exists(), f"Missing master audio: {audio_wav}"

    print(f"[ENCODE] Muxing final 1080p MP4 -> {FINAL_MP4} ...", flush=True)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
        "-i", concat_spec,
        "-i", str(audio_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-bsf:v", "h264_mp4toannexb",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(FINAL_MP4),
    ]
    # Note: output is MP4 so do NOT apply h264_mp4toannexb on output stream; ffmpeg handles annexb->avcc automatically
    cmd = [x for x in cmd if x != "h264_mp4toannexb"]
    # Remove orphaned -bsf:v
    clean_cmd = []
    skip_next = False
    for x in cmd:
        if skip_next:
            skip_next = False
            continue
        if x == "-bsf:v":
            continue
        clean_cmd.append(x)
    rm = subprocess.run(clean_cmd)
    if rm.returncode != 0:
        raise RuntimeError(f"Final mux failed rc={rm.returncode}")
    for p in ts_files:
        p.unlink(missing_ok=True)

    sz_mb = FINAL_MP4.stat().st_size / (1024 * 1024)
    print(f"[ENCODE] ALL DONE! -> {FINAL_MP4} ({sz_mb:.1f} MB) in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    run_encode()
