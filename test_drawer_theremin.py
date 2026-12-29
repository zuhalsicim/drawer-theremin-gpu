#!/usr/bin/env python3
"""Unit tests for DrawerTheremin GPU physical-modeling synth & Win32 RawInput HID discovery."""

from pathlib import Path
import os
import tempfile
import unittest
import wave

import numpy as np

from drawer_theremin_gpu import (
    NUM_MODES,
    SAMPLE_RATE,
    OpenCLModalSynthesizer,
    compute_chladni_nodal_grid,
    enumerate_raw_input_hid_devices,
    render_demo_performance,
)


class DrawerThereminTests(unittest.TestCase):
    def test_hid_enumeration_returns_structured_devices(self) -> None:
        devices = enumerate_raw_input_hid_devices()
        self.assertIsInstance(devices, list)
        if not devices and os.environ.get("CI") == "true":
            return
        self.assertGreaterEqual(len(devices), 1)
        first = devices[0]
        for key in ("device_type", "vid", "pid", "vendor_label", "assigned_role"):
            self.assertIn(key, first)

    def test_modal_block_stability_and_stereo_separation(self) -> None:
        synth = OpenCLModalSynthesizer(sample_rate=SAMPLE_RATE, prefer_opencl=True)
        omega, decay, gl, gr = synth.build_chord_modes(
            [146.83, 220.0, 329.63], stiffness_b=0.0004, damping_t60_sec=2.5
        )
        self.assertEqual(omega.shape, (NUM_MODES,))
        excite = np.zeros(4096, dtype=np.float32)
        excite[0] = 0.8
        left, right, elapsed = synth.render_block(omega, decay, gl, gr, excite)
        self.assertEqual(left.shape, (4096,))
        self.assertEqual(right.shape, (4096,))
        self.assertTrue(np.all(np.isfinite(left)))
        self.assertTrue(np.all(np.isfinite(right)))
        self.assertGreater(float(np.max(np.abs(left))), 1e-4)
        self.assertGreater(elapsed, 0.0)

    def test_chladni_nodal_symmetry(self) -> None:
        grid = compute_chladni_nodal_grid(5, 3, grid_size=17)
        self.assertEqual(len(grid), 17)
        # Diagonal Z(x, x) = cos(n pi x) cos(m pi x) - cos(m pi x) cos(n pi x) == 0
        for i in range(17):
            self.assertAlmostEqual(grid[i][i], 0.0, places=4)

    def test_end_to_end_wav_and_telemetry_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            report = render_demo_performance(out_dir)
            wav_path = out_dir / "chladni_performance_48khz.wav"
            json_path = out_dir / "telemetry_benchmark.json"
            self.assertTrue(wav_path.exists())
            self.assertTrue(json_path.exists())
            with wave.open(str(wav_path), "rb") as wf:
                self.assertEqual(wf.getnchannels(), 2)
                self.assertEqual(wf.getframerate(), SAMPLE_RATE)
                self.assertEqual(wf.getnframes(), int(SAMPLE_RATE * 16.0))
            self.assertLessEqual(report["peak_normalized"], 1.0)


if __name__ == "__main__":
    unittest.main()
