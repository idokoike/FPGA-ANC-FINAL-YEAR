# DE1-SoC FXLMS Active Noise Cancellation System

Gradual HVAC noise reduction using the DE1-SoC FPGA board and WM8731 audio codec.

## System Overview

- **FPGA Platform:** DE1-SoC (Cyclone V)
- **Processor:** Nios II Gen2 (Tiny configuration)
- **Audio Codec:** WM8731 (I2S interface, I2C configuration)
- **Sample Rate:** 48 kHz
- **Algorithm:** Gradual volume fade (100% → 5% over 10 seconds)

## Hardware Setup

1. **Connect Audio Sources:**
   - **BLUE jack (LINE IN):** HVAC noise source
   - **GREEN jack (LINE OUT):** Headphones or speakers

2. **Connect DE1-SoC Board:**
   - Connect USB-Blaster cable to PC
   - Power on the DE1-SoC board

## Complete Build and Run Process

### Step 1: Compile Hardware (Quartus)

From the project root directory:

```bash
cd /home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC
export PATH="/home/ikenna/Work/vlsi/Quartus/quartus/bin:$PATH"
quartus_sh --flow compile DE1_SoC_FXLMS_ANC
```

### Step 2: Program FPGA

```bash
export PATH="/home/ikenna/Work/vlsi/Quartus/quartus/bin:$PATH"
quartus_pgm -c "DE-SoC" -m jtag -o "p;output_files/DE1_SoC_FXLMS_ANC.sof@2"
```

### Step 3: Build Nios II Software

Navigate to the application directory:

```bash
cd software/fxlms_app
```

Set up Nios II toolchain paths:

```bash
export PATH="/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/gnu/H-x86_64-pc-linux-gnu/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/sdk2/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/bin:$PATH"
```

Build the software:

```bash
make clean
make
```

### Step 4: Download Software to FPGA

```bash
/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/nios2-download -g main.elf
```

### Step 5: Monitor Output

Open JTAG terminal to view status messages:

```bash
nios2-terminal
```

Press `Ctrl-C` to exit the terminal.

## Quick Rebuild and Download (During Presentation)

If you only need to rebuild and download the software (hardware already programmed):

```bash
cd /home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/software/fxlms_app
export PATH="/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/gnu/H-x86_64-pc-linux-gnu/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/sdk2/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/bin:$PATH"
make clean && make
/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/nios2-download -g main.elf
nios2-terminal
```

## System Operation

The system performs gradual HVAC noise reduction:

1. **0-10 seconds:** Full HVAC volume (100%) - original noise
2. **10-20 seconds:** Gradual linear fade (100% → 5%)
3. **After 20 seconds:** Steady at 5% volume

Terminal output shows real-time status:
- Current elapsed time
- Current gain percentage
- Countdown to fade start
- Fade progress

## Project Structure

```
DE1_SoC_FXLMS_ANC/
├── DE1_SoC_FXLMS_ANC.qpf          # Quartus project file
├── DE1_SoC_FXLMS_ANC.qsf          # Quartus settings file
├── DE1_SoC_top.v                   # Top-level Verilog module
├── Audio.qsys                      # Platform Designer system
├── output_files/                   # Compiled FPGA bitstream
│   └── DE1_SoC_FXLMS_ANC.sof      # SRAM Object File (program FPGA)
├── software/
│   ├── fxlms_bsp/                 # Board Support Package
│   └── fxlms_app/                 # Application code
│       ├── main.c                 # Main application
│       ├── AUDIO.c/h              # Audio codec driver
│       ├── I2C.c/h                # I2C driver for codec config
│       └── Makefile               # Build configuration
└── README.md                       # This file
```

## Troubleshooting

### Audio not working
- Check cable connections (BLUE for input, GREEN for output)
- Verify FPGA is programmed (Step 2)
- Ensure software is downloaded (Step 4)
- Check volume levels on external audio source

### Build errors
- Verify Quartus path: `/home/ikenna/Work/vlsi/Quartus/`
- Ensure Nios II EDS is properly installed
- Check that Audio.sopcinfo exists in project root

### Download errors
- Check USB-Blaster connection
- Verify FPGA is powered on
- Try unplugging and replugging USB cable
- Run `jtagconfig` to check cable detection

## Key Files for Presentation

- **main.c** - Demonstrates gradual volume fade algorithm
- **AUDIO.c/h** - WM8731 codec configuration and I2S interface
- **I2C.c/h** - I2C protocol implementation for codec control
- **Audio.qsys** - Platform Designer system showing Nios II integration

## Performance Metrics

- **Binary Size:** 26 KB (code + initialized data)
- **Free Memory:** 33 KB (stack + heap)
- **Processing Rate:** 48,000 samples/second
- **Latency:** Minimal (direct ADC → processing → DAC path)
- **Smooth Fade:** No clicks or artifacts (linear gain interpolation)

## Technical Details

- **Processor:** Nios II/e (Tiny, no hardware multiply/divide)
- **On-Chip Memory:** 59 KB total
- **Peripherals:** JTAG UART, PIO, I2C, Audio FIFO
- **Compiler Flags:** `-O0 -g -mno-hw-mul -mno-hw-div -mgpopt=global`
