# -*- coding: utf-8 -*-
"""Prueba enfocada del OIDO: usa la misma clase del detector y avisa por
consola cuando detecta la mordida. Sirve para confirmar que el audio dispara."""
import sys
import time
import detector_pesca as dp

dur = float(sys.argv[1]) if len(sys.argv) > 1 else 30.0
oido = dp.EscuchaMordida()
oido.umbral = 0.9
oido.start()
print(f"Escuchando {dur:.0f}s. Umbral={oido.umbral}. Esperando mordida...")
visto = 0.0
t0 = time.time()
while time.time() - t0 < dur:
    if oido.mordida_t > visto:
        visto = oido.mordida_t
        print(f"  >>> MORDIDA detectada a t={time.time()-t0:5.1f}s "
              f"(banda={oido.band:.2f} pico={oido.peak:.3f})")
    # traza ligera del nivel cada ~1s
    if int((time.time() - t0) * 2) % 2 == 0:
        pass
    time.sleep(0.05)
oido.parar()
print("fin")
