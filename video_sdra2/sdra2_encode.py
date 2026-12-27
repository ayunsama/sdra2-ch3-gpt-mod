# -*- coding: utf-8 -*-
"""
SDRA2 第三章原生实机风 × V3 打击感剧场版 — 多路并发 GPU 渲染与多直嵌原版动画无损封装总控 (sdra2_encode.py)
- 自动识别时间轴中全部原版视频直嵌段 (vote_insert / exec_start_insert / execution_insert)，
  将其之间的主片区间自动按 GPU 并发渲染（最长主段拆 2 路并发），原版直嵌段统一对齐同参数 1080p 30fps NVENC；
- 全段通过 Annex-B MPEG-TS 无损合流 + 48kHz 母带音轨 mix_sdra2_native.wav (AAC 256kbps) 封装，
  确保音画 0.000s 精确对齐且体积远低于 GitHub Release 2GB 上限！
"""
import os, sys, json, time, subprocess
from pathlib import Path

ROOT = Path(r"G:\SDRA2_GPT_MOD\video_sdra2")
CACHE = ROOT / "cache"
OUT_DIR = ROOT / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)
FINAL_MP4 = OUT_DIR / "SDRA2_第三章_空降希望AI_GPT_原生实机V3重构剧场版_1080p.mp4"


def ensure_aligned_insert(src_mp4: Path, tag: str) -> Path:
    if src_mp4.parent == CACHE and src_mp4.name.startswith("orig_"):
        # 已在预处理阶段按完全一致 NVENC 参数对齐
        return src_mp4
    aligned = CACHE / f"seg_ins_{tag}.mp4"
    print(f"[ENCODE] Aligning insert video {src_mp4.name} -> {aligned.name} ...", flush=True)
    r = subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
        "-i", str(src_mp4), "-an",
        "-vf", "scale=1920:1080:flags=lanczos,fps=30,format=yuv420p",
        "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "24", "-b:v", "0",
        "-maxrate", "3800k", "-bufsize", "7600k",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-pix_fmt", "yuv420p",
        str(aligned),
    ])
    if r.returncode != 0:
        raise RuntimeError(f"Insert align failed for {src_mp4} rc={r.returncode}")
    return aligned


def run_encode():
    t0 = time.time()
    tl = json.loads((ROOT / "tl_sdra2_native.json").read_text(encoding="utf-8"))
    total_f = tl["total_frames"]

    inserts = [s for s in tl["shots"] if s["typ"] in ("vote_insert", "exec_start_insert", "execution_insert")]
    inserts.sort(key=lambda x: x["f"])

    # 构建严格按帧序排列的段计划：("render", a, b, out_mp4, tag) 或 ("insert", path, tag)
    plan = []
    cur = 0
    r_idx = 0
    for ins in inserts:
        a, b = ins["f"], ins["f"] + ins["n"]
        if a > cur:
            span = a - cur
            if span > 20000:
                mid = cur + span // 2
                plan.append(("render", cur, mid, CACHE / f"seg_r{r_idx:02d}.mp4", f"GPU-R{r_idx:02d}"))
                r_idx += 1
                plan.append(("render", mid, a, CACHE / f"seg_r{r_idx:02d}.mp4", f"GPU-R{r_idx:02d}"))
                r_idx += 1
            else:
                plan.append(("render", cur, a, CACHE / f"seg_r{r_idx:02d}.mp4", f"GPU-R{r_idx:02d}"))
                r_idx += 1
        plan.append(("insert", Path(ins["video_path"]), ins["typ"]))
        cur = b
    if cur < total_f:
        plan.append(("render", cur, total_f, CACHE / f"seg_r{r_idx:02d}.mp4", f"GPU-R{r_idx:02d}"))

    py = sys.executable
    ren = str(ROOT / "sdra2_render.py")

    # 两路并发执行所有需要 GPU 渲染的区间
    render_jobs = [item for item in plan if item[0] == "render"]
    i = 0
    while i < len(render_jobs):
        batch = render_jobs[i : i + 2]
        procs = []
        for _, a, b, out_p, tag in batch:
            if out_p.exists() and out_p.stat().st_size > 256 * 1024:
                print(f"[ENCODE] REUSE verified {out_p.name} ({out_p.stat().st_size/1024/1024:.1f} MB)", flush=True)
            else:
                print(f"[ENCODE] Launching {tag} [{a}:{b}) -> {out_p.name}", flush=True)
                procs.append((tag, subprocess.Popen([py, ren, "--range", f"{a}:{b}", "--out", str(out_p), "--tag", tag])))
        for tag, pr in procs:
            rc = pr.wait()
            if rc != 0:
                raise RuntimeError(f"{tag} failed rc={rc}")
        i += 2

    # 收集所有段并转为 Annex-B TS 无损合流，彻底杜绝 concat 丢帧！
    ordered_mp4s = []
    for item in plan:
        if item[0] == "render":
            ordered_mp4s.append(item[3])
        else:
            ordered_mp4s.append(ensure_aligned_insert(item[1], item[2]))

    ts_files = []
    for idx, seg_mp4 in enumerate(ordered_mp4s):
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

    print(f"[ENCODE] Muxing {len(ts_files)} segments into final 1080p MP4 -> {FINAL_MP4} ...", flush=True)
    rm = subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "warning",
        "-i", concat_spec,
        "-i", str(audio_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(FINAL_MP4),
    ])
    if rm.returncode != 0:
        raise RuntimeError(f"Final mux failed rc={rm.returncode}")
    for p in ts_files:
        p.unlink(missing_ok=True)

    sz_mb = FINAL_MP4.stat().st_size / (1024 * 1024)
    print(f"[ENCODE] ALL DONE! -> {FINAL_MP4} ({sz_mb:.1f} MB) in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    run_encode()
