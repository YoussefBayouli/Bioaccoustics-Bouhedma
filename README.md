# Bioacoustics Bouhedma

Passive acoustic monitoring of birds at **Bouhedma National Park** (Sidi Bouzid / Gafsa, central Tunisia).

This repository holds the following for one full night of recordings:
- the analysis code
- a data audit
- a comparison of three automatic sound-recognition models: **BirdNET 2.4, BirdNET 3.0 and Perch 2.0**

Bouhedma is an arid Acacia steppe and jebel reserve and a Key Biodiversity Area. Automatic detectors are mostly trained on European and American recordings, which raises two questions this repository addresses:
- Which birds, and which human activities, can be detected from sound at this site?
- How far can those detectors be trusted in North Africa?

![Methodology](results/comparison/figures/01_methodology.png)

---

## Dataset

| | |
|---|---|
| Recordings | 762 WAV files, one per minute, each 58 s long (12.3 h of audio) |
| Period | 16 Sep 2026 19:12 to 17 Sep 2026 07:53. Continuous, no gaps. Covers dusk, the whole night and the dawn chorus. |
| Format | 48 kHz, mono, 16-bit PCM, 5,569,138 bytes per file |
| File names | `OFFICE_YYYYMMDD_HHMMSS.wav` (start time of the minute) |
| Position | 34.417 N, 9.625 E, from the recorder's own log, stored in each WAV's `junk` chunk. About 6 km outside the mapped park boundary. |
| Hosted at | Hugging Face: [spacegeekops/Bouhedma-Audio](https://huggingface.co/datasets/spacegeekops/Bouhedma-Audio). Contains the extracted WAVs plus the original `.7z` archive. |

Reference times, assuming local time UTC+1: sunset 18:28, civil dusk 18:53, nautical dawn 05:11, sunrise 06:05.

### Getting the audio

The audio is not stored in git: `data/` is in `.gitignore`. Download it into the expected folder:

```bash
pip install -U "huggingface_hub[cli]"
huggingface-cli download spacegeekops/Bouhedma-Audio --repo-type dataset \
    --include "processed/extracted/Data/*" --local-dir data
# -> data/processed/extracted/Data/OFFICE_20260916_191202.wav ... (762 files, ~4.2 GB)
```

---

## Main results

The full report is in [`results/comparison/README.md`](results/comparison/README.md).

### Birds

**13 species are confirmed or probable** for the night.

- **Confirmed:**
  - European Bee-eater
  - Common Bulbul
  - Crested Lark
  - Common Blackbird
  - Eurasian Collared Dove
  - Sardinian Warbler
- **Probable:**
  - Little Owl
  - Eurasian Stone-curlew
  - Thekla's Lark
  - House Sparrow
  - Spanish Sparrow
  - Spotted Flycatcher
  - European Greenfinch

Almost all bird activity falls between 05:00 and 07:53.

The six confirmed species:

![Birds confirmed](results/comparison/figures/14_birds_detected.jpg)

Photos come from Wikimedia Commons. Credits: [`14_birds_detected_credits.md`](results/comparison/figures/14_birds_detected_credits.md).

![Activity by hour](results/comparison/figures/09_activity_by_hour.png)

### Models and settings

**A regional species list is essential.** Without one, these shares of detections at the default threshold of 0.5 are species never recorded in the region:

| Model | Out-of-region share |
|---|---|
| BirdNET 2.4 | 40 % |
| BirdNET 3.0 | 29 % |

BirdNET 3.0's built-in location filter is not a substitute here. It drops 6 of the 13 verified species.

**Recommended setup:** BirdNET 3.0 with the strict regional list, threshold 0.5, sensitivity 1.0 and 2 s overlap.

- Perch 2.0 is a useful second opinion: use threshold 0.2, because its scores are softmax.
- At night, many of Perch's detections are false positives: the frog chorus is labelled "Mallard" and an insect "Hoopoe".

| | BirdNET 2.4 | BirdNET 3.0 | Perch 2.0 |
|---|---|---|---|
| Expected species it can name (of 148) | 130 | 145 | 147 |
| Verified species found (of 13) | 13 | 13 | 12 |
| Share of detections on verified species | 85 % | 82 % | 51 % |

### Human activity and other sounds

**No evidence of poaching** was found:
- No gunshot, explosion, chainsaw or power tool.
- Every gun-like candidate and strong impulse was checked by spectrogram.

Other sounds found:
- Dogs barked all night.
- Human voices around 07:00, and one vehicle at 06:38.
- A water-frog chorus (*Pelophylax*, most likely *P. saharicus*) called all night, which points to open water nearby.

![Non-bird timeline](results/comparison/figures/10_nonbird_timeline.png)

### Training-data bias

North Africa supplies **less than 0.5 %** of the bird recordings in every archive BirdNET and Perch learn from:
- xeno-canto
- Macaulay Library
- iNaturalist
- Tierstimmenarchiv

Tunisia has 797 recordings in these archives; Spain has 44,208. Several Maghreb and desert specialists of the park have only a few dozen recordings, and BirdNET 2.4 has no label for them.

![Training data by region](results/comparison/figures/11_training_data_by_region.png)

> **Caveat:** nobody has listened to the recordings yet. The verdicts combine five lines of evidence:
> - out-of-region control
> - model agreement
> - similarity to xeno-canto references
> - a visual spectrogram review
> - time and season
>
> Expert listening is the next step.

---

## Repository layout

```
.
├── README.md
├── audit_with_claude.py          # sends the project files to Claude for an automated audit (needs ANTHROPIC_API_KEY)
├── config.yaml                   # (empty placeholder)
├── requirements.txt              # (empty placeholder, see Installation)
├── src/
│   ├── 01_inspect_audio.py       # audio inventory and quality checks -> results/csv/audio_metadata.csv
│   ├── 02_visualize_recording.py # spectrogram of the first recording
│   └── *.py                      # empty placeholders (birdnet_analysis, perch_analysis, ...)
├── analysis/
│   └── model_comparison/         # BirdNET 2.4 / 3.0 vs Perch 2.0 pipeline (see its README)
│       ├── lists/                # regional species lists matched to each model's labels
│       ├── gbif/                 # GBIF query script and counts (regional records, training archives)
│       ├── verify/               # detection summary, metrics, reference check, verdicts
│       └── events/               # impulse detector output
├── results/
│   ├── csv/audio_metadata.csv    # one row per WAV: timestamp, format, peak/RMS level, clipping
│   ├── reports/
│   │   ├── audit_2026-12-13.md   # full scientific and technical audit of the project
│   │   ├── audio_quality_report.txt
│   │   └── claude_project_audit.md, claude_api_diagnostics.txt  # output of audit_with_claude.py
│   └── comparison/               # model comparison report, 14 figures (incl. picture of the confirmed birds), evidence sheets, tables
└── data/                         # audio, not in git (see "Getting the audio")
```

---

## Installation

Python 3.11 is recommended; the TensorFlow used by BirdNET does not support newer versions yet.

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install numpy pandas soundfile scipy matplotlib            # src/ scripts
pip install birdnet-analyzer==3.0.0 pyarrow soxr               # model comparison
pip install anthropic                                          # audit_with_claude.py only
```

`birdnet-analyzer` 3.0.0 bundles BirdNET 2.4, BirdNET 3.0 and Perch 2.0 (`--use_perch`). The models download on first use.

## Usage

**Audio inventory and quality**

```bash
python src/01_inspect_audio.py        # -> results/csv/audio_metadata.csv, results/reports/audio_quality_report.txt
python src/02_visualize_recording.py  # -> results/figures/initial_inspection/first_recording.png
```

**Model comparison**

Full steps are in [`analysis/model_comparison/README.md`](analysis/model_comparison/README.md).

```bash
cd analysis/model_comparison
bash run_all.sh                 # full-night runs of the three models (about 2 h on CPU)
python analysis.py              # threshold / sensitivity / overlap / filter metrics
python candidates.py && python verify_embed.py   # reference check (don't run while Perch is still running)
python decide.py                # verdict per species
python make_figures.py          # figures -> figs/
```

**Automated audit**

```bash
export ANTHROPIC_API_KEY=...    # never commit the key
python audit_with_claude.py
```

---

## Project status

| Part | Status |
|---|---|
| Data download, inventory, quality checks | Done (`src/01_inspect_audio.py`; 7 files contain a few near-full-scale samples) |
| Project and data audit | Done ([`results/reports/audit_2026-12-13.md`](results/reports/audit_2026-12-13.md)) |
| Regional species lists (GBIF) | Done (strict 148, broad 273 species) |
| BirdNET 2.4 / 3.0 and Perch 2.0 runs and settings | Done |
| Species verdicts and human-activity screen | Done, pending expert listening |
| Training-data bias analysis | Done |
| Expert validation of detections | **To do.** Sample in `analysis/model_comparison/verify/candidates.parquet` |
| Calibration of scores per species (Wood & Kahl 2024) | To do, after validation |
| More nights and sites | To do. One night cannot show seasonal or nightly variation. |
| `config.yaml`, `requirements.txt`, `src/` placeholders | To fill |

## Data and licences

- **Recordings:** belong to the project author. No licence has been set yet.
- **Reference recordings:** xeno-canto recordings used for the reference check are under their authors' Creative Commons licences. They are not redistributed here; only their XC catalogue numbers are listed (`analysis/model_comparison/verify/ref_windows.json`).
- **Occurrence data:** from GBIF (https://www.gbif.org).

## References

- Kahl, S. et al. (2021). BirdNET: A deep learning solution for avian diversity monitoring. *Ecological Informatics* 61: 101236.
- van Merriënboer, B. et al. (2025). Perch 2.0: The Bittern Lesson for Bioacoustics. [arXiv:2508.04665](https://arxiv.org/abs/2508.04665)
- Wood, C. M. & Kahl, S. (2024). Guidelines for appropriate use of BirdNET scores and other detector outputs. *Journal of Ornithology* 165: 777–782.
- Pérez-Granados, C. & Funosas, D. Optimisation of passive acoustic bird surveys: a global assessment of BirdNET settings.

## Author

Youssef Bayouli
