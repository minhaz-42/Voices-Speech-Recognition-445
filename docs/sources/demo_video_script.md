# Demo video: how it is made (T27, one minute)

`others/demo_video.mp4` (56.8 s, 1280×800, 1.7 MB, with sound) is a screen recording of **Earshot**, the demo website (`python app.py`). It is played in the one-minute video slot of the final presentation.

## What the video shows

| Time | On screen | Caption |
|---|---|---|
| 0–4 s | Start page: the headline and the three steps (a voice speaks, three recognisers listen, the command appears) | Earshot listens to a voice and tells which of 50 smart-home commands was said |
| 4–7 s | The three numbered panels: 1 the voices, 2 what Earshot heard, 3 what each recogniser answered | The voices are real people, not our team and not from our training data; where the recordings come from |
| 7–27 s | Four real people, one command each. The voice is heard, then the detected command appears in large type on green, with Whisper's transcript and the answer of each recogniser | Who speaks and what they say; then, per recogniser, whether it found the right command |
| 27–42 s | Two clips that are not commands: a video of President Kennedy (1962) and a song by the US Navy Band. The panel turns amber: "Not one of the 50 commands" | That it is not a command, what Whisper wrote down, and that Earshot says so |
| 42–46 s | The table "Voices in this session": every clip, what was said, what Whisper heard, the detected command | Every voice of this video |
| 46–49 s | Waveform, log-mel spectrogram and MFCCs of the last clip | What the recognisers receive |
| 49–57 s | Accuracy of every run on unseen speakers | Whisper, fine-tuned wav2vec 2.0 and Random Forest on unseen speakers; then the totals of all 12 real clips and the repository address |

Every voice is heard on the soundtrack while the site shows it as speaking.

## What is real

- **The voices are real recordings**, not text to speech, not our team and not audio of our two datasets (their licences do not allow publishing it):
  - Voices 1–9: nine volunteers of the **SLURP** dataset (E. Bastianelli, A. Vanzo, P. Swietojanski and V. Rieser, "SLURP: A spoken language understanding resource package", EMNLP 2020), each speaking one of the 50 commands word for word into a headset microphone. Audio licence CC BY-NC 4.0 (zenodo.org/records/4274930): it may be used in this non-commercial course video with credit, which the video and the site give.
  - Three public-domain recordings from Wikimedia Commons that are not commands: the video of President Kennedy's speech at Rice University (NASA, 1962), Neil Armstrong on the Moon (NASA, 1969) and "America the Beautiful" sung with the United States Navy Band. A few seconds are cut from each.
  - `outputs/real_voices/clips.csv` (written by `demo_video/get_real_voices.py`) lists for every clip the sentence, the speaker, the source, the licence and the full credit.
- **The clips were chosen before any model heard them**, from the dataset's own lists: one recording per command, nine different speakers (four men and five women, four native and five non-native speakers of English, as encoded in SLURP's speaker IDs), close-microphone recordings only. The video shows the first four voices and two of the three other clips; nothing was picked by its result.
- **The site, the models and every answer are real**: nothing on screen is typed in or staged. The numbers in the captions are read from the repository while recording (the accuracies from `results/`, the totals from `results/demo_voices/real_voices.csv`).
- The video cannot disagree with that table: the site sends a clip to the models unchanged, so they receive the same samples as `app.py --check-list`, and `record_demo.py` compares every answer on screen with the table and stops if one differs.

## What the real voices show

From `results/demo_voices/real_voices.csv` (12 clips; a demonstration, not an evaluation):

| | Whisper | Fine-tuned wav2vec 2.0 | Random Forest |
|---|---|---|---|
| Right command, 9 volunteers | 8 of 9 | 4 of 9 | 1 of 9 |
| "Not a command", 3 other clips | 3 of 3 | cannot say so | cannot say so |

Whisper's one miss is the single word "quieter", which it wrote down as "Quiet." and therefore rejected. The fine-tuned model, 92.8% accurate on unseen speakers of TenVoices-FSC, finds fewer than half of these commands: the volunteers were recorded with other microphones in other rooms than the ten speakers it was trained on.

## Re-record it

After new results are merged, or to change the clips:

```bash
pip install playwright && python -m playwright install ffmpeg        # once; Chrome and ffmpeg must be installed
python docs/sources/demo_video/get_real_voices.py outputs/real_voices      # download the 12 real clips
python app.py --check-list outputs/real_voices/clips.csv --whisper --device cpu \
    --out results/demo_voices/real_voices.csv                        # what every recogniser answers
python app.py --port 7863                                            # in a second terminal; wait until Whisper is "ready"
python docs/sources/demo_video/record_demo.py http://127.0.0.1:7863/ outputs/demo_video outputs/real_voices
python docs/sources/demo_video/edit_demo.py outputs/demo_video outputs/real_voices others/demo_video.mp4
python docs/sources/demo_video/screenshot.py http://127.0.0.1:7863/ images/earshot.png   # the picture in the report, slides and README
```

Which clips are shown is the list `SHOWN` at the top of `record_demo.py`; how long each answer stays is `HOLD`. Keep the result under 60 s.

## Other voices

- **Our own voices.** Each member records a few commands as WAV files (one command per file) and lists them in a `clips.csv` with the columns `file, name, voice, language, mode, spoken, expected, meaning, kind` (`mode` is `english`, or `any` for another language; `expected` is the phrase ID, or `none` for a clip that is not a command). Start the site with `python app.py --samples <that folder>` and the recordings appear as voices to press. Recordings of the members are personal data: they stay out of git.
- **Text-to-speech voices in other languages.** `demo_video/make_voices.py` writes 14 clips with the voices of macOS (six English accents, eight other languages) for the "Any language" mode; their check is `results/demo_voices/system_voices.csv`.

## Show it live instead

`python app.py`, open the address it prints, then press a voice, or press the red button and speak (Chrome asks once for the microphone). The first start downloads Whisper (about 1 GB).
