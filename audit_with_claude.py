import os
import sys
import json
import time
from pathlib import Path

from anthropic import Anthropic
from anthropic import (
    APIStatusError,
    APIConnectionError,
    RateLimitError,
)

# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent

MODEL = "claude-opus-5-5"

OUTPUT = ROOT / "results/reports/claude_project_audit.md"
DIAGNOSTICS = ROOT / "results/reports/claude_api_diagnostics.txt"

EXCLUDE_DIRS = {
    ".venv", "__pycache__", ".git",
    ".idea", ".vscode", "node_modules",
    ".pytest_cache",
}

INCLUDE_EXTENSIONS = {
    ".py", ".yaml", ".yml", ".txt",
    ".md", ".csv", ".json", ".toml",
}

MAX_FILE_SIZE = 300_000
MAX_TOKENS = 12000

# ============================================================
# API
# ============================================================

if not os.getenv("ANTHROPIC_API_KEY"):
    sys.exit(
        "ERROR: API key missing.\n"
        "Run: export ANTHROPIC_API_KEY='your_api_key'"
    )

client = Anthropic(
    api_key=os.environ["ANTHROPIC_API_KEY"]
)

# ============================================================
# COLLECT PROJECT FILES
# ============================================================

def collect_project_files():

    sections = []
    inspected = 0
    skipped = []

    print("\nCollecting project files...\n")

    for path in sorted(ROOT.rglob("*")):

        if not path.is_file():
            continue

        relative = path.relative_to(ROOT)

        if any(part in EXCLUDE_DIRS for part in relative.parts):
            continue

        if path == OUTPUT or path == DIAGNOSTICS:
            continue

        if path == Path(__file__):
            continue

        if path.suffix.lower() not in INCLUDE_EXTENSIONS:
            continue

        if path.stat().st_size > MAX_FILE_SIZE:
            skipped.append(str(relative))
            continue

        try:
            content = path.read_text(
                encoding="utf-8",
                errors="replace"
            )

            sections.append(
                f"\n\n{'=' * 60}\n"
                f"FILE: {relative}\n"
                f"{'=' * 60}\n"
                f"{content}"
            )

            inspected += 1
            print(f"[OK] {relative}")

        except OSError as exc:
            print(f"[ERROR] {relative}: {exc}")

    print(f"\nFiles collected: {inspected}")

    if skipped:
        print("\nSkipped oversized files:")
        for item in skipped:
            print(item)

    return "\n".join(sections), inspected


# ============================================================
# AUDIT INSTRUCTIONS
# ============================================================

AUDIT_PROMPT = """
Act as a senior bioacoustics researcher, ornithologist,
acoustic signal processing engineer, Python architect,
and machine learning specialist.

Perform a comprehensive scientific and technical audit
of my bird biodiversity project in Bouhedma National Park,
Sidi Bouzid, Tunisia.

REPORTED ACCOMPLISHMENT:

The command:
python src/02_visualize_recording.py

Successfully generated a visualization for:

Recording: OFFICE_20260916_191202.wav
Duration: 58 seconds
Sampling rate: 48000 Hz
Displayed frequency: 0 to 12000 Hz

Output:
results/figures/initial_inspection/first_recording.png

This is a reported accomplishment, not proof of scientific
validity.

STRICT RULES:

1. Audit only. Do not modify any files.
2. Do not execute project scripts.
3. Do not install dependencies.
4. Do not execute BirdNET or Perch.
5. Never modify original recordings.
6. Do not fabricate species, results or references.
7. Do not confuse a script existing with it working.
8. Distinguish verified evidence from assumptions.
9. Do not claim to have listened to recordings.
10. Clearly identify information that cannot be verified.

AUDIT THE FOLLOWING:

A. Project architecture and reproducibility.

B. Original archive and extracted recording status.

C. Audio metadata extraction:
   duration, sampling frequency, channels, bit depth,
   encoding, timestamps, equipment metadata, peak amplitude,
   RMS and clipping.

D. Visualization:
   waveform, spectrogram, FFT, window, overlap,
   frequency resolution, time resolution and scaling.

E. Recording quality:
   background noise, wind, rain, electrical interference,
   clipping, distortion and signal-to-noise ratio.

F. Acoustic analysis and segmentation.

G. BirdNET and Perch implementation readiness.

H. Ecological reference database and regional plausibility.

I. Manual acoustic verification and uncertainty management.

J. Dependencies, configuration and README.

REQUIRED REPORT:

1. Executive summary.
2. Verified accomplishments.
3. Partially completed tasks.
4. Tasks not started.
5. Technical weaknesses.
6. Scientific risks.
7. File-by-file assessment.
8. Project readiness assessment.
9. Prioritized recommendations.
10. Next development steps.
11. Status table.

For the status table use:

Task | Status | Evidence | Problem | Recommended action | Priority

Statuses:
COMPLETE
PARTIALLY COMPLETE
NOT STARTED
NEEDS VALIDATION
TECHNICALLY INCORRECT

Priorities:
CRITICAL
HIGH
MEDIUM
LOW

Be scientifically conservative.

The goal is to establish exactly what has been accomplished
before further processing begins.

Do not implement any recommendations.

PROJECT FILES:
"""

