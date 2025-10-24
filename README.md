# FPGA-Based Active Noise Cancellation for HVAC Systems

This repository contains the complete implementation of an FPGA-based active noise cancellation (ANC) system targeting HVAC noise reduction using the Filtered-X Least Mean Squares (FxLMS) algorithm.

## Project Overview

- **Target Platform**: Intel Cyclone V SoC (DE1-SoC Development Board)
- **Algorithm**: FxLMS (Filtered-X Least Mean Squares)
- **Filter Length**: 128 taps (adaptive filter), 64 taps (secondary path)
- **Arithmetic**: Q15 fixed-point
- **Sampling Rate**: 48 kHz
- **Target Frequency Band**: 50-500 Hz (low-frequency HVAC noise)

## Repository Structure

```
.
├── analysis/               # Python/MATLAB analysis scripts
│   ├── analysis_hvac_systems.py       # Spectral analysis with HVAC system names
│   ├── noise_cancellation_demo.py     # FxLMS implementation and demo
│   ├── analysis.py                    # Core analysis functions
│   ├── ANC_LMS_FIR.m                  # MATLAB reference implementation
│   └── CLAUDE.md                      # AI assistant project documentation
├── data/                   # HVAC audio recordings
│   ├── hvac_recording_1.mp3           # Residential Split AC - Indoor Unit 1
│   ├── hvac_recording_2.mp3           # Residential Split AC - Indoor Unit 2
│   └── ...                            # (14 recordings total)
├── hardware/               # FPGA design files
│   ├── DE1_SoC_FXLMS_ANC.v           # Top-level Verilog module
│   ├── DE1_SoC_FXLMS_ANC.qpf         # Quartus project file
│   ├── DE1_SoC_FXLMS_ANC.qsf         # Quartus settings file
│   ├── Audio.qsys                     # Qsys system integration
│   ├── software/                      # Embedded C code (if applicable)
│   ├── ip/                            # Custom IP cores
│   └── README.md                      # Hardware-specific documentation
└── README.md               # This file
```

## Getting Started

### Prerequisites

**For Analysis (Python):**
- Python 3.7+
- NumPy
- SciPy
- Matplotlib
- librosa

Install dependencies:
```bash
cd analysis
pip install numpy scipy matplotlib librosa
```

**For FPGA Development:**
- Intel Quartus Prime (tested with version 18.1 or later)
- DE1-SoC Development Board (Cyclone V 5CSEMA5F31C6)
- Intel SoC EDS (Embedded Design Suite) for software development
- Audio codec (WM8731) drivers

### Running the Analysis

#### 1. Spectral Analysis

Analyzes HVAC noise recordings to characterize frequency content:

```bash
cd analysis
python analysis_hvac_systems.py
```

This generates:
- Individual spectral analysis plots for all 14 HVAC systems
- Comparative analysis showing all systems overlaid
- JSON files with numerical results

Output directory: `hvac_analysis_results/`

#### 2. Noise Cancellation Demo

Demonstrates FxLMS algorithm performance on recorded HVAC samples:

```bash
cd analysis
python noise_cancellation_demo.py
```

This generates:
- Before/after waveform comparisons
- Generated anti-noise signals
- Frequency domain analysis
- Performance metrics (dB reduction, RMS values)

Output directory: `cancellation_results/`

### FPGA Implementation

#### 1. Open Project in Quartus

```bash
cd hardware
quartus DE1_SoC_FXLMS_ANC.qpf
```

#### 2. Compile Design

- Open Quartus Prime
- File → Open Project → `DE1_SoC_FXLMS_ANC.qpf`
- Processing → Start Compilation
- Wait for compilation (approximately 10-15 minutes)

#### 3. Program FPGA

- Connect DE1-SoC board via USB Blaster
- Tools → Programmer
- Add File → `output_files/DE1_SoC_FXLMS_ANC.sof`
- Start programming

