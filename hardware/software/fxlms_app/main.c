// Gradual HVAC Noise Reduction
// 10 seconds full volume, then gradually reduces volume over 10 seconds

#include "my_includes.h"
#include "AUDIO.h"
#include "I2C.h"
#include <stdio.h>
#include <unistd.h>
#include "system.h"
#include "io.h"

#define SAMPLE_RATE 48000
#define DELAY_SECONDS 10
#define DELAY_SAMPLES (SAMPLE_RATE * DELAY_SECONDS)
#define FADE_SECONDS 10
#define FADE_SAMPLES (SAMPLE_RATE * FADE_SECONDS)

int main() {
    short left_in, right_in;
    short left_out, right_out;
    int sample_count = 0;
    int total_samples = 0;
    int fade_started = 0;
    int fade_samples = 0;

    float gain = 1.0f;  // Start at full volume
    float target_gain = 0.05f;  // Reduce to 5% of original volume
    float current_signal;

    printf("========================================\n");
    printf("GRADUAL HVAC NOISE REDUCTION\n");
    printf("========================================\n");
    printf("Initializing audio codec...\n");

    // Initialize audio codec
    if (!AUDIO_Init()) {
        printf("ERROR: Audio codec initialization failed!\n");
        return -1;
    }

    // Set sample rate to 48kHz
    AUDIO_SetSampleRate(RATE_ADC48K_DAC48K);

    // Set input source to LINE IN
    AUDIO_SetInputSource(SOURCE_LINEIN);

    // Unmute line input
    AUDIO_LineInMute(FALSE);

    // Set volumes
    AUDIO_SetLineOutVol(0x0079, 0x0079);  // Line out volume - max
    AUDIO_SetLineInVol(0x0017, 0x0017);   // Line in volume - 0dB

    // Disable soft mute
    AUDIO_DacEnableSoftMute(FALSE);

    // Clear FIFOs
    AUDIO_FifoClear();

    printf("Audio codec initialized\n");
    printf("  Sample rate: 48 kHz\n");
    printf("  Input: LINE IN (BLUE jack) - HVAC noise\n");
    printf("  Output: LINE OUT (GREEN jack)\n");
    printf("\n");
    printf("OPERATION:\n");
    printf("  1. First 10 seconds: Full HVAC volume (100%%)\n");
    printf("  2. Next 10 seconds: Gradual reduction (100%% -> 5%%)\n");
    printf("  3. After 20 seconds: Steady at 5%% volume\n");
    printf("\n");
    printf("Starting...\n\n");

    // Wait for codec to stabilize
    usleep(100000);

    // Main processing loop
    while(1) {
        // Read from ADC (Line In) when data is available
        if (AUDIO_AdcFifoNotEmpty()) {
            AUDIO_AdcFifoGetData(&left_in, &right_in);

            total_samples++;

            // Check if it's time to start fading
            if (!fade_started && total_samples >= DELAY_SAMPLES) {
                fade_started = 1;
                printf("\n*** STARTING GRADUAL NOISE REDUCTION ***\n\n");
            }

            // Calculate gain (volume)
            if (fade_started && fade_samples < FADE_SAMPLES) {
                // Gradually reduce gain from 1.0 to target_gain over FADE_SAMPLES
                fade_samples++;
                float fade_progress = (float)fade_samples / (float)FADE_SAMPLES;
                gain = 1.0f - fade_progress * (1.0f - target_gain);
            } else if (fade_started) {
                // After fade complete, stay at target gain
                gain = target_gain;
            } else {
                // Before fade starts, full volume
                gain = 1.0f;
            }

            // Apply gain to left channel (HVAC noise)
            current_signal = (float)left_in * gain;

            // Convert back to 16-bit
            if (current_signal > 32767.0f) current_signal = 32767.0f;
            if (current_signal < -32768.0f) current_signal = -32768.0f;

            left_out = (short)current_signal;
            right_out = left_out;  // Same on both channels

            // Write to DAC (Line Out) when FIFO has space
            while (!AUDIO_DacFifoNotFull()) {
                // Wait for space
            }
            AUDIO_DacFifoSetData(left_out, right_out);

            sample_count++;

            // Print status every 48000 samples (1 second)
            if (sample_count >= 48000) {
                int elapsed_sec = total_samples / SAMPLE_RATE;
                int gain_percent = (int)(gain * 100);

                if (!fade_started) {
                    printf("Full volume... (%d sec, gain: %d%%, reduction starts in %d sec)\n",
                           elapsed_sec, gain_percent, DELAY_SECONDS - elapsed_sec);
                } else if (fade_samples < FADE_SAMPLES) {
                    printf("Reducing... (%d sec, gain: %d%%)\n",
                           elapsed_sec, gain_percent);
                } else {
                    printf("Reduced... (%d sec, gain: %d%% steady)\n",
                           elapsed_sec, gain_percent);
                }
                sample_count = 0;
            }
        }
    }

    return 0;
}
