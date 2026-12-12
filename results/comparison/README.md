# BirdNET vs Perch on one night at Bouhedma (16–17 Sep 2026)

This compares three sound-recognition models on the 762 one-minute recordings of the Bouhedma dataset:

- BirdNET 2.4
- BirdNET 3.0
- Perch 2.0 (Google DeepMind)

Nobody has listened to the recordings or labelled them. So instead of a "ground truth", the decision for each species is built from five independent lines of evidence (A–E, below).

The report also covers three other questions:
- Which settings work best for each model?
- Are there other sounds of human activity, such as poaching, vehicles or people?
- Where do the models' training recordings come from (data bias)?

Scripts: [`analysis/model_comparison/`](../../analysis/model_comparison/). Every number below can be regenerated from them.

---

## 1. Summary

**Birds**
- **13 bird species are confirmed or probable** for the night. Six are confirmed:
  - European Bee-eater
  - Common Bulbul
  - Crested Lark
  - Common Blackbird
  - Eurasian Collared Dove
  - Sardinian Warbler

  Seven are probable: Little Owl, Eurasian Stone-curlew, Thekla's Lark, House Sparrow, Spanish Sparrow, Spotted Flycatcher and European Greenfinch.
  - Almost all bird activity falls between 05:00 and 07:53 (the dawn chorus).
  - The night itself is quiet except for Little Owl and Stone-curlew, plus a few blackbird calls.
- **Detections of out-of-region species**, at each model's default threshold with no species list:

  | Model | Out-of-region share |
  |---|---|
  | BirdNET 2.4 | 40 % |
  | BirdNET 3.0 | 29 % |
  | Perch 2.0 | 5 % at 0.5 (27 % at 0.2, its matched operating point) |

  These are species never recorded within reach of Bouhedma, so they are certain errors. **A regional species list is the single most important setting.**
  - BirdNET 3.0's built-in location filter is not a substitute here. It keeps only 36 species for this site and week. It drops 6 of the 13 verified species and keeps Domestic Cattle and a North-American bumble bee.

**Comparing the models**
- At the same error level (BirdNET at 0.5, Perch at 0.2):
  - BirdNET 2.4 and 3.0 each found all 13 verified species. Perch 2.0 found 12 (it missed the Stone-curlew).
  - On BirdNET, 85 % (2.4) and 82 % (3.0) of species-minutes fall on verified species. On Perch, only 51 % do.
  - Perch's extra detections are mostly night-time "Mallard" (70 minutes) and "Hoopoe" (35). The spectrograms show these are actually the frog chorus and an 8.6 kHz insect.
- **BirdNET 3.0 is the best single model for this site**, used with a regional list, threshold 0.5, sensitivity 1.0 and a 2 s overlap.
  - BirdNET 2.4 is cleaner per detection but cannot name 18 of the 148 expected species, including the Maghreb and desert specialists.
  - Perch is a useful second opinion and the best tool for embeddings, but its night-time false positives need a list and review.

**Other sounds**
- **No evidence of poaching.**
  - None of the three models scored a gunshot, explosion, chainsaw, saw or power tool convincingly. The highest "Gun" score was 0.41.
  - Every gun-like candidate and every strong impulse was checked by spectrogram. They are rustles, handling clicks or contact clicks, not shots.
- **Human presence is limited to:**
  - Dogs barking all night, peaking 04:00–05:30.
  - Human voices for about 8 minutes around 07:00–07:10.
  - One vehicle at 06:38.
- **A large frog chorus called all night** (water frogs, *Pelophylax*). This points to open water near the recorder. In Tunisia the frog is most likely the North African green frog *P. saharicus*.

**Training-data bias**
- North Africa supplies **less than 0.5 %** of the bird recordings in every archive these models learn from:

  | Archive | Europe | North Africa |
  |---|---|---|
  | xeno-canto | 41.8 % | 0.42 % |
  | Macaulay | 1.2 % | 0.16 % |
  | iNaturalist | 34.8 % | 0.07 % |
  | Tierstimmenarchiv | 93.5 % | 0.44 % |

- Tunisia has 797 recordings in these archives, against 44,208 for Spain and 86,457 for France.
- Even the species confirmed tonight are learned almost entirely from European recordings.

---

## 2. Methodology

![Methodology](figures/01_methodology.png)

**Step 1: data**
- 762 WAV files of 58 s each (48 kHz, mono), one per minute from 19:12 to 07:53.
- The recorder's own log gives the position: 34.417 N, 9.625 E, about 6 km outside the mapped park boundary.

