# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an **HVAC Noise Spectral Analysis Tool** designed to analyze audio recordings of HVAC systems to identify spectral characteristics and inform DSP algorithm design. The tool processes MP3/WAV audio files and generates comprehensive frequency domain analysis including FFT spectra, power spectral density, spectrograms, and dominant frequency identification.

## Core Architecture

### Main Component: `HVACNoiseAnalyzer` Class (analysis.py:17-413)

The codebase is built around a single main class that handles all analysis operations:

**Key Analysis Methods:**
- `load_audio()` - Uses librosa to load and resample audio to 48kHz
- `compute_fft_spectrum()` - Performs FFT for frequency analysis
- `compute_psd()` - Uses Welch's method for power spectral density estimation (nperseg=4096)
- `identify_peaks()` - Finds dominant frequencies using scipy.signal.find_peaks (prominence=10)
- `compute_spectrogram()` - STFT-based time-frequency analysis (n_fft=2048, hop_length=512)
- `analyze_frequency_bands()` - Categorizes energy into 6 frequency bands

**Frequency Band Definitions (analysis.py:86-93):**
- Low: 20-200 Hz
- Mid-Low: 200-500 Hz
- Mid: 500-2000 Hz
- Mid-High: 2-5 kHz
- High: 5-10 kHz
- Very High: 10-20 kHz

### Workflow

1. **Single File Analysis:** `analyze_file()` processes one audio file and generates:
   - PNG visualization with 6 subplots (waveform, FFT, PSD, spectrogram, band energy, metrics table)
   - JSON results file with numerical data

2. **Batch Analysis:** `batch_analyze()` processes multiple files and additionally creates:
   - Comparative analysis plots showing PSD overlays, frequency distributions, band energy comparisons

3. **Output Organization:** All results saved to configurable output directory (default: `hvac_analysis_results/`)

## Running Analysis

### Setup Environment

```bash
# Install required dependencies
pip install numpy scipy matplotlib librosa
```

### Single File Analysis

```python
analyzer = HVACNoiseAnalyzer(target_sr=48000)
analyzer.analyze_file('path/to/audio.mp3', output_dir='analysis_results')
```

### Batch Analysis (Recommended)

```python
analyzer = HVACNoiseAnalyzer(target_sr=48000)
audio_files = ['hvac_recording_1.mp3', 'hvac_recording_2.mp3', ...]
analyzer.batch_analyze(audio_files, output_dir='hvac_analysis_results')
```

### Running Main Script

```bash
# Edit audio_files list in main() function (analysis.py:426-442)
python analysis.py
```

## Key Technical Details

### Sample Rate
- Default target sample rate: **48000 Hz** (configurable via constructor)
- All audio automatically resampled to this rate for consistent analysis

### Peak Detection Parameters
- Prominence threshold: 10 dB
- Distance between peaks: 20 samples
- Returns top 10 peaks by default

### Spectral Analysis Settings
- FFT: Uses full signal length
- Welch PSD: nperseg=4096, scaling='density'
- STFT: n_fft=2048, hop_length=512
- Magnitude in dB: `20 * log10(magnitude)` for FFT, `10 * log10(psd)` for PSD

### Statistical Metrics Computed
- RMS (Root Mean Square)
- Peak Amplitude
- Crest Factor (Peak/RMS ratio)
- Zero Crossing Rate

## Data Files in Repository

The repository contains 14 HVAC noise samples (`hvac_recording_1.mp3` through `hvac_recording_14.mp3`) with varying characteristics documented in "Analysis of HVAC noises.pdf". Key findings:

- **Low frequency dominant samples:** 1, 2, 3, 6, 7, 9, 11 (20-500 Hz range)
- **Mid frequency samples:** 8, 13, 14 (harmonics at 375-3527 Hz)
- **High frequency sample:** 4, 10 (~6.9 kHz dominant)
- **Very quiet sample:** 5, 12 (very low RMS ~0.0004, high crest factor >64)

## Modifying Analysis

### Changing Frequency Bands
Edit the `bands` dictionary in `analyze_frequency_bands()` (analysis.py:86-93)

### Adjusting Peak Detection Sensitivity
Modify `prominence` parameter in `identify_peaks()` call (analysis.py:136)

### Changing Visualization Focus Range
Most plots focus on 0-5 kHz range - adjust `xlim` parameters in `plot_analysis()` (analysis.py:196, 208, etc.)

### Output Format Customization
- Modify `plot_analysis()` for visualization changes (analysis.py:173-274)
- Modify `save_results()` for JSON output format (analysis.py:276-311)

## Important Notes

- The analyzer processes mono audio only (stereo automatically converted)
- Small epsilon (1e-10) added to prevent log(0) errors in dB calculations
- All numpy arrays automatically converted to Python native types for JSON serialization
- Analysis results stored in `self.results` dictionary with filenames as keys
