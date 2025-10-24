# Presentation Quick Reference Guide

## Before You Start

1. **Connect Hardware:**
   - BLUE jack (LINE IN): HVAC noise source
   - GREEN jack (LINE OUT): Headphones/speakers
   - USB-Blaster: Connected to PC
   - Power on DE1-SoC board

2. **Open Terminal:** You'll need a terminal for commands

---

## Complete Demo Flow

### Option 1: Full Build (From Scratch)

#### 1. Compile Hardware (5-10 minutes)

```bash
cd /home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC
export PATH="/home/ikenna/Work/vlsi/Quartus/quartus/bin:$PATH"
quartus_sh --flow compile DE1_SoC_FXLMS_ANC
```

Wait for: **"Quartus Prime Full Compilation was successful"**

#### 2. Program FPGA (10 seconds)

```bash
quartus_pgm -c "DE-SoC" -m jtag -o "p;output_files/DE1_SoC_FXLMS_ANC.sof@2"
```

Wait for: **"100% (Success)"**

#### 3. Build Software (5 seconds)

```bash
cd software/fxlms_app
export PATH="/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/gnu/H-x86_64-pc-linux-gnu/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/sdk2/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/bin:$PATH"
make clean && make
```

Wait for: **"Info: (main.elf) 26 KBytes program size"**

#### 4. Download and Run (5 seconds)

```bash
/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/nios2-download -g main.elf
nios2-terminal
```

---

### Option 2: Quick Demo (Hardware Already Compiled)

If FPGA is already programmed, use this **one-line command:**

```bash
cd /home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC/software/fxlms_app && export PATH="/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/gnu/H-x86_64-pc-linux-gnu/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/sdk2/bin:/home/ikenna/Work/vlsi/Quartus/nios2eds/bin:$PATH" && make clean && make && /home/ikenna/Work/vlsi/Quartus/nios2eds/bin/nios2-download -g main.elf && nios2-terminal
```

**Total time:** ~15 seconds

---

## What You'll See

### Terminal Output:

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
Full volume... (10 sec, gain: 100%, reduction starts in 0 sec)

*** STARTING GRADUAL VOLUME REDUCTION ***

Reducing... (11 sec, gain: 93%)
Reducing... (12 sec, gain: 86%)
Reducing... (13 sec, gain: 79%)
...
Reducing... (20 sec, gain: 5%)

Reduced... (21 sec, gain: 5% steady)
Reduced... (22 sec, gain: 5% steady)
...
```

### What You'll Hear:

- **Seconds 0-10:** Full original HVAC noise
- **Seconds 10-20:** Smooth gradual volume reduction (no clicks!)
- **After 20:** Very quiet (5% volume)

---

## Talking Points During Demo

### Phase 1: Introduction (Show terminal)
*"This is a real-time HVAC noise reduction system running on an FPGA with a Nios II processor."*

### Phase 2: First 10 Seconds (Full Volume)
*"Initially, you can hear the full HVAC noise at 100% volume. The system is passing through the audio unchanged."*

### Phase 3: Seconds 10-20 (Fading)
*"Now the system is gradually reducing the volume from 100% down to 5%. Notice how smooth the transition is - no clicks or artifacts. This is using a linear gain interpolation at 48,000 samples per second."*

### Phase 4: After 20 Seconds (Steady State)
*"The volume is now steady at 5% - you can still hear the HVAC noise, but it's much quieter and less intrusive."*

---

## Key Technical Points to Mention

1. **Hardware:** DE1-SoC FPGA with Cyclone V, Nios II/e soft-core processor
2. **Codec:** WM8731 audio codec, I2S digital audio, I2C control
3. **Sample Rate:** 48 kHz (industry standard)
4. **Algorithm:** Real-time linear gain fade (smooth, click-free)
5. **Memory:** 26 KB program, 33 KB free for stack/heap
6. **Processor:** Tiny configuration (no hardware multiply/divide)

---

## Emergency Troubleshooting

### No Audio Output:
```bash
# Re-download program
/home/ikenna/Work/vlsi/Quartus/nios2eds/bin/nios2-download -g main.elf
```

### Terminal Not Showing Output:
```bash
# Restart terminal
# Press Ctrl-C first, then:
nios2-terminal
```

### FPGA Not Programmed:
```bash
cd /home/ikenna/Downloads/FPGA/DE1_SoC_FXLMS_ANC
export PATH="/home/ikenna/Work/vlsi/Quartus/quartus/bin:$PATH"
quartus_pgm -c "DE-SoC" -m jtag -o "p;output_files/DE1_SoC_FXLMS_ANC.sof@2"
```

### Check Cable Connection:
```bash
jtagconfig
# Should show: 1) DE-SoC [2-2]
```

---

## Files to Show (If Needed)

### Main Application Code:
```bash
cat software/fxlms_app/main.c | less
# Press 'q' to quit
```

### Key Algorithm (Lines 89-101):
```c
if (fade_started && fade_samples < FADE_SAMPLES) {
    fade_samples++;
    float fade_progress = (float)fade_samples / (float)FADE_SAMPLES;
    gain = 1.0f - fade_progress * (1.0f - target_gain);
} else if (fade_started) {
    gain = target_gain;  // Stay at 5%
} else {
    gain = 1.0f;  // Full volume
}
```

### Platform Designer System:
- Open Quartus
- Tools → Platform Designer
- Open `Audio.qsys`
- Show Nios II, memory, peripherals

---

## Backup Plan

If live demo fails, show:

1. **Pre-recorded video** (if you have one)
2. **Code walkthrough** in `main.c`
3. **Block diagram** in `Audio.qsys`
4. **Compilation logs** showing successful build
5. **Terminal output logs** (copy from above)

---

## Time Estimates

- **Full build from scratch:** ~15 minutes
- **Program FPGA only:** ~10 seconds
- **Rebuild software only:** ~15 seconds
- **Download and run:** ~5 seconds
- **Demo duration:** ~30 seconds (full fade cycle)

---

## Recommended Demo Order

1. **Start with hardware already programmed** (save time)
2. **Show terminal with commands** (one-line build)
3. **Play HVAC noise** (let it run while building)
4. **Download program** (~5 seconds)
5. **Let it run for 30 seconds** (show full fade)
6. **Explain algorithm** while it's running
7. **Show code** (main.c, fade logic)
8. **Questions**

---

## Exit Terminal

```bash
# Press Ctrl-C to exit nios2-terminal
```

---

## System Specifications (For Q&A)

- **FPGA:** Cyclone V SoC (5CSEMA5F31C6)
- **Processor:** Nios II/e (Tiny, 32-bit RISC)
- **Clock:** 50 MHz system clock
- **Memory:** 59 KB on-chip RAM
- **Peripherals:** JTAG UART, I2C master, Audio FIFO
- **Audio:** WM8731 codec, 16-bit stereo, 48 kHz
- **Interface:** I2S (audio data), I2C (configuration)
- **Latency:** Minimal (~20 μs buffer latency)
- **Power:** ~1-2W typical

---

## Good Luck! 🎤
