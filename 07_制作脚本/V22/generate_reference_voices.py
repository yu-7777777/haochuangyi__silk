import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import shutil
import subprocess
import wave

ROOT = Path(__file__).resolve().parent
REFERENCES = {
    "zh": ("mandarin-D", "Chinese"),
    "en": ("english-016", "English"),
}


def read_lines(path):
    lines = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").strip()):
        number, _times, mandarin, *english = block.splitlines()
        number = int(number)
        if number != 7:
            lines.append((number, mandarin, " ".join(english)))
    return lines


def render(job, cache, workers):
    language, cue, text = job
    basename, spoken_language = REFERENCES[language]
    folder = ROOT / f"{language}-cues"
    folder.mkdir(exist_ok=True)
    output = folder / f"ryan-{cue:02}.wav"
    if output.exists():
        with wave.open(str(output)) as f:
            if f.getnframes() > 3000:
                return
    if language == "en" and cue == 3:
        shutil.copy2(ROOT / "reference" / "english-016.wav", output)
        print("en 03: original reference take retained", flush=True)
        return
    reference = ROOT / "reference" / basename
    part = output.with_suffix(".part")
    argv = [
        str(cache / "bin" / "qwen-tts.exe"),
        "--model", "models/qwen-talker-0.6b-base-Q4_K_M.gguf",
        "--codec", "models/qwen-tokenizer-12hz-BF16.gguf",
        "--device", "CPU", "--lang", spoken_language,
        "--ref-wav", os.path.relpath(reference.with_suffix(".wav"), cache),
        "--ref-text", os.path.relpath(reference.with_suffix(".txt"), cache),
        "--seed", "19", "--max-new", "145", "-o", os.path.relpath(part, cache),
    ]
    with (folder / f"cue-{cue:02}.log").open("wb") as log:
        subprocess.run(argv, cwd=cache, input=text.encode("utf-8"), stdout=log, stderr=log, check=True,
                       env={**os.environ, "QWENTTS_N_THREADS": str(max(2, 4//workers))})
    with wave.open(str(part)) as f:
        if f.getnframes() < 3000 or f.getframerate() != 24000:
            raise RuntimeError(f"Invalid duration or sample rate for {language} {cue}")
    part.replace(output)
    print(f"{language} {cue:02}: ready", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("subtitles", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--only", nargs="+", type=int)
    args = parser.parse_args()
    pairs = read_lines(args.subtitles)
    order = {21: 0, 23: 1, 27: 2, 31: 3}
    pairs.sort(key=lambda x: order.get(x[0], 4 + x[0]))
    jobs = [(language, cue, script) for cue, zh, en in pairs if not args.only or cue in args.only
            for language, script in [("zh", zh), ("en", en)]]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(lambda job: render(job, args.cache.resolve(), args.workers), jobs))
