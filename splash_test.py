# -*- coding: utf-8 -*-
"""Mide el 'ruido' del agua: diferencia entre fotogramas consecutivos en la
zona de agua. Sirve para fijar el umbral de la chispa (la mordida da un pico
muy por encima del movimiento normal de las olas)."""
import sys
import time
import numpy as np
import cv2
import mss

ROI = {"left": 300, "top": 180, "width": 760, "height": 260}
_n = [a for a in sys.argv[1:] if a.lstrip("-").isdigit()]
if len(_n) >= 4:
    ROI = {"left": int(_n[0]), "top": int(_n[1]),
           "width": int(_n[2]), "height": int(_n[3])}
N = int(_n[4]) if len(_n) >= 5 else 60

sct = mss.mss()
prev = None
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
print("frame  diff_medio  blob_max_area  blanco%")
for i in range(N):
    frame = np.array(sct.grab(ROI))[:, :, :3]
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    blanco = float(np.mean((hsv[:, :, 2] > 205) & (hsv[:, :, 1] < 70)) * 100.0)
    dmed = 0.0
    blob = 0.0
    if prev is not None:
        d = cv2.absdiff(gray, prev)
        dmed = float(np.mean(d))
        _, th = cv2.threshold(d, 32, 255, cv2.THRESH_BINARY)
        th = cv2.morphologyEx(th, cv2.MORPH_OPEN, k)
        cnts, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if cnts:
            blob = max(cv2.contourArea(c) for c in cnts)
    prev = gray
    print(f"{i:3d}    {dmed:7.3f}      {blob:9.0f}     {blanco:5.2f}")
    time.sleep(0.2)
