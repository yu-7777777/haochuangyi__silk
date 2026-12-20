import argparse
import csv
from pathlib import Path
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
from scipy.io.wavfile import write

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "V16"))
from generate_ryan import read_cues
from edit_v17 import CUTS

RATE = 48000
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def decode(path, channels, audio_filter=None, start=None, duration=None):
    args = [FFMPEG, "-v", "error", "-nostdin"]
    if start is not None:
        args.extend(("-ss", f"{start:.9f}"))
    if duration is not None:
        args.extend(("-t", f"{duration:.9f}"))
    args.extend(("-i", str(path), "-vn"))
    if audio_filter:
        args.extend(("-af", audio_filter))
    args.extend(("-ar", str(RATE), "-ac", str(channels), "-f", "f32le", "-"))
    return np.frombuffer(subprocess.check_output(args), dtype=np.float32).reshape(-1, channels).copy()


def fade_edges(samples, millis_in, millis_out):
    lead = min(len(samples), int(RATE * millis_in / 1000))
    tail = min(len(samples), int(RATE * millis_out / 1000))
    if lead:
        samples[:lead] *= np.linspace(0, 1, lead)[:, None]
    if tail:
        samples[-tail:] *= np.linspace(1, 0, tail)[:, None]


def trim_leading_and_trailing(samples):
    audible = np.flatnonzero(np.abs(samples[:, 0]) > 0.006)
    if not len(audible):
        raise ValueError("Silent narration cue")
    start = max(0, audible[0] - int(0.045 * RATE))
    end = min(len(samples), audible[-1] + int(0.08 * RATE))
    return samples[start:end].copy(), start / RATE, end / RATE


def fit_voice(path, window):
    samples, start, end = trim_leading_and_trailing(decode(path, 1))
    speed = max(1, (len(samples) / RATE) / window)
    if speed > 1.012:
        samples = decode(
            path, 1,
            f"atrim=start={start:.9f}:end={end:.9f},asetpts=PTS-STARTPTS,atempo={speed:.6f}",
        )
        if len(samples) > round((window + 0.025) * RATE):
            raise ValueError(f"Line exceeds its available window: {path}")
    rms = float(np.sqrt(np.mean(samples**2)))
    samples *= min(0.112 / max(rms, 0.001), 0.77 / max(np.max(np.abs(samples)), 0.001))
    fade_edges(samples, 12, 24)
    return samples, speed


def build_bed(path, edit_script_dir, frames):
    # Bring the clean score from the earlier cut onto the V15 edit.
    sys.path.insert(0, str(edit_script_dir))
    from edit_v15 import FPS, SECTIONS
    chunks = []
    for start, end, speed in SECTIONS:
        out_frames = round((end - start) / speed)
        count = round(out_frames * RATE / FPS)
        chunk = decode(
            path, 2, f"atempo={speed}",
            start=start / FPS, duration=(end - start) / FPS,
        )
        chunk = np.pad(chunk[:count], ((0, max(0, count - len(chunk))), (0, 0)))
        fade_edges(chunk, 15, 15)
        chunks.append(chunk)
    score = np.concatenate(chunks)
    kept = []
    cursor = 0
    for start, end in CUTS:
        kept.append(score[cursor:round(start * RATE)].copy())
        cursor = round(end * RATE)
    kept.append(score[cursor:].copy())
    for chunk in kept:
        fade_edges(chunk, 14, 14)
    score = np.concatenate(kept)
    return np.pad(score[:frames], ((0, max(0, frames - len(score))), (0, 0)))


def mix(args):
    import cv2
    video = cv2.VideoCapture(str(args.video))
    duration = video.get(cv2.CAP_PROP_FRAME_COUNT) / video.get(cv2.CAP_PROP_FPS)
    video.release()
    duration -= sum(end - start for start, end in CUTS)
    frame_count = round(duration * RATE)
    cues = read_cues(args.subtitles)
    bed = build_bed(args.music, args.edit_scripts, frame_count)
    bed *= 0.037 / max(float(np.sqrt(np.mean(bed**2))), 0.001)
    voice = np.zeros((frame_count, 1), dtype=np.float32)
    duck = np.ones(frame_count, dtype=np.float32)

    with (args.output.parent / "Silk-v17-ryan-timing.csv").open("w", newline="", encoding="utf-8") as report:
        rows = csv.writer(report)
        rows.writerow(("cue", "start", "end", "tempo", "dialogue"))
        for index, cue in enumerate(cues):
            next_start = cues[index + 1].start if index + 1 < len(cues) else duration
            stop = min(cue.end + 0.42, next_start - 0.16)
            samples, speed = fit_voice(args.cues / f"ryan-{cue.number:02}.mp3", stop - cue.start)
            start = round(cue.start * RATE)
            end = start + len(samples)
            voice[start:end] += samples
            duck[start:end] = np.minimum(duck[start:end], 0.53)
            ramp = round(0.12 * RATE)
            approach = max(0, start - ramp)
            release = min(frame_count, end + ramp)
            duck[approach:start] = np.minimum(duck[approach:start], np.linspace(1, 0.53, start - approach))
            duck[end:release] = np.minimum(duck[end:release], np.linspace(0.53, 1, release - end))
            rows.writerow((cue.number, f"{start / RATE:.3f}", f"{end / RATE:.3f}", f"{speed:.3f}", cue.english))

    # Briefly lower the score where the story says the loom falls silent.
    silence = cues[20]
    for left, right, levels in (
        (silence.start - 0.25, silence.start, (1, 0.22)),
        (silence.start, silence.end, (0.22, 0.22)),
        (silence.end, silence.end + 0.4, (0.22, 1)),
    ):
        lo, hi = round(left * RATE), round(right * RATE)
        duck[lo:hi] *= np.linspace(*levels, hi - lo)

    full_mix = voice + bed * duck[:, None]
    peak = float(np.max(np.abs(full_mix)))
    if peak > 0.93:
        full_mix *= 0.93 / peak
    args.output.parent.mkdir(parents=True, exist_ok=True)
    write(args.output, RATE, (np.clip(full_mix, -1, 1) * 32767).astype(np.int16))
    print(f"{len(cues)} cues; {duration:.3f}s; output {args.output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("video", "subtitles", "music", "cues", "edit_scripts", "output"):
        parser.add_argument(name, type=Path)
    mix(parser.parse_args())


