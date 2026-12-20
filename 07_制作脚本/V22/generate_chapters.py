import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import subprocess
import wave

from generate_reference_voices import REFERENCES, ROOT, read_lines

GROUPS = ((1, 2, 3, 4, 5, 6), (8, 9, 10, 11, 12), (13, 14, 15, 16, 17),
          (18, 19, 20, 21, 22, 23), (24, 25, 26, 27, 28), (29, 30, 31))


def episode(job, cache, workers):
    language, group, texts = job
    stem, spoken_language = REFERENCES[language]
    output_dir = ROOT / "chapter-voices" / language
    output_dir.mkdir(exist_ok=True, parents=True)
    name = f"{group[0]:02}-{group[-1]:02}"
    out_path = output_dir / f"{name}.wav"
    if out_path.is_file():
        with wave.open(str(out_path)) as audio:
            if audio.getnframes() > 24000:
                return
    part = out_path.with_suffix(".part")
    ref = ROOT / "reference" / stem
    argv = [
        str(cache / "bin" / "qwen-tts.exe"), "--device", "CPU", "--lang", spoken_language,
        "--model", "models/qwen-talker-0.6b-base-Q4_K_M.gguf", "--codec", "models/qwen-tokenizer-12hz-BF16.gguf",
        "--ref-wav", os.path.relpath(ref.with_suffix(".wav"), cache),
        "--ref-text", os.path.relpath(ref.with_suffix(".txt"), cache),
        "--seed", "19", "--max-new", "480", "-o", os.path.relpath(part, cache),
    ]
    lead = " ".join(texts) if language == "en" else "".join(texts)
    with out_path.with_suffix(".log").open("wb") as log:
        subprocess.run(argv, cwd=cache, input=lead.encode("utf-8"), stdout=log, stderr=log, check=True,
                       env={**os.environ, "QWENTTS_N_THREADS": str(max(2, 4//workers))})
    with wave.open(str(part)) as audio:
        if audio.getnframes() < 24000 or audio.getframerate() != 24000:
            raise ValueError(f"Chapter read failed: {language} {name}")
    part.replace(out_path)
    print(f"{language} chapter {name} rendered", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("subtitles", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    pairs = read_lines(args.subtitles)
    mapping = {number: (zh, en) for number, zh, en in pairs}
    jobs = [(lang, group, [mapping[i][index] for i in group])
            for group in GROUPS for index, lang in enumerate(("zh", "en"))]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(lambda job: episode(job, args.cache.resolve(), args.workers), jobs))