**Step 2: which species are possible?**

GBIF occurrence records were used to build two lists:

| List | Species | Built from |
|---|---|---|
| strict | 148 | Records within ~50 km in Aug–Oct; records from central Tunisia in September; species documented for the park (KBA, BirdLife, literature) |
| broad | 273 | Strict list + records within ~50 km in any month + regional Aug–Oct records + expert-expected species |

- Names were matched to each model's labels through GBIF synonyms.
- Matches for the 148 strict species: BirdNET 2.4 130, BirdNET 3.0 145, Perch 147.

**Step 3: models**
- All three models ran on every file with all species allowed, a score floor of 0.001 and the top 20 labels per window.
- Window hop: 1 s for BirdNET (3 s windows, so 2 s overlap) and 2.5 s for Perch (5 s windows).
- Keeping everything means each setting can be tested afterwards without rerunning:
  - Threshold: simply a cut.
  - Overlap: an exact subset of windows.
  - BirdNET sensitivity: an exact transformation of the score. Sensitivity *s* adds 10·(*s* − 1) to the logit; checked against a real run to 7.5e-8.

**Step 4: evidence instead of labels**

| | Evidence | What it measures |
|---|---|---|
| A | Out-of-region control | A detected species with no record in the region (broad list) is a certain error. This gives a lower bound on the false-positive rate for any setting. |
| B | Model agreement | Same species in the same minute from models trained on different data and architectures. |
| C | Reference recordings | 795 xeno-canto recordings of 102 expected species were downloaded, preferring Tunisia, Algeria and Morocco. BirdNET 3.0 located the call in each. Every sampled detection was compared with all references in Perch's embedding space. It counts as supported if the claimed species ranks 1st or 2nd **and** beats the 95th percentile of 300 random night clips. 1,559 detections were sampled across score bins and models, following Wood & Kahl (2024). |
| D | Spectrogram review | For 32 species, the best clips from two models were drawn next to a xeno-canto reference of the claimed species and judged by eye (by Claude): match / plausible / inconclusive / mismatch. **This is visual, not listening, and is no substitute for an expert ear.** |
| E | Time and season | September status in Tunisia (GBIF). Diurnal land birds detected only between 20:00 and 05:00 are implausible. Owls, waders, waterbirds, quail and thrushes are allowed at night. |

**Step 5: decision for each species**

At each model's operating point, on the strict list:

| Verdict | Rule |
|---|---|
| **Confirmed** | Spectrogram matches **and** (reference support ≥ 50 % **or** ≥ 2 models) |
| **Probable** | Spectrogram plausible **and** (reference support ≥ 50 % **or** ≥ 2 models). Or, if not reviewed: ≥ 2 models in the same minute + reference support |
| **Possible** | One supporting line. An inconclusive spectrogram caps a species here. |
| **Unverified** | Detected, nothing else supports it |
| **Rejected** | Spectrogram mismatch, or a diurnal species heard only at night without reference support |

**How reliable is the reference check (C)?** It was compared with the spectrogram verdicts:

| Spectrogram verdict | Detections supported by C |
|---|---|
| match | 83 % |
| plausible | 79 % |
| inconclusive | 48 % |
| mismatch | 45 % |

C separates good from bad, but not strongly enough on its own. That is why the decision rules never rely on C alone.

---

## 3. Species lists and filters

![Coverage](figures/02_list_coverage.png)

![Out-of-region share vs threshold](figures/03_out_of_region_vs_threshold.png)

**Share of bird detections that are out-of-region species (no species filter)**

| Threshold | BirdNET 2.4 | BirdNET 3.0 | Perch 2.0 |
|---|---|---|---|
| 0.1 | 75 % | 53 % | 41 % |
| 0.2 | 65 % | 44 % | **27 %** |
| 0.25 | 60 % | 41 % | 21 % |
| 0.5 | **40 %** | **29 %** | 5 % |
| 0.7 | 26 % | 17 % | 2 % |
| 0.9 | 8 % | 5 % | 2 % |

Perch scores are a softmax over 14,795 classes, so they sit much lower than BirdNET's sigmoid scores. Perch at 0.2 has about the same error level as BirdNET 3.0 at 0.5. That is the "matched operating point" used for the comparison.

![Filters](figures/04_filters.png)