# ============================================================
# RESPONSE EXTRACTION
# ============================================================

def extract_response(response):

    text_parts = []
    diagnostics = []

    diagnostics.append(
        f"Model: {MODEL}"
    )

    diagnostics.append(
        f"Stop reason: {response.stop_reason}"
    )

    diagnostics.append(
        f"Stop sequence: {response.stop_sequence}"
    )

    diagnostics.append(
        f"Content blocks: {len(response.content)}"
    )

    for index, block in enumerate(response.content):

        diagnostics.append(
            f"\nBlock {index}: {block.type}"
        )

        if block.type == "text":

            diagnostics.append(
                f"Text length: {len(block.text)}"
            )

            if block.text.strip():
                text_parts.append(block.text)

        else:

            diagnostics.append(
                repr(block)[:1500]
            )

    report = "\n\n".join(text_parts)

    return report, "\n".join(diagnostics)


# ============================================================
# API REQUEST
# ============================================================

def run_audit(project_data, attempt):

    prompt = (
        AUDIT_PROMPT
        + "\n\n"
        + project_data
    )

    print(f"\nSending request to {MODEL}")
    print(f"Attempt: {attempt}")
    print("Waiting for Claude...\n")

    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    return response


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 65)
    print("BOUHEDMA BIOACOUSTICS SCIENTIFIC AUDIT")
    print("=" * 65)

    project_data, file_count = collect_project_files()

    if not project_data.strip():
        sys.exit("No project files collected.")

    diagnostics_history = []

    try:

        for attempt in range(1, 3):

            response = run_audit(
                project_data,
                attempt
            )

            report, diagnostics = extract_response(
                response
            )

            diagnostics_history.append(
                diagnostics
            )

            print("\nAPI RESPONSE:")
            print(diagnostics)

            if report.strip():

                OUTPUT.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                OUTPUT.write_text(
                    report,
                    encoding="utf-8"
                )

                DIAGNOSTICS.write_text(
                    "\n\n".join(diagnostics_history),
                    encoding="utf-8"
                )

                print("\n" + "=" * 65)
                print("AUDIT COMPLETED")
                print("=" * 65)

                print(f"\nReport: {OUTPUT}")
                print(f"Diagnostics: {DIAGNOSTICS}")

                print(
                    "\nInput tokens:",
                    response.usage.input_tokens
                )

                print(
                    "Output tokens:",
                    response.usage.output_tokens
                )

                if response.stop_reason == "max_tokens":
                    print(
                        "\nWARNING: Response reached the token limit. "
                        "The report may be incomplete."
                    )

                print("\nAudit saved successfully.")
                return

            print("\nNo usable text returned.")

            if response.stop_reason == "max_tokens":
                print(
                    "The response reached its output token limit. "
                    "A smaller request may be needed."
                )

            if attempt == 1:
                print("Retrying once after a short pause...")
                time.sleep(3)

        DIAGNOSTICS.write_text(
            "\n\n".join(diagnostics_history),
            encoding="utf-8"
        )

        print("\nBoth attempts returned no usable text.")
        print(f"Diagnostics saved to: {DIAGNOSTICS}")

        sys.exit(1)

    except RateLimitError as exc:

        print("\nAPI rate limit or account quota reached.")
        print(exc)
        sys.exit(1)

    except APIConnectionError as exc:

        print("\nConnection to Anthropic failed.")
        print(exc)
        sys.exit(1)

    except APIStatusError as exc:

        print(f"\nAPI error: HTTP {exc.status_code}")
        print(exc.message)

        if exc.status_code == 404:
            print(
                "\nCheck whether the model identifier "
                "is supported by your API account."
            )

        sys.exit(1)

    except Exception as exc:

        print(f"\nUnexpected error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()

