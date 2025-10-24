# FXLMS Software Build Instructions

This directory contains the Nios II software for the FXLMS Active Noise Cancellation system.

## Prerequisites

1. Compile the Quartus project and generate the .sof file
2. Program the FPGA with the compiled bitstream
3. Ensure Nios II EDS (Embedded Design Suite) is installed at:
   `/home/ikenna/Work/vlsi/Quartus/nios2eds/`

## Environment Setup

Set up the Nios II toolchain paths:

```bash
export PATH="/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/gnu/H-x86_64-pc-linux-gnu/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/sdk2/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/bin:$PATH"
```

## Building the Software

### Method 1: Quick Build (Recommended for Presentation)

Navigate to application directory and build:

```bash
cd /home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/software/fxlms_app
export PATH="/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/gnu/H-x86_64-pc-linux-gnu/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/sdk2/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/bin:$PATH"
make clean
make
```

### Method 2: Full Rebuild (If BSP Needs Regeneration)

#### Step 1: Generate the BSP (Board Support Package)

From the `software` directory:

```bash
cd software
/home/ikenna/Work/vlsi/Quartus/nios2eds/sdk2/bin/nios2-bsp hal fxlms_bsp ../Audio.sopcinfo \
    --cpu-name nios2_gen2_0 \
    --set hal.enable_c_plus_plus false \
    --set hal.enable_reduced_device_drivers false \
    --set hal.enable_small_c_library false \
    --set hal.sys_clk_timer none \
    --set hal.timestamp_timer none
```

#### Step 2: Build the BSP

```bash
cd fxlms_bsp
/home/ikenna/Work/vlsi/Quartus/nios2eds/sdk2/bin/nios2-bsp-generate-files --bsp-dir . --settings settings.bsp
make
cd ..
```

#### Step 3: Generate Application Makefile (if needed)

```bash
cd fxlms_app
/home/ikenna/Work/vlsi/Quartus/nios2eds/sdk2/bin/nios2-app-generate-makefile \
    --bsp-dir ../fxlms_bsp \
    --app-dir . \
    --src-files "main.c AUDIO.c I2C.c debug.c"
```

#### Step 4: Build the Application

```bash
export PATH="/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/gnu/H-x86_64-pc-linux-gnu/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/sdk2/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/bin:$PATH"
make clean
make
```

## Download and Run

### Download Program to FPGA

```bash
/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/nios2-download -g main.elf
```

### Monitor Output (JTAG Terminal)

```bash
nios2-terminal
```

Press `Ctrl-C` to exit the terminal.

## One-Line Commands for Presentation

### Rebuild and Download:

```bash
cd /home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/software/fxlms_app && export PATH="/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/gnu/H-x86_64-pc-linux-gnu/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/sdk2/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/bin:$PATH" && make clean && make && /home/ikenna/Work/vlsi/Quartus/nios2eds/bin/nios2-download -g main.elf && nios2-terminal
```

## Project Structure

```
software/
├── fxlms_bsp/              # Board Support Package (generated)
│   ├── settings.bsp        # BSP configuration
│   ├── Makefile            # BSP build rules
│   └── HAL/                # Hardware Abstraction Layer
├── fxlms_app/              # Application code
│   ├── main.c              # Main application (gradual volume fade)
│   ├── AUDIO.c/h           # WM8731 audio codec driver
│   ├── I2C.c/h             # I2C communication driver
│   ├── debug.c/h           # Debug utilities
│   ├── my_includes.h       # Common includes
│   ├── Makefile            # Application build rules
│   └── main.elf            # Compiled executable
└── README.md               # This file
```

## Application Features

The current application implements **gradual HVAC noise reduction**:

- **0-10 seconds:** Full volume (100%) - hear original HVAC noise
- **10-20 seconds:** Gradual linear fade (100% → 5%)
- **After 20 seconds:** Steady at 5% volume

### Key Parameters (main.c)

```c
#define SAMPLE_RATE 48000       // 48 kHz sampling rate
#define DELAY_SECONDS 10        // Time before fade starts
#define FADE_SECONDS 10         // Duration of fade
float target_gain = 0.05f;      // Final volume (5%)
```

## Build Output

Expected build output:

```
Info: (main.elf) 26 KBytes program size (code + initialized data).
Info:            33 KBytes free for stack + heap.
```

## Terminal Output

When running, you should see:

```
========================================
GRADUAL HVAC NOISE REDUCTION
========================================
Initializing audio codec...
Audio codec initialized
  Sample rate: 48 kHz
  Input: LINE IN (BLUE jack) - HVAC noise
  Output: LINE OUT (GREEN jack)

OPERATION:
  1. First 10 seconds: Full HVAC volume (100%)
  2. Next 10 seconds: Gradual reduction (100% -> 5%)
  3. After 20 seconds: Steady at 5% volume

Starting...

Full volume... (1 sec, gain: 100%, reduction starts in 9 sec)
Full volume... (2 sec, gain: 100%, reduction starts in 8 sec)
...
*** STARTING GRADUAL VOLUME REDUCTION ***
Reducing... (11 sec, gain: 93%)
Reducing... (12 sec, gain: 86%)
...
Reduced... (21 sec, gain: 5% steady)
```

## Troubleshooting

### "nios2-elf-gcc: command not found"

Make sure PATH includes the full toolchain:

```bash
export PATH="/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/gnu/H-x86_64-pc-linux-gnu/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/sdk2/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/bin:$PATH"
```

### "No cable detected"

Check USB-Blaster connection:

```bash
jtagconfig
```

Should show: `1) DE-SoC [2-2]`

### "Permission denied" on nios2-download

The FPGA might not be programmed. Program it first:

```bash
cd /home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC
export PATH="/home/ikenna/Work/vlsi/Quartus/quartus/bin:$PATH"
quartus_pgm -c "DE-SoC" -m jtag -o "p;output_files/DE1_SoC_FXLMS_ANC.sof@2"
```

### Compilation warnings

Warnings about pointer signedness in `debug.c` are non-critical and can be ignored.

## Compiler Flags

The application is compiled with:

- `-O0`: No optimization (easier debugging)
- `-g`: Include debug symbols
- `-mno-hw-mul`: No hardware multiply (Tiny processor)
- `-mno-hw-div`: No hardware divide (Tiny processor)
- `-mgpopt=global`: Global pointer optimization
- `-Wall`: All warnings enabled

## Memory Map

Key peripherals (from Audio.sopcinfo):

- **Nios II Gen2:** Base processor
- **On-chip memory:** 0x00000000 (59 KB)
- **JTAG UART:** 0x00011050
- **I2C:** 0x00011080
- **Audio FIFO:** 0x00011040

## Source Files

- **main.c (143 lines):** Main application loop and fade logic
- **AUDIO.c (600+ lines):** WM8731 codec initialization, I2S communication
- **I2C.c (200+ lines):** I2C master protocol implementation
- **debug.c:** Debug printing utilities

## Next Steps for Development

1. Implement actual FXLMS adaptive filtering (currently disabled to avoid clicks)
2. Add secondary path estimation
3. Optimize convergence rate (μ parameter)
4. Add user controls (switches for mode, LEDs for status)
