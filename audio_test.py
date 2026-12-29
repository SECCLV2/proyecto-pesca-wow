# -*- coding: utf-8 -*-
"""Medidor de audio del sistema (loopback). Imprime el nivel del sonido en
ventanas cortas para caracterizar el 'chapoteo' de la mordida frente al
sonido de fondo (olas, musica). El pico (peak) y la energia en banda alta
delatan el transiente de la mordida."""
import sys
import time
import warnings
import numpy as np
import soundcard as sc

warnings.filterwarnings("ignore")

DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 25.0
SR = 44100
BLK = 1024  # ~23 ms

spk = sc.default_speaker()
mic = sc.get_microphone(id=str(spk.name), include_loopback=True)
print(f"Parlante: {spk.name} | escuchando {DUR:.0f}s")
print("  t(s)   rms_max   peak_max  banda1-5k")

with mic.recorder(samplerate=SR, blocksize=BLK) as rec:
    t0 = time.time()
    win_rms = win_peak = win_band = 0.0
    last_print = t0
    while time.time() - t0 < DUR:
        d = rec.record(numframes=BLK)
        mono = d.mean(axis=1) if d.ndim > 1 else d
        rms = float(np.sqrt(np.mean(mono ** 2)))
        peak = float(np.max(np.abs(mono))) if mono.size else 0.0
        sp = np.abs(np.fft.rfft(mono * np.hanning(len(mono))))
        freqs = np.fft.rfftfreq(len(mono), 1.0 / SR)
        band = float(np.mean(sp[(freqs >= 1000) & (freqs <= 5000)]))
        win_rms = max(win_rms, rms)
        win_peak = max(win_peak, peak)
        win_band = max(win_band, band)
        if time.time() - last_print >= 0.15:
            print(f"{time.time()-t0:6.2f}  {win_rms:8.4f}  {win_peak:8.4f}  {win_band:8.2f}")
            win_rms = win_peak = win_band = 0.0
            last_print = time.time()
print("fin")
