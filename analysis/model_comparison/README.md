# BirdNET 2.4 / BirdNET 3.0 / Perch 2.0 comparison: scripts

The report is at [`results/comparison/README.md`](../../results/comparison/README.md). This folder holds the code and the small intermediate outputs.

## Setup

```bash
uv venv -p 3.11 .venv && uv pip install -p .venv birdnet-analyzer==3.0.0 pyarrow soxr matplotlib
# audio: data/processed/extracted/Data/*.wav (see the main README); override with BH_DATA=/path/to/wavs
# outputs go next to these scripts; override with BH_WORK=/path/to/workdir
```

## Pipeline, in order

| Step | Script | Output |
|---|---|---|
| 1. Regional GBIF records | `cd gbif && python gbif_q.py` | `gbif/gbif_facets.json` |
| 2. Species lists matched to each model's labels | `build_lists.py` (uses `species_candidates.py`) | `lists/{bn24,bn30,perch}_{strict,broad}.txt`, `lists/lists.json` |
| 3. BirdNET's own location filter, for comparison | `geo_list.py` | `lists/geo_w35.json` |
| 4. Full-night runs, all species, score floor 0.001 | `run_all.sh` (about 2 h on CPU; Perch needs about 2.3 GB RAM per worker) | `runs/<model>/BirdNET_CombinedTable.parquet` (not committed) |
| 5. Settings analysis: threshold, sensitivity, overlap, filters | `analysis.py` | `verify/metrics.json`, `verify/minute_presence.parquet` |
| 6. xeno-canto references (via GBIF) | `fetch_refs.py`, `refs_to_wav.py`, then BirdNET 3.0 on `refs_wav/` into `runs/refs_bn30`, then `ref_windows.py` | `verify/ref_windows.json` (XC numbers + call times) |
| 7. Detections sampled across score bins | `candidates.py` | `verify/candidates.parquet` |
| 8. Reference check in Perch embedding space | `verify_embed.py` | `verify/ref_check.parquet` |
| 9. Spectrogram sheets for visual review | `review_panels.py <species.json> <prefix> [models]`, `specpanel.py <items.json> <out.png>` | `review/*.png`; verdicts typed into `verify/visual_notes.json` |
| 10. Impulse (shot-like) detector | `transients.py` | `events/transients.csv` |
| 11. Verdict for each species | `decide.py` | `verify/species_verdicts.csv`, `verify/operating_points.json` |
| 12. Training-data origin (GBIF sound archives) | `data_bias.py` | `gbif/train_sources.json`, `gbif/train_species.json`, `gbif/key_names.json` |
| 13. Figures | `make_figures.py [names]`, `fig_method.py <out.png> '<json numbers>'` | `figs/*.png` |
| 13b. Bird gallery (photos, Wikimedia Commons) | `fetch_bird_photos.py`, then `bird_gallery.py <out.jpg> [verdicts, default Confirmed]` | `birdpics/` (not committed), gallery and credits file |

Two steps need care:
- **Step 8 and step 4 must not run at the same time** on a 16 GB machine, or the Perch workers are killed for lack of memory.
- **Step 9 is a human/visual step.** `visual_notes.json` records what was seen: match / plausible / inconclusive / mismatch, with a note.

Settings are applied afterwards, never rerun:
- BirdNET sensitivity *s* is exactly `sigmoid(logit(p) + 10·(s − 1))`; see `common.rescore_sensitivity`.
- Overlaps 0/1/2 s are the subsets of the 1 s-hop windows that start at multiples of 3/2/1 s. Perch overlap 0 is the subset starting at multiples of 5 s.
