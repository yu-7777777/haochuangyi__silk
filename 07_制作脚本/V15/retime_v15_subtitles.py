from pathlib import Path
import re

from edit_v15 import FPS, SECTIONS
from restore_loom_line import LOOM_AUDIO_START

FOLDER = Path(__file__).resolve().parent
CUE = re.compile(r'(\d\d:\d\d:\d\d,\d{3})\s+-->\s+(\d\d:\d\d:\d\d,\d{3})')


def seconds(code):
    hour, minute, second, millis = map(int, re.split('[:,]', code))
    return hour * 3600 + minute * 60 + second + millis / 1000


def timecode(value):
    millis = round(value * 1000)
    total_seconds, millis = divmod(millis, 1000)
    minutes, second = divmod(total_seconds, 60)
    hour, minute = divmod(minutes, 60)
    return f'{hour:02}:{minute:02}:{second:02},{millis:03}'


def map_time(value):
    output_time = 0.0
    for start, end, speed in SECTIONS:
        output_duration = round((end - start) / speed) / FPS
        if value < start / FPS:
            return output_time
        if value <= end / FPS:
            return output_time + min(output_duration, (value - start / FPS) / speed)
        output_time += output_duration
    return output_time


def update(match):
    start, end = map(seconds, match.groups())
    if abs(start - 125.060) < 0.01:
        # Match the intact audio line placed at the first frame of the loom.
        loom = map_time(3013 / FPS)
        start, end = loom + start - LOOM_AUDIO_START, loom + end - LOOM_AUDIO_START
    else:
        start, end = map_time(start), map_time(end)
    return f'{timecode(start)} --> {timecode(end)}'


if __name__ == '__main__':
    original = (FOLDER / 'Silk-v14.srt').read_text(encoding='utf-8-sig')
    (FOLDER / 'Silk-v15.srt').write_text(CUE.sub(update, original), encoding='utf-8')
    print(f'Duration: {map_time(195):.3f}s')
