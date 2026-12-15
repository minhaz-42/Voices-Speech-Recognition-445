"""Lay the voices and the voice-over on the soundtrack of the recorded demo, cut the waits, export MP4 (T27).

Usage (after ``record_demo.py``)::

    python docs/sources/demo_video/edit_demo.py outputs/demo_video outputs/real_voices others/demo_video.mp4

The browser is recorded without sound. Each real voice is placed on the soundtrack at the
moment its button was pressed, and each line of the voice-over at the moment it was started,
so the voice-over and the real voices never overlap. The real voices are loudness-normalised one
by one; the voice-over gets one gain for all its lines, measured over the whole of it. When the
recognisers needed longer than a voice lasts, the wait between the end of the voice and the
answer is removed, so the answer appears as the voice ends. The last picture is held until the
video is ``LENGTH`` seconds long: the course asks for a one-minute video. The export is
1280x800 at 24 frames per second. Uses ffmpeg (and ffprobe) from the system.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

LEAD = 0.18     # seconds between pressing a voice and its first sound (the page loads the clip first)
TAIL = 0.45     # seconds kept after the voice before the answer appears
LENGTH = 59.5   # seconds: the video is filled up to this length and must not be longer than a minute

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


# the parts of the recording that are kept
segments, cursor = [], ev["start"] - 0.1
for clip in ev["clips"]:
    heard = clip["pressed"] + LEAD + seconds_of(clips_dir / clip["file"]) + TAIL
    cut_from = min(heard, clip["answered"])
    segments.append((cursor, cut_from))
    cursor = max(cut_from, clip["answered"] - 0.05)
segments.append((cursor, ev["end"] + 0.4))
total = sum(b - a for a, b in segments)


def edited(moment: float) -> float:
    """A moment of the recording as a moment of the edited video."""
    at = 0.0
    for a, b in segments:
        if moment <= b:
            return at + max(0.0, moment - a)
        at += b - a
    return at


def narration_gain(files: list[Path], target: float = -16.0) -> float:
    """The gain in dB that brings the voice-over as a whole to ``target`` LUFS."""
    if not files:
        return 0.0
    inputs = [arg for file in files for arg in ("-i", str(file))]
    joined = "".join(f"[{i}:a]" for i in range(len(files))) + f"concat=n={len(files)}:v=0:a=1,loudnorm=print_format=json"
    done = subprocess.run([ffmpeg, "-hide_banner", "-nostats", *inputs, "-filter_complex", joined, "-f", "null", "-"],
                          capture_output=True, text=True, check=True)
    measured = json.loads(done.stderr[done.stderr.rindex("{"):done.stderr.rindex("}") + 1])
    return target - float(measured["input_i"])


# every sound, where it starts in the edited video and how it is levelled
lines = ev.get("narration", [])
gain = narration_gain([raw / line["file"] for line in lines])
sounds = [(clips_dir / clip["file"], edited(clip["pressed"] + LEAD), "loudnorm=I=-16:TP=-1.5") for clip in ev["clips"]]
sounds += [(raw / line["file"], edited(line["at"]), f"volume={gain:.2f}dB") for line in lines]
if total > 60.0:
    raise SystemExit(f"the video would be {total:.1f} s long: show fewer voices or shorten the voice-over (one minute at most)")
length = max(total, LENGTH)
print(f"{len(segments)} segments, {total:.1f} s of recording, filled up to {length:.1f} s; "
      f"{len(ev['clips'])} voices and {len(ev.get('narration', []))} lines of voice-over ({ev.get('narrator', 'no voice-over')})",
      flush=True)

video = "".join(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}];" for i, (a, b) in enumerate(segments))
video += ("".join(f"[v{i}]" for i in range(len(segments)))
          + f"concat=n={len(segments)}:v=1:a=0,scale=1280:800:flags=lanczos,"
            f"tpad=stop_mode=clone:stop_duration={max(0.0, length - total):.3f}[vout];")
# a silent track of the full length comes first, so the soundtrack starts with the picture and
# every sound sits at its own moment (without it the mix would start at the first real voice)
audio = f"anullsrc=channel_layout=mono:sample_rate=48000,atrim=0:{length:.3f}[base];"
audio += "".join(f"[{i + 1}:a]aresample=48000,{level},aresample=48000,aformat=channel_layouts=mono,"
                 f"adelay={int(t * 1000)}:all=1[a{i}];" for i, (_, t, level) in enumerate(sounds))
audio += ("[base]" + "".join(f"[a{i}]" for i in range(len(sounds)))
          + f"amix=inputs={len(sounds) + 1}:normalize=0:duration=first,atrim=0:{length:.3f}[aout]")
inputs = ["-i", ev["video"]]
for path, _, _ in sounds:
    inputs += ["-i", str(path)]
subprocess.run([ffmpeg, "-y", "-loglevel", "error", *inputs, "-filter_complex", video + audio,
                "-map", "[vout]", "-map", "[aout]", "-t", f"{length:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", "27",
                "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", "-b:a", "112k", "-ac", "1",
                "-movflags", "+faststart", str(out)], check=True, timeout=900)
print(out, f"{seconds_of(out):.1f} s, {out.stat().st_size / 1e6:.2f} MB")
