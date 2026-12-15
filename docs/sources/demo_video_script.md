# Demo video: how it is made (T27, one minute)

`others/demo_video.mp4` (59.5 s, 1280×800, 1.7 MB, with a voice-over) is a screen recording of **Earshot**, the demo website (`python app.py`). It is played in the one-minute video slot of the final presentation.

## The script

The video tells one short story. The voice-over carries it; the caption under the picture says the same in short.

| Time | On screen | Voice-over |
|---|---|---|
| 0–5 s | Start page: the headline and the three steps | "Can a computer recognise a spoken command, from a voice it has never heard?" |
| 5–9 s | Start page | "This is Earshot, the demo of our project, Ten Voices." |
| 9–16 s | The three numbered panels: 1 the voices, 2 what Earshot heard, 3 what each recogniser answered | "It knows fifty smart-home commands. These voices are real people, and none of them is in our training data." |
| 16–25 s | "Listen." Then a real man says *turn the lights on*; the command appears in large type with the language heard and Whisper's transcript | "Earshot hears English, and finds the command: turn the lights on." |
| 25–35 s | "Another voice." A real woman says *switch off the lights*; the three recogniser cards show their answers | "Three recognisers answer: Whisper, our own fine-tuned network, and a classic model." |
| 35–45 s | "And in German." A real German speaker says *Drehe bitte die Lautstärke herunter*; the site names the language and shows Whisper's translation | "Earshot names the language, translates it, and finds: turn down the volume." |
| 45–54 s | The chart of every model's accuracy on unseen speakers | "On speakers it never heard, Whisper is right 98.7 percent of the time, and our fine-tuned network, 92.8 percent." |
| 54–59.5 s | Same chart; the repository address | "The code and every result are on GitHub." |

The text is `SCRIPT` in `demo_video/record_demo.py`. The commands and the two percentages are not typed in: they are filled in from the clip check and from `results/all_results.csv`, and while recording the script compares them, and every answer and language on screen, with the site. If anything differs it stops.

## The voice-over

- **Voice:** "Brian", a male narrator voice of **ElevenLabs** (elevenlabs.io), generated line by line on the ElevenLabs website with a free account. It is a synthetic voice; the voices that are *tested* in the video are real people. The free plan asks for a credit and allows non-commercial use, so the last caption of the video says "voice-over: ElevenLabs (elevenlabs.io)".
- **Checked:** every generated line was transcribed with Whisper and compared with the script before it was used, and so was the finished soundtrack.
- **It never speaks over a real voice:** `record_demo.py` waits for each line to end before it presses a voice, and starts the next line only after the answer is on screen.
- **To change the script or the voice:** `python docs/sources/demo_video/record_demo.py --script-only outputs/demo_video/voice_lines.txt` writes the lines, one per line. Generate each with the voice you want (the ElevenLabs website, or your own recording) and save them as `01.wav`, `02.wav`, … in one folder, with an optional `voice.txt` naming the voice; then record with `--narration <that folder>`. The video is paced to the recordings; if they would make it longer than a minute they are played a little faster. Without a folder, `narration.py` uses the ElevenLabs API when `ELEVENLABS_API_KEY` is set (in the environment or in `.env`, never committed), otherwise the macOS voice.
- `edit_demo.py` fills the video up to 59.5 s and refuses to make one longer than a minute.

## What is real

- **The voices are real recordings**, not text to speech, not our team and not audio of our two datasets (their licences do not allow publishing it):
  - Voices 1–9: nine volunteers of the **SLURP** dataset (E. Bastianelli, A. Vanzo, P. Swietojanski and V. Rieser, "SLURP: A spoken language understanding resource package", EMNLP 2020), each speaking one of the 50 commands word for word into a headset microphone. Audio licence CC BY-NC 4.0 (zenodo.org/records/4274930): it may be used in this non-commercial course video with credit, which the video and the site give.
  - Voices 10–15: six recordings from **Tatoeba** (tatoeba.org) of sentences that mean one of the commands, in German, Russian, French, Spanish and Japanese, by contributors who chose a licence that allows reuse with credit (CC BY-NC 4.0, one CC BY 4.0).
  - `outputs/real_voices/clips.csv` (written by `demo_video/get_real_voices.py`) lists for every clip the sentence, the speaker, the source, the licence and the full credit.
- **The clips and their expected commands were fixed before any model heard them**: for SLURP one recording per command from the dataset's own lists, nine different speakers (four men and five women, four native and five non-native speakers of English), close-microphone recordings only.
- **The site, the models and every answer are real**: nothing on screen is typed in or staged. The accuracies in the captions are read from `results/` while recording.
- The video cannot disagree with the clip check: the site sends a clip to the models unchanged, so they receive the same samples as `app.py --check-list`, and `record_demo.py` compares every answer and language on screen with `results/demo_voices/real_voices.csv` and stops if one differs.

## What is selected

The site offers twelve of the fifteen clips as examples (all nine English voices and three of the other languages), and the video shows three of those. They were **chosen after the check**, among the clips whose command Whisper finds and whose language it names with confidence, so the video shows the system working; it is not a sample of how often it works. That is measured elsewhere: on the two datasets (the results chart at the end of the video), and for these clips in the table below.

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
python docs/sources/demo_video/record_demo.py --script-only outputs/demo_video/voice_lines.txt   # the lines of the voice-over
#   ... generate or record the lines as 01.wav, 02.wav, … in a folder, e.g. outputs/narration_eleven
python app.py --port 7863                                            # in a second terminal; wait until Whisper is "ready"
python docs/sources/demo_video/record_demo.py http://127.0.0.1:7863/ outputs/demo_video outputs/real_voices \
    --narration outputs/narration_eleven
python docs/sources/demo_video/edit_demo.py outputs/demo_video outputs/real_voices others/demo_video.mp4
python docs/sources/demo_video/screenshot.py http://127.0.0.1:7863/ images/earshot.png   # the picture in the report, slides and README
```

Which clips the site offers is `SHOWN` in `get_real_voices.py`; which of them the video shows is `SHOWN` in `record_demo.py`, next to the script; the length the video is filled up to is `LENGTH` in `edit_demo.py`.

## Other voices

- **Our own voices.** Each member records a few commands as WAV files (one command per file) and lists them in a `clips.csv` with the columns `file, name, voice, language, mode, spoken, expected, meaning` (`mode` is `english`, or `any` for another language; `expected` is the phrase ID). Start the site with `python app.py --samples <that folder>` and the recordings appear as voices to press. Recordings of the members are personal data: they stay out of git.
- **Text-to-speech voices.** `demo_video/make_voices.py` writes 14 clips with the voices of macOS (six English accents, eight other languages); their check is `results/demo_voices/system_voices.csv`.

## Show it live instead

`python app.py`, open the address it prints, then press a voice, or press the round button and speak (Chrome asks once for the microphone). The first start downloads Whisper (about 1 GB).
