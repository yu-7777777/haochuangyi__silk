import argparse
import importlib.util
from pathlib import Path
import sys
import subprocess
import zipfile

import numpy as np
from scipy.io.wavfile import write

ROOT = Path(__file__).resolve().parent


def load_previous_mixer(path):
    spec = importlib.util.spec_from_file_location("v17_mixer", path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    spec.loader.exec_module(module)
    return module


def get_stems(project, output):
    """Read only the production archive's original dialogue, music and effects."""
    output.mkdir(exist_ok=True, parents=True)
    if project.is_dir():
        return {"bed": project / "bed.wav", "effects": project / "effects.wav", "aling": project / "aling.wav"}
    result = {}
    with zipfile.ZipFile(project) as archive:
        for target, options in {
            "bed": ("music-fx.wav", "bed.wav"),
            "effects": ("effects.wav",),
            "aling": ("aling.wav",),
        }.items():
            for basename in options:
                names = [name for name in archive.namelist() if Path(name).name == basename]
                if not names:
                    continue
                result[target] = output / basename
                result[target].write_bytes(archive.read(names[0]))
                print(f"{target}: {names[0]}", flush=True)
                break
    return result


def original_dialogue(source, output, mixer):
    # V14 audio.py's original Aling processing, with no new synthesis.
    r = mixer.RATE
    voice = mixer.decode(source, 1, "atempo=1.111111,highpass=f=85")[:round(13.5*r)]
    t = np.arange(len(voice)) / r
    voice *= np.interp(t,[0,.45,5.8,6.05,8.88,9.2,13,13.5],[0,.65,.82,1,1,.86,.76,0])[:, None]
    voice *= np.interp(t,[0,5.82,6.01,7.64,7.92,8.48,8.69,9.07,9.53,13.5],[.91,.91,1.39,1.39,.93,1.,1.27,1.24,.59,.55])[:, None]
    track = np.zeros((195*r,1), dtype=np.float32)
    start = round(30.5*r)
    track[start:start+len(voice)] = voice
    write(output, r, (np.clip(track, -1, 1)*32767).astype(np.int16))
    return output


def write_track(path, rate, audio):
    write(path, rate, (np.clip(audio, -1, 1)*32767).astype(np.int16))


def fit_performance(source, window, mixer):
    """Keep expressive pauses when space permits. Shorten quiet gaps before speeding speech up."""
    clean, _, _ = mixer.trim_leading_and_trailing(mixer.decode(source, 1))
    r = mixer.RATE
    if len(clean) / r > 1.12 * window:
        step = round(0.01 * r)
        envelope = np.sqrt(np.mean(clean[:len(clean)//step*step].reshape(-1, step)**2, axis=1))
        quiet = np.flatnonzero(envelope < 0.004)
        runs = np.split(quiet, np.flatnonzero(np.diff(quiet) > 1) + 1)
        limit = round(window * 1.09 * r)
        kept = []
        last = 0
        excess = max(0, len(clean)-limit)
        for run in runs:
            if not len(run) or not excess:
                continue
            length = len(run) * step
            removable = min(excess, max(0, length - round(0.26 * r)))
            if removable < round(0.07 * r):
                continue
            center = (int(run[0]) + int(run[-1])) * step // 2
            a = center - removable // 2
            b = a + removable
            kept.append(clean[last:a])
            last = b
            excess -= removable
        kept.append(clean[last:])
        clean = np.concatenate(kept)
    if len(clean) / r > window * 1.012:
        speed = (len(clean) / r) / window
        raw = subprocess.check_output(
            [mixer.FFMPEG, "-nostdin", "-v", "error", "-f", "f32le", "-ar", str(r), "-ac", "1",
             "-i", "pipe:0", "-af", f"atempo={speed:.7f}", "-f", "f32le", "-"],
            input=clean.astype(np.float32).tobytes(),
        )
        clean = np.frombuffer(raw, dtype=np.float32).reshape(-1, 1).copy()
        if len(clean) > round((window + 0.04)*r):
            raise ValueError(f"Line exceeds its available window: {source}")
    else:
        speed = 1.0
    rms = float(np.sqrt(np.mean(clean**2)))
    clean *= min(0.112 / max(rms, 0.001), 0.77 / max(np.max(np.abs(clean)), 0.001))
    mixer.fade_edges(clean, 12, 24)
    return clean, speed


def assemble(args, stems):
    mixer = load_previous_mixer(args.previous_mixer.resolve())
    rate = mixer.RATE
    frames = round(args.duration * rate)
    source_score = mixer.build_bed(stems["bed"], args.v15_scripts.resolve(), frames)
    effects = mixer.build_bed(stems["effects"], args.v15_scripts.resolve(), frames)
    if "aling" not in stems:
        stems["aling"] = original_dialogue(args.aling_source, args.output / "Aling-v14-original.wav", mixer)
    aling = mixer.build_bed(stems["aling"], args.v15_scripts.resolve(), frames)
    speech = np.zeros((frames, 1), dtype=np.float32)
    duck = np.ones(frames, dtype=np.float32)
    cues = mixer.read_cues(args.subtitles)
    for index, cue in enumerate(cues):
        if cue.number == 7:
            continue
        ceiling = cues[index + 1].start if index + 1 < len(cues) else args.duration
        # Leave the young character's line isolated from the English narration.
        if cue.number == 6:
            ceiling = min(ceiling, 33.24)
        right = min(cue.end + 0.42, ceiling - 0.16)
        generated = args.ryan / f"ryan-{cue.number:02}.wav"
        retake = args.output / "retakes" / "english-cues" / generated.name
        if retake.is_file():
            generated = retake
        untouched, _, _ = mixer.trim_leading_and_trailing(mixer.decode(generated, 1))
        if len(untouched) / rate > 1.12 * (right - cue.start) and cue.number != 6:
            # Use a nearby quiet gap for a long performance instead of rushing the words.
            right = min(cue.end + 1.15, ceiling - 0.18)
        samples, speed = fit_performance(generated, right - cue.start, mixer)
        print(f"Cue {cue.number:02}: atempo={speed:.3f}", flush=True)
        start = round(cue.start * rate)
        stop = start + len(samples)
        speech[start:stop] += samples
        shoulder = round(0.14 * rate)
        pre = max(0, start - shoulder)
        end = min(frames, stop + shoulder)
        duck[start:stop] = np.minimum(duck[start:stop], 0.68)
        duck[pre:start] = np.minimum(duck[pre:start], np.linspace(1, 0.68, start - pre))
        duck[stop:end] = np.minimum(duck[stop:end], np.linspace(0.68, 1, end - stop))
    # The original score has its own printed ducking beneath Aling, when bed.wav is used.
    if stems["bed"].name != "bed.wav":
        lo, hi = round(33.0 * rate), round(36.65 * rate)
        duck[lo:hi] *= 0.85
    speech_stereo = speech + aling
    scene_sound = source_score * duck[:, None] + effects
    full = speech_stereo + scene_sound
    # Follow V14's conservative headroom without changing phrase-by-phrase balance.
    peak = np.max(np.abs(full), axis=1, keepdims=True)
    full *= np.minimum(1, 0.93 / np.maximum(peak, 0.001))
    write_track(args.output / "Silk-v22-dialogue.wav", rate, speech_stereo)
    write_track(args.output / "Silk-v22-mix.wav", rate, full)
    print(f"Aling peak={np.abs(aling).max():.4f}; Foley peak={np.abs(effects).max():.4f}; mix={frames/rate:.3f}s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("project", "subtitles", "ryan", "aling_source", "v15_scripts", "previous_mixer", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--duration", type=float, default=183.45)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    assemble(args, get_stems(args.project, args.output / "v14-stems"))







