# Demo video: how it is made (T27, one minute)

`others/demo_video.mp4` (59.5 s, 1280×800, 1.8 MB, with a voice-over) is a screen recording of **Earshot**, the demo website (`python app.py`). It is played in the one-minute video slot of the final presentation.

## What the video shows

| Time | On screen | Voice-over (the caption says the same in short) |
|---|---|---|
| 0–6 s | Start page: the headline and the three steps (a voice speaks, three recognisers listen, the command appears) | "This is Earshot. It listens to a voice, and tells which of fifty smart home commands was said." |
| 6–9 s | The three numbered panels: 1 the voices, 2 what Earshot heard, 3 what each recogniser answered | "The voices are real people. None of them is in our training data." |
| 9–27 s | Three real people, one English command each. The voice-over announces the speaker, the real voice is heard, then the detected command appears in large type, with the language heard, Whisper's transcript and the answer of each recogniser | "A man says:" … "Earshot hears English, and detects: turn the lights on." Then "A woman:" and "Another woman:", each followed by "Detected: …" |
| 27–36 s | A real German voice ("Drehe bitte die Lautstärke herunter"). The site names the language, shows Whisper's English translation and the command | "And a German speaker." … "Earshot hears German, translates it, and detects: turn down the volume." |
| 36–39 s | The table "Voices in this session": every clip, what was said, the language heard, what Whisper wrote down, the detected command | "Here is every voice, with what Whisper wrote down." |
| 39–44 s | Waveform, log-mel spectrogram and MFCCs of the last clip | "The models receive the sound wave, its spectrogram, and MFCC features." |
| 44–54 s | Accuracy of every run on unseen speakers | The accuracy of Whisper, our wav2vec 2.0 and Random Forest on speakers never heard in training |
| 54–59.5 s | Same chart; the repository address and where every answer for all real clips is kept | "The code and every result are on GitHub." |

## The voice-over

- The voice-over is made by `demo_video/narration.py`. With an ElevenLabs key it is an **ElevenLabs voice** (default: the male narrator "Brian"; set `ELEVENLABS_VOICE` for another voice of your account); without a key it is the macOS voice "Samantha". Either way it is a computer voice; the voices that are tested are real people.
- **The key:** put one line `ELEVENLABS_API_KEY=…` into a file called `.env` in the repository root (it is in `.gitignore`, so it is never committed), or set the environment variable. Only the text of the voice-over is sent to ElevenLabs.
- It never speaks while a real voice is heard: `record_demo.py` waits for each line to end before it presses a voice, and starts the next line only after the answer is on screen. If the lines would make the video longer than a minute, they are made again a little faster.
- Its text is written by `record_demo.py` from the same files as the captions (the commands from the clip check, the accuracies from `results/`), and the script stops if the site shows a different command than the voice-over is about to say.
- **To narrate it yourselves:** run `record_demo.py` once; `outputs/demo_video/narration/lines.json` lists the 14 lines with their numbers. Record each line as `01.wav`, `02.wav`, … into one folder, then run `record_demo.py … results/demo_voices/real_voices.csv <that folder>` and `edit_demo.py` again: your recordings are used and the video is paced to them. `edit_demo.py` fills the video up to 59.5 s and refuses to make one longer than a minute, so keep the lines short.

## What is real

- **The voices are real recordings**, not text to speech, not our team and not audio of our two datasets (their licences do not allow publishing it):
  - Voices 1–9: nine volunteers of the **SLURP** dataset (E. Bastianelli, A. Vanzo, P. Swietojanski and V. Rieser, "SLURP: A spoken language understanding resource package", EMNLP 2020), each speaking one of the 50 commands word for word into a headset microphone. Audio licence CC BY-NC 4.0 (zenodo.org/records/4274930): it may be used in this non-commercial course video with credit, which the video and the site give.
  - Voices 10–15: six recordings from **Tatoeba** (tatoeba.org) of sentences that mean one of the commands, in German, Russian, French, Spanish and Japanese, by contributors who chose a licence that allows reuse with credit (CC BY-NC 4.0, one CC BY 4.0).
  - `outputs/real_voices/clips.csv` (written by `demo_video/get_real_voices.py`) lists for every clip the sentence, the speaker, the source, the licence and the full credit.
