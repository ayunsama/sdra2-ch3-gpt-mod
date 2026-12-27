# -*- coding: utf-8 -*-
"""
使用本机 IndexTTS-2.5（第1组清冷知性御姐基准参考音色）
为魔改剧本全部 GPT 台词批量生成带 8 维情绪微调的纯正日语配音，
经 FFmpeg 标准化为 -14 LUFS 的高质量 .ogg 写入游戏 Audio\SE 目录。
"""
import os, sys, time, subprocess

sys.path.insert(0, r"G:\SDRA2_GPT_MOD\tools")
from ch3_gpt_script import EMO, get_gpt_voice_items

sys.path.insert(0, r"F:\index-tts")
os.chdir(r"F:\index-tts")
from indextts.infer_v2_5 import IndexTTS2

REF_WAV = r"G:\SDRA2_GPT_MOD\voice_audition\01_清冷知性御姐_希望AI_line1.wav"
WAV_DIR = r"G:\SDRA2_GPT_MOD\voices_ja_wav"
OGG_DIR = r"G:\SDRA2_GPT_MOD\game\Audio\SE"
os.makedirs(WAV_DIR, exist_ok=True)
os.makedirs(OGG_DIR, exist_ok=True)

items = get_gpt_voice_items()
print(f"Total GPT Japanese voice lines to synthesize: {len(items)}", flush=True)

t0 = time.time()
print("Loading IndexTTS-2.5...", flush=True)
tts = IndexTTS2(
    cfg_path=r"F:\index-tts\checkpoints\config.yaml",
    model_dir=r"F:\index-tts\checkpoints",
    use_bf16=True,
    use_cuda_kernel=False,
)
print(f"IndexTTS-2.5 ready in {time.time()-t0:.1f}s", flush=True)

for i, (vid, ja_text, emo_key) in enumerate(items, 1):
    wav_p = os.path.join(WAV_DIR, f"{vid}.wav")
    ogg_p = os.path.join(OGG_DIR, f"{vid}.ogg")
    if os.path.exists(ogg_p) and os.path.getsize(ogg_p) > 4096:
        print(f"[{i:02d}/{len(items)}] SKIP existing {vid}.ogg", flush=True)
        continue
    evec, alpha = EMO[emo_key]
    t1 = time.time()
    tts.infer(
        spk_audio_prompt=REF_WAV,
        text=ja_text,
        output_path=wav_p,
        lang="JA",
        emo_vector=evec,
        emo_alpha=alpha,
        verbose=False,
        max_text_tokens_per_segment=100,
    )
    # Convert to clean RPG Maker VX Ace OGG Vorbis with gentle loudness boost & trim silence
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", wav_p,
        "-af", "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-48dB,loudnorm=I=-13.5:TP=-1.5:LRA=7",
        "-c:a", "libvorbis", "-q:a", "6", "-ar", "44100",
        ogg_p,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed on {vid}: {r.stderr}")
    print(f"[{i:02d}/{len(items)}] OK {vid}.ogg [{emo_key}] ({os.path.getsize(ogg_p)//1024}KB, {time.time()-t1:.1f}s)", flush=True)

print(f"ALL {len(items)} JAPANESE VOICES SYNTHESIZED IN {time.time()-t0:.1f}s!", flush=True)
