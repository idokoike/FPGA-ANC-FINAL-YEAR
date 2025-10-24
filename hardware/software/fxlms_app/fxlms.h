// ============================================================================
// FXLMS (Filtered-X Least Mean Squares) Algorithm Header
// ============================================================================

#ifndef FXLMS_H_
#define FXLMS_H_

#include <alt_types.h>

// FXLMS Configuration
#define FXLMS_FILTER_LENGTH    64      // Adaptive filter length
#define FXLMS_SEC_PATH_LENGTH  32      // Secondary path model length
#define FXLMS_MU               0.003   // Step size (convergence rate) - reduced for partial cancellation

// FXLMS Structure
typedef struct {
    float w[FXLMS_FILTER_LENGTH];           // Adaptive filter coefficients
    float s[FXLMS_SEC_PATH_LENGTH];         // Secondary path model coefficients
    float x_buf[FXLMS_FILTER_LENGTH];       // Reference signal buffer
    float x_filt_buf[FXLMS_FILTER_LENGTH];  // Filtered reference signal buffer
    float mu;                                // Step size
    int filter_len;                          // Filter length
    int sec_path_len;                        // Secondary path length
} fxlms_t;

// Function prototypes
void fxlms_init(fxlms_t *fxlms);
float fxlms_process(fxlms_t *fxlms, float ref_signal, float error_signal);
void fxlms_update_secondary_path(fxlms_t *fxlms, float *sec_path_coeffs, int length);

#endif /* FXLMS_H_ */
