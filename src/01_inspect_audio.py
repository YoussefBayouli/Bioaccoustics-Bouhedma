from pathlib import Path
from datetime import datetime
import re
import numpy as np
import pandas as pd
import soundfile as sf

AUDIO_DIR = Path("data/processed/extracted")
CSV_DIR = Path("results/csv")
REPORT_DIR = Path("results/reports")

CSV_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

BLOCK_SIZE = 262144
CLIPPING_THRESHOLD = 0.999

records = []

wav_files = sorted(
    p for p in AUDIO_DIR.rglob("*")
    if p.is_file() and p.suffix.lower() == ".wav"
)

print(f"Found {len(wav_files)} WAV recordings.")
print("Inspecting audio files. Please wait...")

for index, path in enumerate(wav_files, start=1):
    try:
        with sf.SoundFile(path) as audio:
            sample_rate = audio.samplerate
            channels = audio.channels
            frames = audio.frames
            duration = frames / sample_rate
            file_format = audio.format
            subtype = audio.subtype
            file_size = path.stat().st_size

            peak = 0.0
            sum_squares = 0.0
            sample_count = 0
            clipped_samples = 0
            nonfinite_samples = 0

            while True:
                block = audio.read(
                    BLOCK_SIZE,
                    dtype="float32",
                    always_2d=True
                )

                if len(block) == 0:
                    break

                finite = np.isfinite(block)
                nonfinite_samples += int((~finite).sum())

                if not finite.all():
                    block = np.where(finite, block, 0.0)

                absolute = np.abs(block)

                peak = max(peak, float(absolute.max()))
                clipped_samples += int(
                    (absolute >= CLIPPING_THRESHOLD).sum()
                )

                sum_squares += float(
                    np.sum(block.astype(np.float64) ** 2)
                )
                sample_count += block.size

            rms = np.sqrt(sum_squares / sample_count) if sample_count else 0
            rms_dbfs = (
                20 * np.log10(rms)
                if rms > 0 else float("-inf")
            )

            peak_dbfs = (
                20 * np.log10(peak)
                if peak > 0 else float("-inf")
            )

            match = re.search(
                r"OFFICE_(\d{8})_(\d{6})",
                path.stem,
                re.IGNORECASE
            )

            timestamp = None
            if match:
                try:
                    timestamp = datetime.strptime(
                        match.group(1) + match.group(2),
                        "%Y%m%d%H%M%S"
                    ).isoformat(sep=" ")
                except ValueError:
                    pass

            records.append({
                "filename": path.name,
                "relative_path": str(path),
                "recording_timestamp": timestamp,
                "duration_seconds": round(duration, 3),
                "sample_rate_hz": sample_rate,
                "channels": channels,
                "format": file_format,
                "subtype": subtype,
                "file_size_bytes": file_size,
                "peak_amplitude": peak,
                "peak_dbfs": round(peak_dbfs, 2),
                "rms_dbfs": round(rms_dbfs, 2),
                "clipped_samples": clipped_samples,
                "nonfinite_samples": nonfinite_samples,
                "read_status": "OK"
            })

    except Exception as error:
        records.append({
            "filename": path.name,
            "relative_path": str(path),
            "read_status": f"ERROR: {error}"
        })

    if index % 50 == 0 or index == len(wav_files):
        print(f"Processed {index}/{len(wav_files)}")

df = pd.DataFrame(records)

csv_path = CSV_DIR / "audio_metadata.csv"
df.to_csv(csv_path, index=False)

successful = df[df["read_status"] == "OK"]
failed = df[df["read_status"] != "OK"]

report = []

report.append("BOUHEDMA BIOACOUSTICS AUDIO INSPECTION")
report.append("=" * 55)
report.append(f"Total WAV files found: {len(wav_files)}")
report.append(f"Successfully inspected: {len(successful)}")
report.append(f"Files with errors: {len(failed)}")

if not successful.empty:
    report.append(
        f"Total audio duration: "
        f"{successful['duration_seconds'].sum() / 3600:.2f} hours"
    )

    report.append(
        f"Average duration: "
        f"{successful['duration_seconds'].mean():.2f} seconds"
    )

    report.append(
        f"Minimum duration: "
        f"{successful['duration_seconds'].min():.2f} seconds"
    )

    report.append(
        f"Maximum duration: "
        f"{successful['duration_seconds'].max():.2f} seconds"
    )

    report.append("\nSAMPLE RATES:")
    report.append(
        successful["sample_rate_hz"].value_counts().to_string()
    )

    report.append("\nCHANNEL COUNTS:")
    report.append(
        successful["channels"].value_counts().to_string()
    )

    report.append("\nAUDIO SUBTYPES:")
    report.append(
        successful["subtype"].value_counts().to_string()
    )

    report.append("\nDURATION DISTRIBUTION:")
    report.append(
        successful["duration_seconds"].describe().to_string()
    )

    report.append(
        "\nFiles with samples at or above clipping threshold: "
        f"{int((successful['clipped_samples'] > 0).sum())}"
    )

    report.append(
        "Total samples at or above clipping threshold: "
        f"{int(successful['clipped_samples'].sum())}"
    )

    report.append(
        "Files containing nonfinite samples: "
        f"{int((successful['nonfinite_samples'] > 0).sum())}"
    )

if not failed.empty:
    report.append("\nFILES WITH ERRORS:")
    report.extend(failed["relative_path"].tolist())

report.append("\nIMPORTANT:")
report.append(
    "Clipping indicators are preliminary screening measurements."
)
report.append(
    "RMS and peak levels are not calibrated signal to noise ratios."
)
report.append(
    "No original audio files were modified."
)

report_text = "\n".join(report)

report_path = REPORT_DIR / "audio_quality_report.txt"
report_path.write_text(report_text, encoding="utf-8")

print("\nINSPECTION COMPLETE")
print(f"CSV: {csv_path}")
print(f"Report: {report_path}")
print("\n" + report_text)
