# DE1-SoC FXLMS Active Noise Cancellation Project

## Project Overview

This project implements a Filtered-X Least Mean Squares (FXLMS) adaptive filter for active noise cancellation on the DE1-SoC FPGA board.

## Files Created

### Hardware (FPGA)

1. **DE1_SoC_FXLMS_ANC.v** - Top-level Verilog module
   - Instantiates the Audio Platform Designer system
   - Connects to DE1-SoC pins (audio codec, keys, switches, LEDs, 7-segment displays)
   - Location: `/home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/`

2. **Audio_hw.tcl** - Fixed component definition
   - Corrected interface definitions for Platform Designer
   - Includes: avalon_slave, clock_sink, clock_sink_reset, conduit_end
   - Unique signal roles for audio pins (XCK, ADCDAT, ADCLRC, DACDAT, DACLRC, BCLK)
   - Location: `/home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/`

3. **Audio.qsys** - Platform Designer system (already generated)
   - Contains Nios II processor and peripherals
   - Location: `/home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/`

4. **DE1_SoC_FXLMS_ANC.qsf** - Updated Quartus project file
   - Added Verilog and QSYS files to project

### Software (Nios II)

1. **main.c** - Main application
   - FXLMS algorithm integration
   - Audio codec initialization
   - Real-time audio processing loop
   - Location: `/home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/software/fxlms_app/`

2. **fxlms.c / fxlms.h** - FXLMS Algorithm implementation
   - Adaptive filter with configurable length (default: 64 taps)
   - Secondary path modeling (default: 32 taps)
   - LMS coefficient update algorithm
   - Location: `/home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/software/fxlms_app/`

3. **I2C.c / I2C.h** - I2C communication library (copied from example)
   - Used for WM8731 audio codec configuration
   - Location: `/home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/software/fxlms_app/`

4. **AUDIO.c / AUDIO.h / AUDIO_REG.h** - Audio interface library (copied from example)
   - Audio codec register definitions
   - Audio FIFO read/write functions
   - Location: `/home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/software/fxlms_app/`

5. **Supporting files** (copied from example)
   - my_includes.h, my_types.h - Common headers
   - debug.c, debug.h - Debug utilities
   - Location: `/home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/software/fxlms_app/`

6. **.project** - Eclipse project file for Nios II SBT
   - Location: `/home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/software/fxlms_app/`

7. **create-this-app** - Shell script to generate Makefile
   - Location: `/home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/software/fxlms_app/`

8. **software/README.md** - Complete build instructions

## Next Steps

### 1. Compile Hardware

```bash
cd /home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC
quartus_sh --flow compile DE1_SoC_FXLMS_ANC
```

### 2. Generate BSP and Build Software

Follow instructions in `software/README.md`:

```bash
cd software
# Generate BSP
nios2-bsp hal fxlms_bsp ../Audio.sopcinfo --cpu-name nios2_gen2_0
cd fxlms_bsp && make && cd ..

# Generate app Makefile
cd fxlms_app
./create-this-app

# Build application
make
```

### 3. Program FPGA and Run Software

```bash
# Program FPGA
quartus_pgm -m jtag -o "p;output_files/DE1_SoC_FXLMS_ANC.sof"

# Download and run software
cd software/fxlms_app
nios2-download -g fxlms_app.elf
nios2-terminal
```

## Required Modifications Before Use

### In Platform Designer (Audio.qsys)
- Verify all components are properly configured
- Ensure audio_if component exports are correctly connected
- Verify I2C PIO components are configured
- Assign proper base addresses

### In Software
1. **Update base addresses** in main.c after BSP generation:
   - I2C_SCL_BASE
   - I2C_SDA_BASE
   - AUDIO_IF_BASE

2. **Complete audio codec initialization** in init_audio_codec():
   - Add WM8731 register configuration
   - Set sample rate
   - Configure input/output paths

3. **Implement audio FIFO access**:
   - Replace placeholder AUDIO_ReadFIFO() calls
   - Replace placeholder AUDIO_WriteFIFO() calls

4. **Secondary path identification**:
   - Measure/identify actual secondary path
   - Update coefficients in fxlms_init() or use fxlms_update_secondary_path()

## FXLMS Algorithm Parameters

Current configuration in fxlms.h:
- **Filter Length**: 64 taps
- **Secondary Path Length**: 32 taps
- **Step Size (μ)**: 0.01

Adjust these parameters based on:
- Noise characteristics
- Convergence speed requirements
- Computational resources available
- Stability requirements

## Reference

Example project used as guide:
`/home/ikenna/Downloads/FPGA/DE1_SoC_Audio/`

## Notes

- The top-level Verilog expects specific signal names from Platform Designer
- Make sure signal names in DE1_SoC_FXLMS_ANC.v match your Platform Designer exports
- Audio codec requires I2C initialization before use
- FXLMS requires proper secondary path identification for optimal performance
