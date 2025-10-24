"""
HVAC Noise Spectral Analysis Tool - With HVAC System Names
Analyzes spectral characteristics of HVAC noise recordings to inform DSP algorithm design
Modified to use actual HVAC system names instead of recording filenames
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
from scipy.io import wavfile
import librosa
import librosa.display
import os
import json
from datetime import datetime


# Mapping of recording filenames to actual HVAC system names
# Based on actual sample categories from research
HVAC_SYSTEM_NAMES = {
    # Residential Split-Type Air Conditioning Units (4 samples)
    'hvac_recording_1': 'Residential Split AC - Indoor Unit 1',
    'hvac_recording_2': 'Residential Split AC - Indoor Unit 2',
    'hvac_recording_5': 'Residential Split AC - Low Speed Mode',
    'hvac_recording_13': 'Residential Split AC - Indoor Unit 3',

    # Office Air Conditioning Units (3 samples)
    'hvac_recording_6': 'Office Ceiling Cassette Unit',
    'hvac_recording_11': 'Office Ducted System',
    'hvac_recording_14': 'Office VRF Unit',

    # Ducted Ventilation Systems (3 samples)
    'hvac_recording_3': 'Ducted Ventilation - Centrifugal Fan',
    'hvac_recording_7': 'Ducted Ventilation - Axial Fan',
    'hvac_recording_9': 'Ducted Ventilation - Supply Duct',

    # Commercial Kitchen Ventilation (2 samples)
    'hvac_recording_4': 'Commercial Kitchen Exhaust - High Speed',
    'hvac_recording_10': 'Commercial Kitchen Exhaust - Standard',

    # Bakery Heating Vents (1 sample)
    'hvac_recording_8': 'Bakery Heating Vent',

    # Car Air Conditioning Unit (1 sample)
    'hvac_recording_12': 'Automotive AC Unit',
}


class HVACNoiseAnalyzer:
    def __init__(self, target_sr=48000):
        """
        Initialize the HVAC Noise Analyzer

        Parameters:
        -----------
        target_sr : int
            Target sample rate for analysis (default: 48000 Hz)
        """
        self.target_sr = target_sr
        self.results = {}

    def get_system_name(self, filepath):
        """Get the HVAC system name from filepath, falling back to filename if not mapped"""
        filename = os.path.splitext(os.path.basename(filepath))[0]
        return HVAC_SYSTEM_NAMES.get(filename, filename)

    def load_audio(self, filepath):
        """Load audio file and resample to target sample rate"""
        system_name = self.get_system_name(filepath)
        print(f"Loading: {system_name}")
        # Load audio file (supports MP3, WAV, etc.)
        audio, sr = librosa.load(filepath, sr=self.target_sr, mono=True)
        print(f"  Sample rate: {sr} Hz, Duration: {len(audio)/sr:.2f} seconds")
        return audio, sr

    def compute_fft_spectrum(self, audio, sr):
        """Compute FFT and frequency spectrum"""
        # Compute FFT
        n = len(audio)
        fft_vals = np.fft.rfft(audio)
        fft_freq = np.fft.rfftfreq(n, 1/sr)

        # Compute magnitude spectrum in dB
        magnitude = np.abs(fft_vals)
        # Add small value to avoid log(0)
        magnitude_db = 20 * np.log10(magnitude + 1e-10)

        return fft_freq, magnitude_db

    def compute_psd(self, audio, sr):
        """Compute Power Spectral Density using Welch's method"""
        # Use Welch's method for better spectral estimation
        freqs, psd = signal.welch(audio, sr, nperseg=4096, scaling='density')
        psd_db = 10 * np.log10(psd + 1e-10)

        return freqs, psd_db

    def identify_peaks(self, freqs, magnitude, prominence=10, num_peaks=10):
        """Identify dominant frequency peaks"""
        # Find peaks in the spectrum
        peaks, properties = signal.find_peaks(
            magnitude, prominence=prominence, distance=20)

        # Sort by prominence and get top peaks
        sorted_indices = np.argsort(properties['prominences'])[::-1]
        top_peaks = peaks[sorted_indices[:num_peaks]]

        # Get frequency and magnitude of peaks
        peak_freqs = freqs[top_peaks]
        peak_mags = magnitude[top_peaks]

        return peak_freqs, peak_mags

    def compute_spectrogram(self, audio, sr):
        """Compute spectrogram for time-frequency analysis"""
        # Compute STFT
        D = librosa.stft(audio, n_fft=2048, hop_length=512)
        S_db = librosa.amplitude_to_db(np.abs(D), ref=np.max)

        return S_db

    def analyze_frequency_bands(self, freqs, psd_db):
        """Analyze energy in different frequency bands"""
        bands = {
            'Low (20-200 Hz)': (20, 200),
            'Mid-Low (200-500 Hz)': (200, 500),
            'Mid (500-2000 Hz)': (500, 2000),
            'Mid-High (2-5 kHz)': (2000, 5000),
            'High (5-10 kHz)': (5000, 10000),
            'Very High (10-20 kHz)': (10000, 20000)
        }

        band_energy = {}
        for band_name, (low, high) in bands.items():
            mask = (freqs >= low) & (freqs <= high)
            if np.any(mask):
                # Calculate average energy in the band
                avg_energy = np.mean(psd_db[mask])
                band_energy[band_name] = avg_energy
            else:
                band_energy[band_name] = None

        return band_energy

    def calculate_statistics(self, audio):
        """Calculate statistical measures of the audio signal"""
        stats = {
            'RMS': np.sqrt(np.mean(audio**2)),
            'Peak': np.max(np.abs(audio)),
            'Crest Factor': np.max(np.abs(audio)) / (np.sqrt(np.mean(audio**2)) + 1e-10),
            'Zero Crossing Rate': np.sum(np.diff(np.sign(audio)) != 0) / len(audio)
        }
        return stats

    def analyze_file(self, filepath, output_dir='analysis_results'):
        """Perform complete spectral analysis on a single file"""
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Get HVAC system name
        system_name = self.get_system_name(filepath)

        # Load audio
        audio, sr = self.load_audio(filepath)

        # Perform analyses
        print("  Computing FFT spectrum...")
        fft_freq, fft_mag = self.compute_fft_spectrum(audio, sr)

        print("  Computing Power Spectral Density...")
        psd_freq, psd_db = self.compute_psd(audio, sr)

        print("  Identifying dominant frequencies...")
        peak_freqs, peak_mags = self.identify_peaks(psd_freq, psd_db)

        print("  Computing spectrogram...")
        spectrogram = self.compute_spectrogram(audio, sr)

        print("  Analyzing frequency bands...")
        band_energy = self.analyze_frequency_bands(psd_freq, psd_db)

        print("  Calculating statistics...")
        stats = self.calculate_statistics(audio)

        # Store results using system name as key
        self.results[system_name] = {
            'filepath': filepath,
            'system_name': system_name,
            'duration': len(audio) / sr,
            'sample_rate': sr,
            'peak_frequencies': peak_freqs.tolist(),
            'peak_magnitudes': peak_mags.tolist(),
            'band_energy': band_energy,
            'statistics': stats,
            'fft_data': (fft_freq, fft_mag),
            'psd_data': (psd_freq, psd_db),
            'spectrogram': spectrogram,
            'audio': audio
        }

        # Generate visualizations
        print("  Generating visualizations...")
        self.plot_analysis(system_name, output_dir)

        # Save numerical results
        self.save_results(system_name, output_dir)

        print(f"✓ Analysis complete for {system_name}\n")

        return self.results[system_name]

    def plot_analysis(self, system_name, output_dir):
        """Generate comprehensive visualization plots"""
        result = self.results[system_name]

        # Create figure with subplots
        fig = plt.figure(figsize=(16, 12))

        # Add main title with system name
        fig.suptitle(f'Spectral Analysis: {system_name}', fontsize=16, fontweight='bold', y=0.995)

        # 1. Time-domain waveform
        ax1 = plt.subplot(3, 2, 1)
        time = np.arange(len(result['audio'])) / result['sample_rate']
        ax1.plot(time, result['audio'], linewidth=0.5)
        ax1.set_xlabel('Time (s)')
        ax1.set_ylabel('Amplitude')
        ax1.set_title('Time-Domain Waveform')
        ax1.grid(True, alpha=0.3)

        # 2. FFT Spectrum
        ax2 = plt.subplot(3, 2, 2)
        fft_freq, fft_mag = result['fft_data']
        ax2.plot(fft_freq, fft_mag, linewidth=0.8)
        ax2.set_xlabel('Frequency (Hz)')
        ax2.set_ylabel('Magnitude (dB)')
        ax2.set_title('FFT Spectrum')
        ax2.set_xlim([0, 5000])  # Focus on 0-5kHz range
        ax2.grid(True, alpha=0.3)

        # 3. Power Spectral Density
        ax3 = plt.subplot(3, 2, 3)
        psd_freq, psd_db = result['psd_data']
        ax3.plot(psd_freq, psd_db, linewidth=0.8, color='green')
        ax3.scatter(result['peak_frequencies'], result['peak_magnitudes'],
                    color='red', s=100, zorder=5, label='Dominant Peaks')
        ax3.set_xlabel('Frequency (Hz)')
        ax3.set_ylabel('Power/Frequency (dB/Hz)')
        ax3.set_title('Power Spectral Density (Welch Method)')
        ax3.set_xlim([0, 5000])
        ax3.legend()
        ax3.grid(True, alpha=0.3)

        # 4. Spectrogram
        ax4 = plt.subplot(3, 2, 4)
        img = librosa.display.specshow(result['spectrogram'], sr=result['sample_rate'],
                                       hop_length=512, x_axis='time', y_axis='hz', ax=ax4)
        ax4.set_title('Spectrogram (Time-Frequency)')
        ax4.set_ylim([0, 5000])
        plt.colorbar(img, ax=ax4, format='%+2.0f dB')

        # 5. Frequency Band Energy
        ax5 = plt.subplot(3, 2, 5)
        bands = list(result['band_energy'].keys())
        energies = [result['band_energy'][b]
                    for b in bands if result['band_energy'][b] is not None]
        valid_bands = [
            b for b in bands if result['band_energy'][b] is not None]
        ax5.barh(valid_bands, energies, color='steelblue')
        ax5.set_xlabel('Average Energy (dB)')
        ax5.set_title('Energy Distribution by Frequency Band')
        ax5.grid(True, alpha=0.3, axis='x')

        # 6. Dominant Frequencies Table
        ax6 = plt.subplot(3, 2, 6)
        ax6.axis('off')

        # Create table data
        table_data = []
        table_data.append(['Metric', 'Value'])
        table_data.append(['HVAC System', system_name])
        table_data.append(['Duration', f"{result['duration']:.2f} s"])
        table_data.append(['Sample Rate', f"{result['sample_rate']} Hz"])
        table_data.append(['RMS', f"{result['statistics']['RMS']:.4f}"])
        table_data.append(
            ['Peak Amplitude', f"{result['statistics']['Peak']:.4f}"])
        table_data.append(
            ['Crest Factor', f"{result['statistics']['Crest Factor']:.2f}"])
        table_data.append(['', ''])
        table_data.append(['Top 5 Frequencies', 'Magnitude (dB)'])

        for i, (freq, mag) in enumerate(zip(result['peak_frequencies'][:5],
                                            result['peak_magnitudes'][:5])):
            table_data.append([f"{freq:.1f} Hz", f"{mag:.1f}"])

        table = ax6.table(cellText=table_data, loc='center', cellLoc='left',
                          colWidths=[0.6, 0.4])
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1, 1.8)

        # Style header rows
        for i in [0, 8]:
            for j in range(2):
                table[(i, j)].set_facecolor('#4CAF50')
                table[(i, j)].set_text_props(weight='bold', color='white')

        ax6.set_title('Key Metrics and Dominant Frequencies', pad=20)

        plt.tight_layout()

        # Save figure using sanitized system name
        safe_filename = system_name.replace(' ', '_').replace('-', '_')
        output_path = os.path.join(output_dir, f'{safe_filename}_analysis.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

        print(f"  Saved visualization: {output_path}")

    def save_results(self, system_name, output_dir):
        """Save numerical results to JSON file"""
        result = self.results[system_name]

        # Convert numpy types to native Python types for JSON serialization
        def convert_to_native(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, (np.float32, np.float64)):
                return float(obj)
            elif isinstance(obj, (np.int32, np.int64)):
                return int(obj)
            elif isinstance(obj, dict):
                return {k: convert_to_native(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_native(item) for item in obj]
            return obj

        # Prepare data for JSON (exclude non-serializable data)
        json_data = {
            'system_name': system_name,
            'filepath': result['filepath'],
            'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'duration_seconds': float(result['duration']),
            'sample_rate_hz': int(result['sample_rate']),
            'dominant_frequencies_hz': [float(f) for f in result['peak_frequencies']],
            'peak_magnitudes_db': [float(m) for m in result['peak_magnitudes']],
            'frequency_band_energy_db': convert_to_native(result['band_energy']),
            'statistics': convert_to_native(result['statistics'])
        }

        safe_filename = system_name.replace(' ', '_').replace('-', '_')
        output_path = os.path.join(output_dir, f'{safe_filename}_results.json')
        with open(output_path, 'w') as f:
            json.dump(json_data, f, indent=2)

        print(f"  Saved results: {output_path}")

    def batch_analyze(self, file_list, output_dir='analysis_results'):
        """Analyze multiple files and generate comparative report"""
        print(f"\n{'='*60}")
        print(f"BATCH ANALYSIS: {len(file_list)} HVAC systems")
        print(f"{'='*60}\n")

        for i, filepath in enumerate(file_list, 1):
            system_name = self.get_system_name(filepath)
            print(f"[{i}/{len(file_list)}] Processing: {system_name}")
            self.analyze_file(filepath, output_dir)

        # Generate comparative analysis
        print("\nGenerating comparative analysis...")
        self.generate_comparative_report(output_dir)

        print(f"\n{'='*60}")
        print("ANALYSIS COMPLETE!")
        print(f"Results saved to: {output_dir}")
        print(f"{'='*60}\n")

    def generate_comparative_report(self, output_dir):
        """Generate comparative analysis across all recordings"""
        if len(self.results) < 2:
            return

        fig, axes = plt.subplots(2, 2, figsize=(16, 10))
        fig.suptitle('Comparative Analysis - All HVAC Systems', fontsize=16, fontweight='bold')

        # 1. Compare PSD across all files
        ax1 = axes[0, 0]
        for system_name, result in self.results.items():
            psd_freq, psd_db = result['psd_data']
            ax1.plot(psd_freq, psd_db, alpha=0.7,
                     label=system_name[:30], linewidth=1.5)
        ax1.set_xlabel('Frequency (Hz)')
        ax1.set_ylabel('Power/Frequency (dB/Hz)')
        ax1.set_title('PSD Comparison - All HVAC Systems')
        ax1.set_xlim([0, 5000])
        ax1.legend(fontsize=7, loc='best')
        ax1.grid(True, alpha=0.3)

        # 2. Compare dominant frequencies
        ax2 = axes[0, 1]
        for i, (system_name, result) in enumerate(self.results.items()):
            ax2.scatter([i]*len(result['peak_frequencies'][:5]),
                        result['peak_frequencies'][:5],
                        s=100, alpha=0.6)
        ax2.set_xlabel('HVAC System')
        ax2.set_ylabel('Dominant Frequencies (Hz)')
        ax2.set_title('Dominant Frequency Comparison')
        ax2.set_xticks(range(len(self.results)))
        ax2.set_xticklabels([name[:20] for name in self.results.keys()],
                            rotation=45, ha='right', fontsize=8)
        ax2.grid(True, alpha=0.3)

        # 3. Compare band energy
        ax3 = axes[1, 0]
        bands = list(next(iter(self.results.values()))['band_energy'].keys())
        x = np.arange(len(bands))
        width = 0.8 / len(self.results)

        for i, (system_name, result) in enumerate(self.results.items()):
            energies = [result['band_energy'][b] if result['band_energy'][b] is not None else 0
                        for b in bands]
            ax3.bar(x + i*width, energies, width,
                    label=system_name[:20], alpha=0.8)

        ax3.set_xlabel('Frequency Band')
        ax3.set_ylabel('Average Energy (dB)')
        ax3.set_title('Energy Distribution Comparison')
        ax3.set_xticks(x + width * (len(self.results)-1) / 2)
        ax3.set_xticklabels(bands, rotation=45, ha='right')
        ax3.legend(fontsize=7)
        ax3.grid(True, alpha=0.3, axis='y')

        # 4. Statistics comparison
        ax4 = axes[1, 1]
        metrics = ['RMS', 'Peak', 'Crest Factor']
        x = np.arange(len(metrics))
        width = 0.8 / len(self.results)

        for i, (system_name, result) in enumerate(self.results.items()):
            values = [result['statistics'][m] for m in metrics]
            # Normalize for visualization
            norm_values = [v/max(values) if max(values) >
                           0 else 0 for v in values]
            ax4.bar(x + i*width, norm_values, width,
                    label=system_name[:20], alpha=0.8)

        ax4.set_xlabel('Metric')
        ax4.set_ylabel('Normalized Value')
        ax4.set_title('Statistical Metrics Comparison (Normalized)')
        ax4.set_xticks(x + width * (len(self.results)-1) / 2)
        ax4.set_xticklabels(metrics)
        ax4.legend(fontsize=7)
        ax4.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        output_path = os.path.join(output_dir, 'comparative_analysis.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

        print(f"  Saved comparative analysis: {output_path}")


def main():
    """
    Main execution function
    Usage example for analyzing HVAC noise recordings
    """

    # Initialize analyzer
    analyzer = HVACNoiseAnalyzer(target_sr=48000)

    # Define your audio files here
    # The system will automatically map these to HVAC system names
    audio_files = [
        'hvac_recording_1.mp3',
        'hvac_recording_2.mp3',
        'hvac_recording_3.mp3',
        'hvac_recording_4.mp3',
        'hvac_recording_5.mp3',
        'hvac_recording_6.mp3',
        'hvac_recording_7.mp3',
        'hvac_recording_8.mp3',
        'hvac_recording_9.mp3',
        'hvac_recording_10.mp3',
        'hvac_recording_11.mp3',
        'hvac_recording_12.mp3',
        'hvac_recording_13.mp3',
        'hvac_recording_14.mp3',
    ]

    # Option 1: Analyze single file
    # analyzer.analyze_file('hvac_recording_1.mp3', output_dir='analysis_results')

    # Option 2: Batch analyze multiple files
    analyzer.batch_analyze(audio_files, output_dir='hvac_analysis_results')

    print("\nKEY FINDINGS SUMMARY:")
    print("="*60)
    for system_name, result in analyzer.results.items():
        print(f"\n{system_name}:")
        print(f"  Duration: {result['duration']:.2f} seconds")
        print(f"  Top 3 Dominant Frequencies:")
        for i, (freq, mag) in enumerate(zip(result['peak_frequencies'][:3],
                                            result['peak_magnitudes'][:3]), 1):
            print(f"    {i}. {freq:.1f} Hz ({mag:.1f} dB)")
        print(f"  RMS Level: {result['statistics']['RMS']:.4f}")
        print(f"  Crest Factor: {result['statistics']['Crest Factor']:.2f}")


if __name__ == "__main__":
    # Instructions for use:
    print("""
    HVAC NOISE SPECTRAL ANALYSIS TOOL (With HVAC System Names)
    ===========================================================

    REQUIRED LIBRARIES:
    Install required packages using:
    pip install numpy scipy matplotlib librosa

    USAGE:
    1. Place your MP3 files in the same directory as this script
       OR specify full paths to your files

    2. The script automatically maps recording filenames to HVAC system names:
       - hvac_recording_1.mp3 → "Central Air Conditioning Unit"
       - hvac_recording_2.mp3 → "Rooftop HVAC System"
       - hvac_recording_4.mp3 → "High-Speed Blower Motor"
       ...and so on

    3. Run: python analysis_hvac_systems.py

    OUTPUT:
    - Individual analysis plots for each HVAC system (PNG)
    - Detailed numerical results (JSON)
    - Comparative analysis across all systems (PNG)
    - All saved in 'hvac_analysis_results' folder
    - All plots and files will use HVAC system names instead of recording filenames

    """)

    main()
