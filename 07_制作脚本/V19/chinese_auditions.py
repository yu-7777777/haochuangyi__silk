import argparse
import asyncio
from pathlib import Path
import subprocess
import tempfile

import edge_tts
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
ROOT = Path(__file__).resolve().parent
SPEAKERS = (
    ("A-Yunxi", "zh-CN-YunxiNeural", -2, -1),
    ("B-Yunjian", "zh-CN-YunjianNeural", -4, -4),
    ("C-Yunyang", "zh-CN-YunyangNeural", -5, -2),
)
BEATS = (
    ("沈织翻过那匹古锦。背面，一只鸟望着一处空白。", 0, 1, 0.42),
    ("一千多年前，长安。阿绫把一只飞鸟，织进了锦里。", 1, 2, 0.32),
    ("", 0, 0, 0.72),
    ("后来，织机停了。那只蓝鸟呢？", -8, -6, 0.80),
    ("两张残锦的扫描图慢慢对齐。蓝鸟，又见到了金鸟。", 0, 3, 0.53),
    ("一千年过去，锦上的花，还在开。", -5, -1, 0.33),
)


def ffmpeg(*args, cwd=None):
    subprocess.run(
        [FFMPEG, "-nostdin", "-v", "error", "-y", *map(str, args)],
        cwd=cwd,
        check=True,
    )


async def audition(name, speaker, rate_offset, pitch_offset, aling):
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        path = Path(temp)
        segments = []
        for number, (script, rate, pitch, pause) in enumerate(BEATS):
            output = f"part-{number:02}.wav"
            if script:
                mp3 = path / f"line-{number:02}.mp3"
                for attempt in range(3):
                    try:
                        voice = edge_tts.Communicate(
                            script, speaker,
                            rate=f"{rate + rate_offset:+d}%",
                            pitch=f"{pitch + pitch_offset:+d}Hz",
                        )
                        await voice.save(str(mp3))
                        break
                    except Exception:
                        if attempt == 2:
                            raise
                        await asyncio.sleep(2 * (attempt + 1))
                ffmpeg("-i", mp3, "-af", f"apad=pad_dur={pause}", "-ar", 48000, "-ac", 1, path / output)
            else:
                # Use Aling's original un-narrated stem from the V14 project.
                ffmpeg(
                    "-ss", "36.28", "-t", "3.30", "-i", aling,
                    "-af", f"afade=t=in:d=0.04,afade=t=out:st=3.2:d=0.10,apad=pad_dur={pause}",
                    "-ar", 48000, "-ac", 1, path / output,
                )
            segments.append(f"file '{output}'")
        (path / "parts.txt").write_text("\n".join(segments) + "\n", encoding="ascii")
        ffmpeg(
            "-f", "concat", "-safe", 0, "-i", "parts.txt",
            "-af", "loudnorm=I=-18:TP=-2:LRA=10", "-ar", 48000, "-b:a", "160k",
            ROOT / f"Silk-Chinese-{name}.mp3", cwd=path,
        )
        print(f"Finished {name}", flush=True)


async def main(aling):
    await asyncio.gather(*(audition(*config, aling.resolve()) for config in SPEAKERS))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("aling_stem", type=Path)
    args = parser.parse_args()
    asyncio.run(main(args.aling_stem))