- **The clips and their expected commands were fixed before any model heard them**: for SLURP one recording per command from the dataset's own lists, nine different speakers (four men and five women, four native and five non-native speakers of English), close-microphone recordings only.
- **The site, the models and every answer are real**: nothing on screen is typed in or staged. The accuracies in the captions are read from `results/` while recording.
- The video cannot disagree with the clip check: the site sends a clip to the models unchanged, so they receive the same samples as `app.py --check-list`, and `record_demo.py` compares every answer and language on screen with `results/demo_voices/real_voices.csv` and stops if one differs.

## What is selected

The site offers twelve of the fifteen clips as examples (all nine English voices and three of the other languages), and the video shows four of those. They were **chosen after the check**, among the clips whose command Whisper finds and whose language it names with confidence, so the video shows the system working; it is not a sample of how often it works. That is measured elsewhere: on the two datasets (the results chart at the end of the video), and for these clips in the table below.

## What the real voices show

From `results/demo_voices/real_voices.csv` (all 15 clips; a demonstration, not an evaluation):

| | Whisper | Fine-tuned wav2vec 2.0 | Random Forest |
|---|---|---|---|
| Exact command, 9 English voices | 8 of 9 | 4 of 9 | 1 of 9 |
| Exact command, 6 voices in other languages (after Whisper's translation) | 1 of 6 | 0 of 6 | 0 of 6 |

- Whisper's one miss in English is the single word "quieter", which it wrote down as "Quiet."; the site then shows the closest command it knows ("thats too quiet").
- In the other languages Whisper named the language of all six clips (92% to 99% sure). Its translation led to the exact command once (German), to a closely related command three times (French "turn off the light" → *turn off the lamp*, Japanese "please turn on the light" → *turn on the lamp*, Spanish → *turn on the bathroom lights*) and to a wrong one twice (one German clip translated as "turn the volume up" instead of down, and the Russian clip).
- Over all 15 clips Whisper named the language correctly for 14; for one English clip of a second and a half its best guess was French, at 24%. Below 50% the site says "language unclear" instead of naming a language.
- The fine-tuned model, 92.8% accurate on unseen speakers of TenVoices-FSC, finds fewer than half of the English commands: the volunteers were recorded with other microphones in other rooms than the ten speakers it was trained on. The models trained on English commands cannot handle the other languages.

## How the site answers

The answer is always one of the 50 commands, as for the trained models. Whisper writes down the words and the nearest command is shown; when the transcript is far from all 50, the site labels the answer "closest command" and shows the low word match. Each recogniser's own answer is shown next to it, marked "same answer" or "another answer".

## Re-record it

After new results are merged, or to change the clips:

```bash
pip install playwright && python -m playwright install ffmpeg        # once; Chrome and ffmpeg must be installed
python docs/sources/demo_video/get_real_voices.py outputs/real_voices      # download the 15 real clips
python app.py --check-list outputs/real_voices/clips.csv --whisper --device cpu \
    --out results/demo_voices/real_voices.csv                        # what every recogniser answers
python app.py --port 7863                                            # in a second terminal; wait until Whisper is "ready"
python docs/sources/demo_video/record_demo.py http://127.0.0.1:7863/ outputs/demo_video outputs/real_voices
python docs/sources/demo_video/edit_demo.py outputs/demo_video outputs/real_voices others/demo_video.mp4
python docs/sources/demo_video/screenshot.py http://127.0.0.1:7863/ images/earshot.png   # the picture in the report, slides and README
```

Which clips the site offers is `SHOWN` in `get_real_voices.py`; which of them the video shows is `SHOWN` in `record_demo.py`; the voice of the voice-over is set in `narration.py`, and the length the video is filled up to is `LENGTH` in `edit_demo.py`.

## Other voices

- **Our own voices.** Each member records a few commands as WAV files (one command per file) and lists them in a `clips.csv` with the columns `file, name, voice, language, mode, spoken, expected, meaning` (`mode` is `english`, or `any` for another language; `expected` is the phrase ID). Start the site with `python app.py --samples <that folder>` and the recordings appear as voices to press. Recordings of the members are personal data: they stay out of git.
- **Text-to-speech voices.** `demo_video/make_voices.py` writes 14 clips with the voices of macOS (six English accents, eight other languages); their check is `results/demo_voices/system_voices.csv`.

## Show it live instead

`python app.py`, open the address it prints, then press a voice, or press the round button and speak (Chrome asks once for the microphone). The first start downloads Whisper (about 1 GB).
