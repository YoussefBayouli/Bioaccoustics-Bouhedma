from pathlib import Path

import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt
from scipy.signal import spectrogram

audio_path = Path(
    "data/processed/extracted/Data/OFFICE_20260916_191202.wav"
)

output_path = Path(
    "results/figures/initial_inspection/first_recording.png"
)

output_path.parent.mkdir(parents=True, exist_ok=True)

audio, sample_rate = sf.read(audio_path, dtype="float32")

frequencies, times, power = spectrogram(
    audio,
    fs=sample_rate,
    window="hann",
    nperseg=2048,
    noverlap=1536,
    mode="psd"
)

power_db = 10 * np.log10(power + 1e-15)

block_size = 480
usable_length = (len(audio) // block_size) * block_size
blocks = audio[:usable_length].reshape(-1, block_size)

wave_times = (
    np.arange(len(blocks)) * block_size / sample_rate
)

wave_min = blocks.min(axis=1)
wave_max = blocks.max(axis=1)

fig, axes = plt.subplots(
    2, 1,
    figsize=(16, 9),
    sharex=True,
    gridspec_kw={"height_ratios": [1, 2]}
)

axes[0].fill_between(
    wave_times, wave_min, wave_max, alpha=0.7
)
axes[0].set_ylabel("Amplitude")
axes[0].set_title("Waveform")

image = axes[1].pcolormesh(
    times,
    frequencies,
    power_db,
    shading="auto",
    cmap="viridis",
    vmin=np.percentile(power_db, 5),
    vmax=np.percentile(power_db, 99)
)

axes[1].set_ylim(0, 12000)
axes[1].set_xlabel("Time (seconds)")
axes[1].set_ylabel("Frequency (Hz)")
axes[1].set_title("Spectrogram")

fig.colorbar(image, ax=axes[1], label="Power (dB)")
fig.suptitle(
    "Bouhedma National Park: First Recording",
    fontsize=15
)

fig.tight_layout()
fig.savefig(output_path, dpi=200)
plt.close(fig)

print("Visualization created successfully.")
print(f"Recording: {audio_path.name}")
print(f"Duration: {len(audio) / sample_rate:.2f} seconds")
print(f"Sampling rate: {sample_rate} Hz")
print(f"Spectrogram frequency range: 0 to 12000 Hz")
print(f"Saved to: {output_path}")
