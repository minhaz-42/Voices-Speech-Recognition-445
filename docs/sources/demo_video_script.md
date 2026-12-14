# Demo video: how it is made (T27, one minute)

`others/demo_video.mp4` (58.2 s, 1280×800, 0.8 MB) is a screen recording of **Earshot**, the demo website (`python app.py`). It is played in the one-minute video slot of the final presentation.

## What the video shows

| Time | On screen | Caption |
|---|---|---|
| 0–5 s | Start page: the three recognisers and their accuracy on unseen speakers | What Earshot is; the test clips are system text-to-speech voices |
| 5–20 s | Three English voices (US, UK, India), one command each. The detected command appears in large type, with Whisper's transcript and the answer of each model | Voice, accent and the sentence spoken |
| 20–43 s | "Any language" switched on, then Spanish, German, Bengali and Chinese (Mandarin). Whisper's language guess and its English translation are shown above the models' answers | Voice, language, the sentence and its meaning |
| 43–47 s | The table "Voices in this session": every clip, what Whisper heard, the detected command | 7 voices, 5 languages |
| 47–50 s | Waveform, log-mel spectrogram and MFCCs of the last clip | What the models receive |
| 50–55 s | Accuracy of every run on unseen speakers | Whisper, fine-tuned wav2vec 2.0 and Random Forest |
| 55–58 s | Same chart | Totals of the clip check, repository address |

Every voice is heard on the soundtrack while its answer appears. The few seconds the models need on a CPU are cut out.

## What is real and what is not

- The site, the models and every answer are real: nothing on screen is typed in or staged. The numbers in the captions are read from the repository while recording (the accuracies from `results/`, the totals from `results/demo_voices/system_voices.csv`).
- **The voices are synthetic.** They are the text-to-speech voices that come with macOS (`say`), not recordings of people and not dataset audio; the datasets' licences do not allow publishing their audio. The first caption of the video says so.
- The expected command of every clip was written down in `demo_video/make_voices.py` before any model heard it. The check of all 14 clips is in `results/demo_voices/system_voices.csv`; the video shows 7 of them.
- The video cannot disagree with that table: the site sends an uploaded file to the models unchanged, so they receive the same samples as `app.py --check-list`, and `record_demo.py` compares every answer on screen with the table and stops if one differs.
- "Any language" is a demo feature: Whisper translates the speech to English and the English text is matched to the 50 commands. It is not part of the evaluated pipeline, and Whisper's language guess can be wrong for a clip of one second (it calls the Bengali clip Hindi and still finds the right command).

## Re-record it

After new results are merged, or to change the clips:

```bash
pip install playwright && python -m playwright install ffmpeg        # once; Chrome must be installed
python docs/sources/demo_video/make_voices.py outputs/demo_voices          # the 14 test clips (macOS)
python app.py --check-list outputs/demo_voices/clips.csv --whisper --device cpu \
    --out results/demo_voices/system_voices.csv                      # what every recogniser answers
python app.py --port 7863                                            # in a second terminal; wait until Whisper is "ready"
python docs/sources/demo_video/record_demo.py http://127.0.0.1:7863/ outputs/demo_video outputs/demo_voices
python docs/sources/demo_video/edit_demo.py outputs/demo_video outputs/demo_voices others/demo_video.mp4
```

Which clips are shown is the list `SHOWN` at the top of `record_demo.py`; how long each answer stays is `HOLD`. Keep the result under 60 s.

## Use our own voices instead

1. Each member records a few commands as WAV files (phone or laptop, a quiet room, one command per file), in English or in Bangla.
2. Put the files in one folder with a `clips.csv` like the one `make_voices.py` writes: columns `file, name, voice, language, mode, spoken, expected, meaning`. `mode` is `english`, or `any` for another language; `expected` is the phrase ID (the list is on the site under *Commands*); `meaning` is the English meaning of a non-English sentence.
3. Put the `name` values into `SHOWN` in `record_demo.py`, change the first caption (it says the clips are system voices), and run the last four commands above with that folder instead of `outputs/demo_voices`.

Recordings of the members are personal data: they stay out of git (`*.wav` is ignored). Only the finished video is committed.

## Show it live instead

`python app.py`, open the address it prints, press the red button and speak. Chrome asks once for the microphone. The first start downloads Whisper (about 1 GB).
