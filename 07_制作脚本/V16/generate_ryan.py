import argparse
import asyncio
from dataclasses import dataclass
from pathlib import Path
import re

import edge_tts


VOICE = "en-GB-RyanNeural"
# Cues start with curiosity, settle into loss, and open back up at the reunion.
PERFORMANCE = {
    1: ("-3%", "-3Hz"), 3: ("-3%", "+2Hz"), 7: ("-4%", "+2Hz"),
    10: ("+4%", "+1Hz"), 15: ("+0%", "+2Hz"), 16: ("-3%", "+2Hz"),
    20: ("-4%", "-1Hz"), 21: ("-13%", "-8Hz"), 22: ("-7%", "-5Hz"),
    23: ("-7%", "-3Hz"), 24: ("-4%", "-2Hz"), 26: ("+0%", "+2Hz"),
    27: ("-3%", "+4Hz"), 29: ("-4%", "+2Hz"), 30: ("-2%", "+4Hz"),
    31: ("-7%", "+0Hz"),
}


@dataclass
class Cue:
    number: int
    start: float
    end: float
    english: str


def seconds(timecode):
    hour, minute, second, millis = map(int, re.split(r"[:,]", timecode))
    return hour * 3600 + minute * 60 + second + millis / 1000


def read_cues(subtitles):
    cues = []
    for block in re.split(r"\n\s*\n", subtitles.read_text(encoding="utf-8-sig").strip()):
        number, times, chinese, *english = block.splitlines()
        start, end = map(seconds, times.split(" --> "))
        cues.append(Cue(int(number), start, end, " ".join(english)))
    return cues


async def synthesize(cue, destination, limiter):
    rate, pitch = PERFORMANCE.get(cue.number, ("+0%", "+0Hz"))
    text = cue.english
    # Punctuation controls the delivery of the spoken question.
    if cue.number == 23:
        text = "The ring broke in two. Where was the blue bird?"
    output = destination / f"ryan-{cue.number:02}.mp3"
    async with limiter:
        for attempt in range(4):
            try:
                await edge_tts.Communicate(text, VOICE, rate=rate, pitch=pitch).save(str(output))
                if not output.stat().st_size:
                    raise ValueError(f"Empty cue {cue.number}")
                print(f"Cue {cue.number} ready", flush=True)
                return
            except Exception:
                if attempt == 3:
                    raise
                await asyncio.sleep(1.5 * (attempt + 1))


async def main(subtitles, destination):
    destination.mkdir(parents=True, exist_ok=True)
    limiter = asyncio.Semaphore(4)
    await asyncio.gather(*(synthesize(cue, destination, limiter) for cue in read_cues(subtitles)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("subtitles", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    asyncio.run(main(args.subtitles, args.destination))
