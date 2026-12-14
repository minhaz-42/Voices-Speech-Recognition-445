"""Cut the processing waits out of the recorded demo, lay the test clips on the soundtrack, export MP4 (T27).

Usage (after ``record_demo.py``)::

    python docs/sources/demo_video/edit_demo.py outputs/demo_video outputs/demo_voices others/demo_video.mp4

For every clip, the part of the recording between "the voice has been heard" and "the answer is
on screen" (the models computing, a few seconds on a CPU) is removed, so the answer appears as
the voice ends. Each clip is loudness-normalised and placed at the moment it was uploaded.
The export (1280x800, 20 frames per second) keeps the text sharp at a little over 1 MB.
Uses ffmpeg from the system, or the one that comes with ``imageio-ffmpeg``.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

LEAD = 0.30   # as in record_demo.py: seconds between the upload and the first sound
TAIL = 0.25   # seconds kept after the voice before the answer appears

raw, clips_dir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
ev = json.loads((raw / "events.json").read_text(encoding="utf-8"))
ffmpeg = shutil.which("ffmpeg")
if ffmpeg is None:
    import imageio_ffmpeg

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

# the parts of the recording that are kept, and where each clip starts in the edited video
segments, voice_at, cursor, kept = [], [], ev["start"] - 0.1, 0.0
for clip in ev["clips"]:
    heard = clip["uploaded"] + LEAD + clip["seconds"] + TAIL
    cut_from = min(heard, clip["answered"])
    segments.append((cursor, cut_from))
    voice_at.append(kept + (clip["uploaded"] + LEAD - cursor))
    kept += cut_from - cursor
    cursor = max(cut_from, clip["answered"] - 0.05)
segments.append((cursor, ev["end"] + 0.4))
total = kept + segments[-1][1] - segments[-1][0]
print(f"{len(segments)} segments, {total:.1f} s; voices at " + ", ".join(f"{t:.1f}" for t in voice_at), flush=True)

video = "".join(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}];" for i, (a, b) in enumerate(segments))
video += "".join(f"[v{i}]" for i in range(len(segments))) + f"concat=n={len(segments)}:v=1:a=0[vout];"
audio = "".join(f"[{i + 1}:a]aresample=48000,loudnorm=I=-16:TP=-1.5,aresample=48000,adelay={int(t * 1000)}:all=1[a{i}];"
                for i, t in enumerate(voice_at))
audio += ("".join(f"[a{i}]" for i in range(len(voice_at)))
          + f"amix=inputs={len(voice_at)}:normalize=0:duration=longest,apad=whole_dur={total:.3f},atrim=0:{total:.3f}[aout]")
inputs = ["-i", ev["video"]]
for clip in ev["clips"]:
    inputs += ["-i", str(clips_dir / clip["file"])]
subprocess.run([ffmpeg, "-y", "-loglevel", "error", *inputs, "-filter_complex", video + audio,
                "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "29",
                "-pix_fmt", "yuv420p", "-r", "20", "-c:a", "aac", "-b:a", "64k", "-ac", "1",
                "-movflags", "+faststart", str(out)], check=True, timeout=600)
print(out, f"{out.stat().st_size / 1e6:.2f} MB")
