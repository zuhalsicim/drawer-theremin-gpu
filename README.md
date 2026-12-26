# DrawerTheremin GPU — Turning Spare Junk-Drawer USB Mice & Keyboards into a 1,024-Mode OpenCL Physical-Modeling Synthesizer

Built in December 2026 for the **Hackster.io Junk Drawer Competition** (**Make Some Noise** category).

- **Demo Video (0:43, Spoken + 48 kHz GPU Audio):** https://youtu.be/wUkAltzAEgA
- **Repository:** https://github.com/zuhalsicim/drawer-theremin-gpu

Every developer and PC gamer has a desk drawer holding a retired USB optical mouse with a worn scroll wheel, a spare mechanical keyboard, or an old USB gamepad. Normally, Windows merges all plugged-in mice and keyboards into a single desktop cursor and focus stream, rendering spare peripherals useless.

**DrawerTheremin GPU** resurrects those forgotten USB peripherals—with **zero soldering and zero proprietary kernel drivers**—by demultiplexing their individual hardware `hDevice` handles (`VID`/`PID`) via Win32 Raw Input (`user32.dll` `GetRawInputDeviceList` / `WM_INPUT`) and feeding their 1,000 Hz optical sensor deltas (`ΔX`, `ΔY`) and key scan-codes directly into a **1,024-oscillator coupled stiff-string & 2D Chladni plate physical-modeling waveguide kernel** running in OpenCL on an **AMD Radeon RX 6950 XT (`gfx1030`)** at **48 kHz stereo**.

![DrawerTheremin GPU Cover](./assets/cover_4x3.png)

---

## Hardware & Acoustic Signal Architecture

![Hardware & Signal-Path Schematic](./assets/hardware_signal_schematic.png)

1. **Spare USB Optical Mouse (`VID_1532&PID_0098`, retired Razer DeathAdder Essential):**
   - Optical sensor `ΔX` sweeps continuous fundamental pitch bend ($f_0$) like an optical desktop Theremin.
   - Optical sensor `ΔY` controls virtual horsehair bow velocity and high-harmonic spectral tilt.
2. **Spare USB Mechanical Keyboard (`VID_046D&PID_C33F`, Logitech G815):**
   - Isolated by raw `hDevice` handle so chord triggers pluck 32 stiff strings (`32 strings × 32 overtones = 1,024 coupled modes`) without typing garbage into active windows.
3. **Spare XInput Controller (`VID_045E&PID_02FF`):**
   - Dual analog sticks sweep the 2D stereo pickup coordinates $(x_p, y_p) \in [0, 1]^2$ across the virtual Chladni resonant plate:
     $$Z(x, y) = \cos(n \pi x)\cos(m \pi y) - \cos(m \pi x)\cos(n \pi y)$$
4. **OpenCL C99 GPU Modal Engine (`AMD Radeon RX 6950 XT`, `gfx1030`):**
   - Integrates 1,024 stiff-string/plate modes with dispersion $f_k = k f_0 \sqrt{1 + B k^2}$ and soft cubic waveguide saturation at **48,000 Hz stereo** (`>11×` faster than real-time, with an automatic vectorized NumPy fallback so any laptop or Raspberry Pi runs out of the box).
5. **Tektronix XY Lissajous CRT Vector Scope & WebAudio Companion (`web/index.html`):**
   - Plots left vs. right acoustic pickup signals as a glowing phosphor XY Lissajous phase portrait alongside the live 2D Chladni nodal plate heatmap.

![2D Chladni Eigenmode Gallery](./assets/chladni_modes_gallery.png)

---

## Quick Start (Reproduce in 3 Minutes)

```bash
# 1. Install lightweight Python dependencies (OpenCL optional; NumPy fallback built in)
pip install numpy pillow pyopencl

# 2. Run the 4/4 verification suite
python test_drawer_theremin.py -v

# 3. Enumerate your plugged-in USB HID devices & synthesize a 16s 48 kHz stereo performance
python drawer_theremin_gpu.py

# 4. Open the interactive Tektronix CRT Vector Scope + WebAudio Chladni Synth in any browser
start web/index.html
```

## License

MIT — see [`LICENSE`](./LICENSE).
