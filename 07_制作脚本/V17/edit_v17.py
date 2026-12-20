from pathlib import Path
import re
import subprocess
import sys

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
CUTS = ((28.85433, 32.10433), (87.27300, 89.02300))
CUE = re.compile(r"(\d\d:\d\d:\d\d,\d{3}) --> (\d\d:\d\d:\d\d,\d{3})")
OVERLAYS = {6: (28.85, 33.14), 15: (84.02, 87.16)}


def seconds(code):
    hour, minute, second, ms = map(int, re.split(r"[:,]", code))
    return hour * 3600 + minute * 60 + second + ms / 1000


def mapped(t):
    return t - sum(max(0, min(t, end) - start) for start, end in CUTS)


def format_time(t, ass=False):
    units = 100 if ass else 1000
    whole, frac = divmod(round(t * units), units)
    minutes, second = divmod(whole, 60)
    hour, minute = divmod(minutes, 60)
    if ass:
        return f"{hour}:{minute:02}:{second:02}.{frac:02}"
    return f"{hour:02}:{minute:02}:{second:02},{frac:03}"


def subtitles(path):
    lines = path.read_text(encoding="utf-8-sig").strip()
    blocks = []
    ass = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1920",
        "PlayResY: 1080",
        "[V4+ Styles]",
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        "Style: Chinese,SimSun,40,&H00E4EBEE,&H00E4EBEE,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,60,60,52,1",
        "Style: English,Georgia,27,&H00E4EBEE,&H00E4EBEE,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,60,60,14,1",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for block in re.split(r"\n\s*\n", lines):
        number, times, chinese, english = block.splitlines()
        match = CUE.fullmatch(times)
        start, end = [mapped(seconds(code)) for code in match.groups()]
        if int(number) in OVERLAYS:
            start, end = OVERLAYS[int(number)]
            for style, text in [("Chinese", chinese), ("English", english)]:
                ass.append(f"Dialogue: 0,{format_time(start, True)},{format_time(end, True)},{style},,0,0,0,,{text}")
        blocks.append(f"{number}\n{format_time(start)} --> {format_time(end)}\n{chinese}\n{english}")
    (ROOT / "Silk-v17.srt").write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    (ROOT / "replacement-captions.ass").write_text("\n".join(ass) + "\n", encoding="utf-8-sig")


def render_video(source):
    # One extra time-base tick of tolerance removes the first shuttle frame.
    select = "+".join(f"between(t,{start-0.000025},{end-0.000025})" for start, end in CUTS)
    shift = "+".join(f"{end-start:.9f}*gte(T,{end-0.000025})" for start, end in CUTS)
    mask = "+".join(f"between(t,{start-0.015},{end+0.015})" for start, end in OVERLAYS.values())
    graph = (
        f"select='not({select})',setpts='PTS-({shift})/TB',"
        f"drawbox=x=0:y=972:w=iw:h=ih-972:color=black:t=fill:enable='{mask}',"
        "subtitles=replacement-captions.ass"
    )
    subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-v", "warning", "-y", "-threads", "4",
         "-i", str(source), "-an", "-vf", graph, "-vsync", "vfr", "-c:v", "libx264",
         "-threads:v", "7", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
         "-colorspace", "bt709", "-video_track_timescale", "24000",
         "-progress", "video-progress.txt", "Silk-v17-video.mp4"],
        cwd=ROOT, check=True,
    )


if __name__ == "__main__":
    subtitles(Path(sys.argv[2]))
    render_video(Path(sys.argv[1]).resolve())