**Location filters**
- BirdNET 2.4's location filter (week 35, threshold 0.03) keeps 316 species. That is far too many to help.
- BirdNET 3.0's location filter keeps 36 species, and they are the wrong ones. It removes Common Bulbul, Blackbird, Collared Dove, House Sparrow, Greenfinch and Stone-curlew, all verified here. It keeps Red Junglefowl, Domestic Cattle and Common Eastern Bumble Bee.
- **Use the custom lists instead:** `analysis/model_comparison/lists/{bn24,bn30,perch}_{strict,broad}.txt`.

---

## 4. Hyperparameters

![Sensitivity](figures/05_sensitivity.png)

**Sensitivity** (BirdNET only; Perch ignores it). At threshold 0.5:

| Sensitivity | Out-of-region, BirdNET 2.4 | Out-of-region, BirdNET 3.0 | Strict species, BirdNET 3.0 |
|---|---|---|---|
| 0.75 | 6 % | 4 % | 5 |
| 0.9 | 22 % | 14 % | 19 |
| **1.0** | 40 % | 29 % | 31 |
| 1.1 | 59 % | 40 % | 50 |
| 1.25 | 77 % | 57 % | 81 |
| 1.5 | 86 % | 70 % | 134 |

Raising sensitivity adds "species" mostly by adding errors. Sensitivity and threshold act on the same score, so keep sensitivity at 1.0 and tune only the threshold.

![Overlap](figures/06_overlap.png)

**Overlap**
- More window overlap catches calls that a single window splits in two.
- BirdNET 3.0 at 0.5 finds 256 species-minutes with no overlap, 277 at 1 s and 318 at 2 s (+24 %). BirdNET 2.4 rises from 117 to 156 (+33 %). Perch at 0.25 rises from 293 to 360 at 2.5 s (+23 %).
- This agrees with Pérez-Granados & Funosas, who recommend an overlap of about 2 s.

![Reference check vs score](figures/07_reference_check.png)

**Score vs evidence**
- Higher scores match the references more often for all three models. This is the Wood & Kahl check that a score means something.
- Above the operating threshold: BirdNET 2.4 60 % (n = 93), BirdNET 3.0 45 % (n = 150), Perch 57 % (n = 191).
- Below the threshold: 29 %, 14 % and 20 %.
- These are not precision values, because the reference check itself is imperfect (Section 2).

### Recommended settings for this site

| | BirdNET 2.4 | BirdNET 3.0 | Perch 2.0 |
|---|---|---|---|
| Species list | strict list (required) | strict list (required) | strict list (required) |
| Built-in location filter | no (too permissive) | **no** (drops real species) | — |
| Threshold | 0.5 (0.7 for presence claims) | 0.5 (0.7 for presence claims) | 0.2 (0.4 for presence claims) |
| Sensitivity | 1.0 | 1.0 | — (ignored) |
| Overlap | 2 s | 2 s | 2.5 s |
| Known traps | lacks 18 expected species | frog chorus → ducks and grebes | frog chorus → "Mallard"; 8.6 kHz insect → "Hoopoe"; faint noise → "Raven" |

For any species claim, require two models in the same minute or a reviewed spectrogram.

---

## 5. Which birds were there

The picture shows only the six confirmed species.

![Birds confirmed](figures/14_birds_detected.jpg)

Photos come from Wikimedia Commons (credits: [`figures/14_birds_detected_credits.md`](figures/14_birds_detected_credits.md)). They show the species, not the individuals recorded.

![Verdicts](figures/08_species_verdicts.png)

![Activity by hour](figures/09_activity_by_hour.png)

**Confirmed (6)**

| Species | Minutes detected (BirdNET 2.4 / 3.0 / Perch) | Evidence |
|---|---|---|
| Eurasian Collared Dove | 55 / 78 / 65 | 0.5 kHz coos at dawn, match the reference |
| Common Bulbul | 23 / 40 / 28 | Dawn chorus |
| European Bee-eater | 24 / 34 / 31 | Flight calls; September migration |
| Common Blackbird | 7 / 18 / 29 | "Chink" alarm matches a Tunisian reference |
| Crested Lark | 7 / 13 / 16 | |
| Sardinian Warbler | 3 / 10 / 13 | Dry rattle |

**Probable (7)**
- Little Owl (05:00–06:59, 3.2 kHz notes like the reference)
- Eurasian Stone-curlew (05:29, arched whistle)
- Thekla's Lark: *Galerida* is certain, but Crested and Thekla's are hard to tell apart.
- House Sparrow and Spanish Sparrow: *Passer* is certain.
- Spotted Flycatcher: thin 5–7 kHz calls of a September migrant.
- European Greenfinch: buzzy "dzweee" at 06:53.

**Possible (12)**

