import argparse
import concurrent.futures
import os
from pathlib import Path
import re
import subprocess
import wave

ROOT = Path(__file__).resolve().parent
CHARACTER = (
    "A warm, understated British English male screen actor in his late thirties, "
    "with a medium-low voice and a light natural grain. Intimate close-mic storytelling, "
    "as if speaking to one person in the room. Conversational phrasing, clear speech, "
    "and natural breaths. Keep the accent, timbre, and character of the voice consistent."
)
GENTLE = "Observe the scene with quiet curiosity. Give the concrete imagery a little space."
MOTIONS = {
    1: "A quiet, sudden interruption. Stress snapped softly.",
    2: "Gently curious, as if noticing the empty space for the first time.",
    3: "Start in a hush and brighten a little as the second bird appears.",
    4: "A flash of surprise and forward motion, still speaking naturally.",
    5: "Warm recollection. The sound of the looms feels close and familiar.",
    6: "Let the bells catch his attention, then settle as A-Ling puts down the shuttle.",
    10: "Brief tension in the opening and a quieter sense of loss in the last phrase.",
    12: "An understated moment of wonder.",
    16: "Quietly moved by the two women's connection. Ease into the last word.",
    19: "A sense of forward flow and fresh air. Keep it conversational.",
    20: "Ask a real, open question. Let the thought breathe.",
    21: "Drop your voice and pace. Brief hesitation after Then. Let silent settle quietly.",
    22: "Sad but restrained. The second sentence should feel more fragile.",
    23: "An unsettled pause between the first sentence and the genuine question.",
    24: "Speak with the clarity of a sudden realization, from concern to tenderness.",
    25: "Grounded and focused, describing what she does with quiet purpose.",
    26: "A hint of hope at the arrival of the photograph, with a gentle lift.",
    27: "Start softly, then let quiet relief and warmth enter at met again.",
    29: "A warm sense of connection across time.",
    30: "Small, affectionate delight. Underplay the moment.",
    31: "A gentle, hopeful farewell. Let still bloom carry the feeling.",
}


def read_subtitles(path):
    cues = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").strip()):
        number, times, chinese, *english = block.splitlines()
        i = int(number)
        if i != 7:
            cues.append((i, " ".join(english).replace("’", "'")))
    return cues


def synthesize(task, cache, workers):
    number, text = task
    output = ROOT / "english-cues" / f"ryan-{number:02}.wav"
    if output.is_file():
        with wave.open(str(output)) as wav:
            if wav.getnframes() > 3000:
                return
    command = [
        str(cache / "bin" / "qwen-tts.exe"),
        "--model", "models/qwen-talker-1.7b-voicedesign-Q4_K_M.gguf",
        "--codec", "models/qwen-tokenizer-12hz-BF16.gguf",
        "--device", "CPU", "--lang", "English", "--instruct",
        f"{CHARACTER} {MOTIONS.get(number, GENTLE)}",
        "--seed", "19", "--max-new", "166",
    ]
    log_path = ROOT / "english-cues" / f"cue-{number:02}.log"
    part = output.with_suffix(".part")
    command.extend(("-o", os.path.relpath(part, cache)))
    with log_path.open("wb") as log:
        subprocess.run(
            command, input=text.encode("utf-8"), cwd=cache,
            stdout=log, stderr=log, check=True,
            env={**os.environ, "QWENTTS_N_THREADS": str(max(1, 4 // workers))},
        )
    with wave.open(str(part)) as wav:
        if wav.getnframes() <= 3000 or wav.getframerate() != 24000:
            raise RuntimeError(f"Invalid audio on cue {number}")
    part.replace(output)
    print(f"Cue {number:02} generated", flush=True)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("subtitles", type=Path)
    args.add_argument("cache", type=Path)
    args.add_argument("--workers", default=2, type=int)
    args.add_argument("--only", nargs="+", type=int)
    config = args.parse_args()
    (ROOT / "english-cues").mkdir(exist_ok=True)
    first = {21: 0, 23: 1, 27: 2, 31: 3}
    items = [x for x in read_subtitles(config.subtitles) if not config.only or x[0] in config.only]
    items.sort(key=lambda x: first.get(x[0], 4 + x[0]))
    with concurrent.futures.ThreadPoolExecutor(max_workers=config.workers) as pool:
        list(pool.map(lambda cue: synthesize(cue, config.cache.resolve(), config.workers), items))

