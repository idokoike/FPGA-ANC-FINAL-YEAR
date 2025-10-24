// ============================================================================
// FXLMS (Filtered-X Least Mean Squares) Algorithm Implementation
// ============================================================================

#include "fxlms.h"
#include <string.h>

// Initialize FXLMS filter
void fxlms_init(fxlms_t *fxlms) {
    int i;

    // Initialize filter coefficients to zero
    for (i = 0; i < FXLMS_FILTER_LENGTH; i++) {
        fxlms->w[i] = 0.0f;
        fxlms->x_buf[i] = 0.0f;
        fxlms->x_filt_buf[i] = 0.0f;
    }

    // Initialize secondary path model (placeholder - should be identified)
    for (i = 0; i < FXLMS_SEC_PATH_LENGTH; i++) {
        fxlms->s[i] = (i == 0) ? 1.0f : 0.0f;  // Default: direct path
    }

    fxlms->mu = FXLMS_MU;
    fxlms->filter_len = FXLMS_FILTER_LENGTH;
    fxlms->sec_path_len = FXLMS_SEC_PATH_LENGTH;
}

// Process one sample through FXLMS algorithm
float fxlms_process(fxlms_t *fxlms, float ref_signal, float error_signal) {
    int i;
    float output = 0.0f;
    float filtered_x = 0.0f;

    // Shift reference signal buffer
    for (i = fxlms->filter_len - 1; i > 0; i--) {
        fxlms->x_buf[i] = fxlms->x_buf[i-1];
    }
    fxlms->x_buf[0] = ref_signal;

    // Calculate filter output (anti-noise signal)
    for (i = 0; i < fxlms->filter_len; i++) {
        output += fxlms->w[i] * fxlms->x_buf[i];
    }

    // Filter reference signal through secondary path model
    for (i = 0; i < fxlms->sec_path_len; i++) {
        if (i < fxlms->filter_len) {
            filtered_x += fxlms->s[i] * fxlms->x_buf[i];
        }
    }

    // Shift filtered reference buffer
    for (i = fxlms->filter_len - 1; i > 0; i--) {
        fxlms->x_filt_buf[i] = fxlms->x_filt_buf[i-1];
    }
    fxlms->x_filt_buf[0] = filtered_x;

    // Update filter coefficients using LMS algorithm
    for (i = 0; i < fxlms->filter_len; i++) {
        fxlms->w[i] += fxlms->mu * error_signal * fxlms->x_filt_buf[i];
    }

    return output;
}

// Update secondary path model coefficients
void fxlms_update_secondary_path(fxlms_t *fxlms, float *sec_path_coeffs, int length) {
    int i;
    int copy_len = (length < fxlms->sec_path_len) ? length : fxlms->sec_path_len;

    for (i = 0; i < copy_len; i++) {
        fxlms->s[i] = sec_path_coeffs[i];
    }

    // Zero pad if necessary
    for (i = copy_len; i < fxlms->sec_path_len; i++) {
        fxlms->s[i] = 0.0f;
    }
}