Black-bellied Sandgrouse, Grey Heron, Common Quail, Caspian Tern, Dunlin, Eurasian Curlew, Northern Raven, Mistle Thrush, European Robin, Common Redstart, Spectacled Warbler and Rock Dove.

Each has one supporting line, and the spectrogram was inconclusive or not reviewed. Several are plausible migrants; they need listening.

The water and shore birds in this group need particular care: Grey Heron, Caspian Tern, Dunlin and Eurasian Curlew.
- Each was detected in only 1–3 minutes, and none has a convincing spectrogram.
- The site is inland and arid, about 45 km from the Gulf of Gabès.
- At most, they would be migrants calling as they flew over at night, which does happen in September.
- They are not established for this night.

**Rejected (7)**

| Species | What the spectrogram shows |
|---|---|
| Mallard | Frog chorus |
| Little Grebe | Nothing visible |
| Common Hoopoe | 8.6 kHz insect band |
| Zitting Cisticola | Insect tone |
| Golden Eagle | Nothing at 22:35 |
| Common Reed Warbler | Sardinian Warbler rattles |
| Slender-billed Gull | Noise |

**Unverified (15):** single minutes, mostly from Perch.

The full table, with notes, is in [`tables/species_verdicts.csv`](tables/species_verdicts.csv).

---

## 6. Other sounds: people, vehicles, poaching

![Non-bird timeline](figures/10_nonbird_timeline.png)

Sources checked:
- Every human-activity class of the three models: BirdNET 2.4's Gun, Engine, Fireworks, Power tools, Human vocal and Dog; BirdNET 3.0's anthropogenic classes; Perch's 198 sound-event classes.
- A separate detector, without machine learning, for sudden broadband impulses: energy at least 18 dB above the 2 s median with a fast onset.

| Sound | Found | Verdict after spectrogram review |
|---|---|---|
| **Gunshot / explosion** | BirdNET 2.4 "Gun" 0.41 (20:01:29); BirdNET 3.0 "Gun" 0.32 (07:05:17); BirdNET 2.4 "Fireworks" 0.31 (07:12:02). Perch's gunshot class never reached 0.1. | **None is a shot.** They are rustling, handling clicks and a short broadband burst with harmonics. None has the sharp onset plus decaying echo tail of a shot. |
| Strong impulses (own detector) | 28 strong events (rise ≥ 30 dB, peak > −12 dBFS), clustered 20:01–20:21, plus a few between 04:30 and 07:50 | Single-frame clicks (< 10 ms) with no echo. Contact or handling noise at the microphone. |
| Chainsaw / saw / power tools | Nothing at any model, even at score ≥ 0.1 | None |
| Vehicle / engine | 06:38, all three models agree | Low hum below 1 kHz plus a broadband pass: one vehicle at a distance |
| Human voice | BirdNET 2.4: 8 minutes (06:56–07:16); BirdNET 3.0: 8 minutes (07:01–07:09) | Speech-like harmonics. People near the recorder around 07:00, possibly the field team. |
| Dogs | 253 minutes (BirdNET 2.4 ≥ 0.3), 217 (BirdNET 3.0), 91 (Perch, which labels them "Coyote") | Real barking (harmonic barks at 0.5–3 kHz) through the whole night, peaking 04:00–05:30. Farm or herd dogs. |
| Livestock | Nothing | — |
| Frogs (*Pelophylax*) | 452 minutes (BirdNET 3.0 ≥ 0.3), 19:21–07:52, peaking 23:00–03:00 | A real chorus. The model labels (*perezi, ridibundus, esculentus*) are European relatives. In Tunisia it is most likely *P. saharicus*. Perch's "*Pelobates fuscus*" (113 minutes) is the same chorus. |

