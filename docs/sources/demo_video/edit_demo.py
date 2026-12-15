"""Lay the voices on the soundtrack of the recorded demo, cut the waits, export MP4 (T27).

Usage (after ``record_demo.py``)::

    python docs/sources/demo_video/edit_demo.py outputs/demo_video outputs/real_voices others/demo_video.mp4

The browser is recorded without sound. Each voice is placed on the soundtrack at the moment its
button was pressed (loudness-normalised), so it is heard while the site shows it as speaking.
When the recognisers needed longer than the voice lasts, the wait between the end of the voice
and the answer is removed, so the answer appears as the voice ends. The export is 1280x800 at
24 frames per second. Uses ffmpeg (and ffprobe) from the system.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

LEAD = 0.18   # seconds between pressing a voice and its first sound (the page loads the clip first)
TAIL = 0.45   # seconds kept after the voice before the answer appears

raw, clips_dir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
ev = json.loads((raw / "events.json").read_text(encoding="utf-8"))
ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
if ffmpeg is None or ffprobe is None:
    raise SystemExit("ffmpeg and ffprobe are needed (brew install ffmpeg / apt install ffmpeg)")


def seconds_of(path: Path) -> float:
    """The length of an audio or video file in seconds."""
    done = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                          check=True, capture_output=True, text=True)
    return float(done.stdout.strip())


# the parts of the recording that are kept, and where each voice starts in the edited video
segments, voice_at, cursor, kept = [], [], ev["start"] - 0.1, 0.0
for clip in ev["clips"]:
    heard = clip["pressed"] + LEAD + seconds_of(clips_dir / clip["file"]) + TAIL
    cut_from = min(heard, clip["answered"])
    segments.append((cursor, cut_from))
    voice_at.append(kept + (clip["pressed"] + LEAD - cursor))
    kept += cut_from - cursor
    cursor = max(cut_from, clip["answered"] - 0.05)
segments.append((cursor, ev["end"] + 0.4))
total = kept + segments[-1][1] - segments[-1][0]
print(f"{len(segments)} segments, {total:.1f} s; voices at " + ", ".join(f"{t:.1f}" for t in voice_at), flush=True)

video = "".join(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}];" for i, (a, b) in enumerate(segments))
video += ("".join(f"[v{i}]" for i in range(len(segments)))
          + f"concat=n={len(segments)}:v=1:a=0,scale=1280:800:flags=lanczos[vout];")
audio = "".join(f"[{i + 1}:a]aresample=48000,loudnorm=I=-16:TP=-1.5,aresample=48000,adelay={int(t * 1000)}:all=1[a{i}];"
                for i, t in enumerate(voice_at))
audio += ("".join(f"[a{i}]" for i in range(len(voice_at)))
          + f"amix=inputs={len(voice_at)}:normalize=0:duration=longest,apad=whole_dur={total:.3f},atrim=0:{total:.3f}[aout]")
inputs = ["-i", ev["video"]]
for clip in ev["clips"]:
    inputs += ["-i", str(clips_dir / clip["file"])]
subprocess.run([ffmpeg, "-y", "-loglevel", "error", *inputs, "-filter_complex", video + audio,
                "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "27",
                "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "96k", "-ac", "1",
                "-movflags", "+faststart", str(out)], check=True, timeout=900)
print(out, f"{seconds_of(out):.1f} s, {out.stat().st_size / 1e6:.2f} MB")