#### 4. Run Software (if applicable)

See `hardware/software/README.md` for instructions on compiling and running embedded C code.

## HVAC Sample Categories

The 14 HVAC recordings are organized into 6 categories:

1. **Residential Split-Type AC Units** (4 samples)
   - `hvac_recording_1.mp3` - Indoor Unit 1
   - `hvac_recording_2.mp3` - Indoor Unit 2
   - `hvac_recording_5.mp3` - Low Speed Mode
   - `hvac_recording_13.mp3` - Indoor Unit 3

2. **Office AC Units** (3 samples)
   - `hvac_recording_6.mp3` - Ceiling Cassette Unit
   - `hvac_recording_11.mp3` - Ducted System
   - `hvac_recording_14.mp3` - VRF Unit

3. **Ducted Ventilation Systems** (3 samples)
   - `hvac_recording_3.mp3` - Centrifugal Fan
   - `hvac_recording_7.mp3` - Axial Fan
   - `hvac_recording_9.mp3` - Supply Duct

4. **Commercial Kitchen Ventilation** (2 samples)
   - `hvac_recording_4.mp3` - High Speed
   - `hvac_recording_10.mp3` - Standard

5. **Bakery Heating Vent** (1 sample)
   - `hvac_recording_8.mp3` - Heating Vent

6. **Automotive AC** (1 sample)
   - `hvac_recording_12.mp3` - Car AC Unit

## Key Results

- **Low-frequency systems** (60-500 Hz): **15.7 dB** average noise reduction (peak: 22.5 dB)
- **Mid-frequency systems** (500-2000 Hz): **12.0 dB** average reduction
- **High-frequency systems** (>5 kHz): **3.7 dB** (limited by causality constraints)

### Resource Utilization (Cyclone V)
- Logic Elements: 5.7%
- DSP Blocks: 2.7%
- Memory: 0.7%
- Power Consumption: 190.3 mW

## Algorithm Parameters

The FxLMS algorithm can be tuned by modifying these parameters:

**In Python (`noise_cancellation_demo.py`):**
```python
fxlms = FxLMS_NoiseCancellation(
    L=128,           # Adaptive filter length
    M=64,            # Secondary path filter length
    mu=0.005,        # Step size (learning rate)
    target_sr=48000  # Sampling rate
)
```

**In FPGA (Verilog/VHDL parameters):**
- See `hardware/README.md` for hardware-specific tuning

## Replicating the Results

### Step 1: Verify Analysis
```bash
cd analysis
python analysis_hvac_systems.py
python noise_cancellation_demo.py
```

### Step 2: Compile FPGA Design
- Open Quartus project
- Run full compilation
- Verify resource utilization matches reported values

### Step 3: Test on Hardware
- Program FPGA
- Connect audio codec
- Play HVAC recordings through system
- Measure noise reduction

## Troubleshooting

### Python Analysis Issues

**Import errors:**
```bash
pip install --upgrade numpy scipy matplotlib librosa
```

**Audio loading errors:**
```bash
# Install ffmpeg (for MP3 support)
sudo apt install ffmpeg  # Linux
brew install ffmpeg      # macOS
```

### FPGA Compilation Issues

**Timing violations:**
- Check `output_files/DE1_SoC_FXLMS_ANC.sta.rpt`
- May need to adjust clock constraints

**Resource overflow:**
- Reduce filter length (L, M parameters)
- Optimize fixed-point precision

## Contributing

This is a final year project repository. For questions or issues, please open a GitHub issue.

## License

This project is for academic purposes. Please cite appropriately if using in your research.

## References

- Kuo, S. M., & Morgan, D. R. (1996). *Active Noise Control Systems: Algorithms and DSP Implementations*
- Elliott, S. J. (2001). *Signal Processing for Active Control*
- Intel Cyclone V Device Handbook

## Contact

For questions about replicating this project, please refer to the code documentation or open an issue on GitHub.
