from pathlib import Path
import argparse
import os
import subprocess

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
SCRIPT = "后来，织机停了。蓝鸟也不见了。直到两张残锦的图一点点对齐，她才看清……原来，那只鸟一直在等它。"
STYLES = {
    "D": (
        19,
        "A warm Mandarin Chinese male film narrator, early thirties. Intimate, medium-low register, "
        "telling a story softly to one person. Pause after the loom falls silent; drop into a quiet, "
        "genuine sense of loss. Let his voice brighten gently as the birds meet again. Natural breaths and cadence."
    ),
    "E": (
        73,
        "A Mandarin Chinese male dramatic actor in his forties, with a gently textured, lower voice. "
        "Begin as a private memory. Hold a full beat of silence between the stopped loom and the missing bird. "
        "Speak the last sentence with quiet surprise, relief and a smile in the voice. Convincing everyday phrasing."
    ),
}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*", default=list(STYLES))
    args = parser.parse_args()
    cache = ROOT / "offline-cache"
    for name in args.names:
        seed, instruct = STYLES[name]
        unprocessed = f"{name}-raw.wav"
        command = [
            str(cache / "bin" / "qwen-tts.exe"),
            "--model", "offline-cache/models/qwen-talker-1.7b-voicedesign-Q4_K_M.gguf",
            "--codec", "offline-cache/models/qwen-tokenizer-12hz-BF16.gguf",
            "--device", "CPU", "--lang", "Chinese", "--instruct", instruct,
            "--seed", str(seed), "--max-new", "360", "-o", unprocessed,
        ]
        with (ROOT / f"{name}-synthesis.log").open("wb") as log:
            subprocess.run(command, cwd=ROOT, input=SCRIPT.encode("utf-8"), stdout=log, stderr=log,
                           env={**os.environ, "QWENTTS_N_THREADS": "6"}, check=True)
        subprocess.run(
            [imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-v", "error", "-y",
             "-i", unprocessed, "-af", "loudnorm=I=-18:TP=-2:LRA=9", "-ar", "48000",
             "-b:a", "160k", f"Silk-Chinese-{name}.mp3"], cwd=ROOT, check=True,
        )
        print(f"{name} rendered", flush=True)
