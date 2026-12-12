#!/bin/bash
# Full-night runs, all species, low floor so thresholds/sensitivity/filters can be applied afterwards.
cd "${BH_WORK:-$(dirname "$0")}"
IN="${BH_DATA:-$(cd "$(dirname "$0")/../.." && pwd)/data/processed/extracted/Data}"
for spec in "bn24|--birdnet 2.4 --overlap 2" "bn30|--birdnet 3.0 --overlap 2" "perch|--use_perch --overlap 2.5"; do
  name=${spec%%|*}; args=${spec#*|}
  echo "$(date +%T) start $name ($args)"
  .venv/bin/python -m birdnet_analyzer.analyze $IN -o runs/$name $args --min_conf 0.001 --top_n 20 --rtype parquet csv --quiet
  echo "$(date +%T) done $name exit $?"
done
