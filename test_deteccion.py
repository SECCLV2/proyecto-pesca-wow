# -*- coding: utf-8 -*-
"""Banco de pruebas headless: lanza el cebo, captura la zona de agua varias
veces y guarda imagenes crudas y anotadas para revisar la deteccion.
No abre ventanas interactivas."""
import os
import time
import sys
import numpy as np
import cv2
import mss
import detector_pesca as dp

# ROI en coordenadas REALES de pantalla. Se puede pasar por argv:
#   python test_deteccion.py L T W H [--nocast]
ROI = {"left": 760, "top": 360, "width": 430, "height": 270}
_nums = [a for a in sys.argv[1:] if a.lstrip("-").isdigit()]
if len(_nums) >= 4:
    ROI = {"left": int(_nums[0]), "top": int(_nums[1]),
           "width": int(_nums[2]), "height": int(_nums[3])}

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, "frames")
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    try:
        os.remove(os.path.join(OUT, f))
    except OSError:
        pass

cast = "--nocast" not in sys.argv
sct = mss.mss()

if cast:
    print("Lanzando cebo (tecla 1)...")
    dp.lanzar_cebo()

agua = None
cfg = {"contraste": 45, "area_min": 12, "area_max": 500}
N = 10
for i in range(N):
    frame = np.array(sct.grab(ROI))[:, :, :3]
    if agua is None:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        agua = [int(np.median(hsv[:, :, k])) for k in range(3)]
    center, caja = dp.detectar_anzuelo(frame, agua, cfg, None)
    vis = frame.copy()
    txt = "sin anzuelo"
    if center is not None:
        x0, y0, bw, bh = caja
        cv2.rectangle(vis, (x0, y0), (x0 + bw, y0 + bh), (0, 230, 0), 2)
        sx = ROI["left"] + center[0]
        sy = ROI["top"] + center[1]
        txt = f"anzuelo roi={center} pantalla=({sx},{sy})"
    cv2.imwrite(os.path.join(OUT, f"raw_{i:02d}.jpg"), frame)
    cv2.imwrite(os.path.join(OUT, f"det_{i:02d}.jpg"), vis)
    print(f"[{i:02d}] {txt} | agua_hsv={agua}")
    time.sleep(1.5)

print("Listo. Imagenes en:", OUT)