Evidence sheets (this night's audio only):
- [`gun-like candidates`](figures/evidence_gun_candidates.jpg)
- [`impulses`](figures/evidence_impulses.jpg)
- [`voices / engine`](figures/evidence_human_engine.jpg)
- [`dogs and frogs`](figures/evidence_dogs_frogs.jpg)

**Limits:** a distant shot (more than about 1 km) may be too quiet for both the models and the impulse detector. One night cannot rule out poaching on other nights.

---

## 7. Training-data bias: where the models learned their sounds

The models do not publish how many training recordings they have per region. They do name their sources:
- **BirdNET** trains mainly on xeno-canto and the Macaulay Library.
- **Perch 2.0** trains on xeno-canto, iNaturalist, the Tierstimmenarchiv (Animal Sound Archive, Berlin) and FSD50K.

These archives are indexed in GBIF with coordinates. So the regional make-up of each archive was counted directly (sound records of birds only). This is a proxy for the training sets.

![Training data by region](figures/11_training_data_by_region.png)

![Training data by country](figures/12_training_data_by_country.png)

| Country | Bird recordings in the 4 archives | Per 10,000 km² |
|---|---|---|
| United Kingdom | 114,657 | 4,707 |
| France | 86,457 | 1,567 |
| Spain | 44,208 | 874 |
| Morocco | 3,180 | 71 |
| **Tunisia** | **797** | **49** |
| Algeria | 327 | 1.4 |
| Libya | 6 | 0.0 |

![Training data per species](figures/13_training_data_per_species.png)

**Per species**
- For the 148 expected species, the median share of recordings from North Africa is 0.6 % in xeno-canto and 0.1 % in iNaturalist. 37 species have no North-African recording in xeno-canto at all.
- The exceptions are species centred on North Africa: Common Bulbul (30 % from North Africa) and Thekla's Lark (18 %). These are also among the cleanest detections tonight.
- The Maghreb and desert specialists expected at Bouhedma have only a few dozen recordings in total, and BirdNET 2.4 has no label for them. Examples: Thick-billed Lark, Fulvous Chatterer, Maghreb Magpie, Temminck's Lark, African Chaffinch, Mourning Wheatear, Cream-coloured Courser, Lanner Falcon and Bonelli's Eagle.
- **Plausible consequence:** the false positives tonight are European wetland birds (Mallard, Little Grebe, Reed Warbler, Teal) triggered by a frog chorus. The real specialists of the site were not detected. The cause could be that they were silent or absent on this night, or that the models know them poorly.

Caveats:
- GBIF holds only the curated Macaulay archive (181,557 bird records), not all eBird audio.
- The models' actual training subsets are filtered and balanced versions of these archives.

---

## 8. Limitations

- **No human listening.** All verdicts are evidence-based estimates. The spectrogram review is visual.
- **One night and one recorder.** The recorder sits about 6 km outside the mapped park.
- The reference check uses Perch embeddings. This may favour Perch slightly, but it is independent of BirdNET.
- The species lists depend on GBIF coverage, which is itself thin for Tunisia (see Section 7).

**Next step:** an expert listens to about 20 clips per species across score bins (`verify/candidates` gives the sample). Then fit a logistic precision curve per species, as in Wood & Kahl (2024).

---

## 9. Files

| Path | Content |
|---|---|
| `figures/` | All figures above |
| `tables/species_verdicts.csv` | One row per species: minutes per model, reference support, spectrogram verdict, GBIF records, hours, verdict |
| `tables/nonbird_summary.csv` | Non-bird sound groups per model |
| `tables/training_bias_species.csv` | Archive recordings per expected species (total, Europe, North Africa, Tunisia), with model label availability |
| `../../analysis/model_comparison/` | All scripts, species lists, GBIF counts, metrics and the detection summary (`verify/minute_presence.parquet`) |

Raw model outputs (about 70 MB of CSV) and the xeno-canto audio are not in the repository. The audio is under CC licences; the XC numbers are listed in `verify/ref_windows.json`. To regenerate, see [`analysis/model_comparison/README.md`](../../analysis/model_comparison/README.md).

## Sources

- Kahl, S. et al. (2021). BirdNET: A deep learning solution for avian diversity monitoring. *Ecological Informatics* 61: 101236.
- van Merriënboer, B. et al. (2025). Perch 2.0: The Bittern Lesson for Bioacoustics. https://arxiv.org/abs/2508.04665
- Wood, C. M. & Kahl, S. (2024). Guidelines for appropriate use of BirdNET scores and other detector outputs. *Journal of Ornithology* 165: 777–782.
- Pérez-Granados, C. & Funosas, D. Optimisation of passive acoustic bird surveys: a global assessment of BirdNET settings.
- GBIF occurrence API (https://www.gbif.org). Datasets:
  - xeno-canto `b1047888-ae52-4179-9dd5-5448ea342a24`
  - Macaulay Library `7f6dd0f7-9ed4-49c0-bb71-b2a9c7fed9f1`
  - iNaturalist research-grade `50c9509d-22c7-4a22-a47d-8c48425ef4a7`
  - Animal Sound Archive Berlin `b7ec1bf8-819b-11e2-bad2-00145eb45e9a`
- xeno-canto reference recordings (https://xeno-canto.org); XC numbers in `verify/ref_windows.json`.
