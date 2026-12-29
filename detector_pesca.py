# -*- coding: utf-8 -*-
"""
==========================================================
   DETECTOR DE PESCA  -  "El ojo y el oido de la IA"
   PROYECTO PESCA WOW
   Desarrollado por CUERVO 49 ;)
==========================================================
Demostracion pedagogica (supervisada) de percepcion multimodal.

Con los graficos nuevos la mordida ya NO hace espuma visible: el anzuelo
solo se hunde un poco. Por eso la senal fiable es el SONIDO del chapoteo.
El programa combina dos sentidos y lanza el cebo solo:

  OIDO (audio del sistema)   -> detecta CUANDO muerde el pez (la alerta).
  OJO  (vision, zona de agua)-> estima DONDE esta el anzuelo (la coordenada).
  Tecla 1 (auto)             -> lanza el cebo.

EL CLIC para sacar el pez lo das TU. Ese es el paso con destreza y por eso
esto NO es un bot: el programa nunca mueve el mouse ni pesca solo.

Requisitos en WoW (una sola vez, en el chat del juego):
  /console Sound_EnableSoundWhenGameIsInBG 1
  /console maxFPSBk 60
  Sube el volumen de efectos del juego.

Controles: botones en el panel (Iniciar / Detener / Reiniciar / Apagar) o
teclas:  espacio=auto on/off  c=lanzar  w=aprender agua  r=zona  p=pausa
         b=pitido  q/ESC=salir
"""

import os
import csv
import time
import json
import threading
import ctypes
from collections import deque

import numpy as np
import cv2
import mss

try:
    import winsound
    HAS_SOUND = True
except Exception:
    HAS_SOUND = False

try:
    import soundcard as sc
    import warnings
    warnings.filterwarnings("ignore")
    HAS_AUDIO = True
except Exception:
    HAS_AUDIO = False

AUTOR = "CUERVO 49 ;)"
AQUI = os.path.dirname(os.path.abspath(__file__))
ROI_FILE = os.path.join(AQUI, "roi.json")
CSV_LOG = os.path.join(AQUI, "registro_pesca.csv")
TECLA_PESCA_VK = 0x31             # tecla "1"
TECLA_PESCA_SCAN = 0x02
TITULO_JUEGO = "World of Warcraft"
ESPERA_TRAS_MORDIDA = 5.0        # seg que esperamos antes de relanzar (clic tuyo)


# ----------------------------------------------------- teclado / foco juego
def _traer_al_frente(hwnd):
    u = ctypes.windll.user32
    k = ctypes.windll.kernel32
    if u.IsIconic(hwnd):
        u.ShowWindow(hwnd, 9)
    fg = u.GetForegroundWindow()
    cur = k.GetCurrentThreadId()
    tgt = u.GetWindowThreadProcessId(hwnd, None)
    fgt = u.GetWindowThreadProcessId(fg, None)
    try:
        u.AttachThreadInput(cur, tgt, True)
        u.AttachThreadInput(cur, fgt, True)
        u.BringWindowToTop(hwnd)
        u.SetForegroundWindow(hwnd)
    finally:
        u.AttachThreadInput(cur, tgt, False)
        u.AttachThreadInput(cur, fgt, False)


def enfocar_juego():
    hwnd = ctypes.windll.user32.FindWindowW(None, TITULO_JUEGO)
    if hwnd:
        _traer_al_frente(hwnd)
    return hwnd


def lanzar_cebo():
    """Enfoca el juego de verdad y pulsa la tecla de pescar (keybd_event:
    tecla virtual + scancode, que SI lee WoW). Unica accion sobre el juego."""
    if enfocar_juego():
        time.sleep(0.4)
        u = ctypes.windll.user32
        u.keybd_event(TECLA_PESCA_VK, TECLA_PESCA_SCAN, 0, 0)
        time.sleep(0.08)
        u.keybd_event(TECLA_PESCA_VK, TECLA_PESCA_SCAN, 0x0002, 0)


def beep_async(on):
    if on and HAS_SOUND:
        threading.Thread(target=lambda: winsound.Beep(1150, 200), daemon=True).start()


# ------------------------------------------------- OIDO: hilo de audio
class EscuchaMordida(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.SR, self.BLK = 44100, 1024
        self.base = deque(maxlen=60)
        self.band = self.peak = 0.0
        self.umbral = 0.9
        self.mordida_t = self.ultimo = 0.0
        self.racha = 0
        self.vivo = True
        self.ok = HAS_AUDIO

    def run(self):
        if not HAS_AUDIO:
            return
        try:
            spk = sc.default_speaker()
            mic = sc.get_microphone(id=str(spk.name), include_loopback=True)
            with mic.recorder(samplerate=self.SR, blocksize=self.BLK) as rec:
                while self.vivo:
                    d = rec.record(numframes=self.BLK)
                    mono = d.mean(axis=1) if d.ndim > 1 else d
                    if mono.size == 0:
                        continue
                    peak = float(np.max(np.abs(mono)))
                    sp = np.abs(np.fft.rfft(mono * np.hanning(len(mono))))
                    fr = np.fft.rfftfreq(len(mono), 1.0 / self.SR)
                    band = float(np.mean(sp[(fr >= 1000) & (fr <= 5000)]))
                    self.band, self.peak = band, peak
                    mu = np.median(self.base) if len(self.base) >= 10 else 0.3
                    ahora = time.time()
                    alto = band > max(self.umbral, mu * 2.3) and peak > 0.10
                    self.racha = self.racha + 1 if alto else 0
                    if self.racha >= 3 and ahora - self.ultimo > 3.0:
                        self.ultimo = self.mordida_t = ahora
                    self.base.append(band)
        except Exception as e:
            self.ok = False
            print("[audio] error:", e)

    def parar(self):
        self.vivo = False


# ------------------------------------------------- OJO: deteccion
def detectar_anzuelo(bgr, agua, cfg, prev):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h = hsv[:, :, 0].astype(np.int16)
    s = hsv[:, :, 1].astype(np.int16)
    v = hsv[:, :, 2].astype(np.int16)
    hw, sw, vw = agua
    dh = np.abs(h - hw)
    dh = np.minimum(dh, 180 - dh)
    thr = cfg["contraste"]
    mask = ((dh > thr) | ((vw - v) > thr) | ((s - sw) > thr + 20)).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k, iterations=2)
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    mejor, mscore = None, -1.0
    for c in cnts:
        a = cv2.contourArea(c)
        if a < cfg["area_min"] or a > cfg["area_max"]:
            continue
        x, y, w, hh = cv2.boundingRect(c)
        if max(w, hh) / max(1, min(w, hh)) > 5.0:
            continue
        cx, cy = x + w / 2.0, y + hh / 2.0
        sc_ = a + (max(0.0, 300 - np.hypot(cx - prev[0], cy - prev[1])) * 3.0
                   if prev else 0.0)
        if sc_ > mscore:
            mscore, mejor = sc_, (int(cx), int(cy), (x, y, w, hh))
    if mejor is None:
        return None, None
    return (mejor[0], mejor[1]), mejor[2]


# ------------------------------------------------- PANEL con botones
BOTONES = [
    ("INICIAR",  (20, 20, 180, 72),  (60, 170, 60)),
    ("DETENER",  (195, 20, 355, 72), (60, 60, 200)),
    ("REINICIAR", (370, 20, 530, 72), (190, 140, 40)),
    ("APAGAR",   (545, 20, 700, 72), (40, 40, 40)),
]
PANEL = "Panel - PROYECTO PESCA WOW"
estado_panel = {"accion": None}


def mouse_panel(ev, x, y, flags, param):
    if ev == cv2.EVENT_LBUTTONDOWN:
        for nombre, (x0, y0, x1, y1), _ in BOTONES:
            if x0 <= x <= x1 and y0 <= y <= y1:
                estado_panel["accion"] = nombre


def dibujar_panel(activo, auto, beep_on, oido_ok, banda, umbral):
    img = np.full((165, 720, 3), 30, np.uint8)
    for nombre, (x0, y0, x1, y1), col in BOTONES:
        cv2.rectangle(img, (x0, y0), (x1, y1), col, -1)
        cv2.rectangle(img, (x0, y0), (x1, y1), (230, 230, 230), 1)
        cv2.putText(img, nombre, (x0 + 12, y0 + 32),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    est = "ACTIVO" if activo else "DETENIDO"
    colest = (60, 220, 60) if activo else (60, 60, 220)
    cv2.putText(img, f"Estado: {est}   auto-lanzar: {'ON' if auto else 'OFF'}"
                f"   pitido: {'ON' if beep_on else 'OFF'}   "
                f"oido: {'ON' if oido_ok else 'OFF'}",
                (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.5, colest, 1)
    # medidor de sonido
    cv2.putText(img, "sonido", (20, 128), cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                (255, 180, 0), 1)
    niv = min(1.0, banda / 3.0)
    cv2.rectangle(img, (90, 118), (90 + int(400 * niv), 130), (255, 180, 0), -1)
    ux = 90 + int(400 * min(1.0, umbral / 3.0))
    cv2.line(img, (ux, 114), (ux, 134), (0, 0, 255), 2)
    cv2.putText(img, f"Desarrollado por {AUTOR}", (20, 155),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 215, 255), 1)
    return img


def gtp(win, name, default):
    """getTrackbarPos seguro (si cerraron la ventana, devuelve default)."""
    try:
        return cv2.getTrackbarPos(name, win)
    except Exception:
        return default


def main():
    print(__doc__)
    if not HAS_AUDIO:
        print("[!] Falta 'soundcard'. Solo ira la vision.")
    sct = mss.mss()
    mon = sct.monitors[0]

    bbox = None
    if os.path.exists(ROI_FILE):
        try:
            bbox = json.load(open(ROI_FILE))
        except Exception:
            bbox = None
    if bbox is None:
        full = np.array(sct.grab(mon))[:, :, :3]
        x, y, w, h = cv2.selectROI("Elige la ZONA DE AGUA (arrastra y Enter)",
                                   full, False, False)
        cv2.destroyWindow("Elige la ZONA DE AGUA (arrastra y Enter)")
        if w == 0 or h == 0:
            print("Sin zona. Fin."); return
        bbox = {"left": mon["left"] + int(x), "top": mon["top"] + int(y),
                "width": int(w), "height": int(h)}
        json.dump(bbox, open(ROI_FILE, "w"))

    cv2.namedWindow(PANEL, cv2.WINDOW_AUTOSIZE)
    cv2.setMouseCallback(PANEL, mouse_panel)
    cv2.createTrackbar("Sensib sonido", PANEL, 90, 300, lambda v: None)
    cv2.createTrackbar("Contraste ojo", PANEL, 55, 150, lambda v: None)
    cv2.createTrackbar("Area min", PANEL, 15, 400, lambda v: None)
    cv2.createTrackbar("Area max", PANEL, 600, 4000, lambda v: None)
    cv2.namedWindow("Ojo+Oido de la IA - Pesca", cv2.WINDOW_NORMAL)

    roi0 = np.array(sct.grab(bbox))[:, :, :3]
    agua = [int(np.median(cv2.cvtColor(roi0, cv2.COLOR_BGR2HSV)[:, :, i]))
            for i in range(3)]

    if not os.path.exists(CSV_LOG):
        csv.writer(open(CSV_LOG, "w", newline="", encoding="utf-8")).writerow(
            ["hora", "evento", "x", "y"])

    def registrar(ev, x, y):
        csv.writer(open(CSV_LOG, "a", newline="", encoding="utf-8")).writerow(
            [time.strftime("%H:%M:%S"), ev, x, y])

    oido = EscuchaMordida()
    oido.start()

    activo = True
    AUTOCAST = True
    estado, t_estado = "lanzar", time.time()
    coord = prev = None
    visto_t = alerta_hasta = ult_mordida = 0.0
    beep_on = True
    pausado = False

    while True:
        # --- botones ---
        acc = estado_panel["accion"]
        estado_panel["accion"] = None
        if acc == "INICIAR":
            activo, AUTOCAST, estado, t_estado = True, True, "lanzar", time.time()
        elif acc == "DETENER":
            activo = False
        elif acc == "REINICIAR":
            coord = prev = None
            estado, t_estado = "lanzar", time.time()
            activo = True
        elif acc == "APAGAR":
            break

        oido.umbral = max(0.2, gtp(PANEL, "Sensib sonido", 90) / 100.0)
        cfg = {"contraste": max(5, gtp(PANEL, "Contraste ojo", 55)),
               "area_min": max(4, gtp(PANEL, "Area min", 15)),
               "area_max": max(50, gtp(PANEL, "Area max", 600))}

        if not pausado:
            frame = np.array(sct.grab(bbox))[:, :, :3]
            vista = frame.copy()
            ahora = time.time()

            if estado == "lanzar" and activo:
                if AUTOCAST:
                    lanzar_cebo(); print("[1] cebo lanzado (auto)")
                estado, t_estado, coord, prev = "esperar", ahora, None, None

            center, caja = detectar_anzuelo(frame, agua, cfg, prev)
            if center is not None:
                prev, visto_t = center, ahora
                sx, sy = bbox["left"] + center[0], bbox["top"] + center[1]
                if estado == "esperar" and ahora - t_estado > 1.0:
                    coord, estado = (sx, sy), "vigilar"
                    registrar("cebo_cayo", sx, sy)
                    print(f"[ojo] cebo en pantalla ({sx},{sy})")
                x0, y0, bw, bh = caja
                cv2.rectangle(vista, (x0, y0), (x0 + bw, y0 + bh), (0, 230, 0), 2)

            # fin de tirada -> relanzar, PERO esperando 5 s tras una mordida
            if activo and estado in ("esperar", "vigilar"):
                fin = (ahora - visto_t > 2.5 and coord is not None) or \
                      ahora - t_estado > 28
                if fin and ahora - ult_mordida > ESPERA_TRAS_MORDIDA:
                    estado, t_estado = "lanzar", ahora

            # MORDIDA por sonido
            if (activo and oido.mordida_t > ult_mordida
                    and estado in ("vigilar", "esperar")):
                ult_mordida = oido.mordida_t
                alerta_hasta = ahora + ESPERA_TRAS_MORDIDA
                beep_async(beep_on)
                if coord:
                    registrar("mordida", coord[0], coord[1])
                print("[OIDO] MORDIDA -> tu clic")

            # dibujo
            if coord is not None:
                cv2.putText(vista, f"cebo: {coord}  (clic tuyo)", (8, 22),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 230, 0), 1)
            else:
                cv2.putText(vista, "buscando anzuelo...", (8, 22),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
            if ahora < alerta_hasta:
                if int(ahora * 6) % 2 == 0:
                    cv2.rectangle(vista, (2, 2), (vista.shape[1] - 2,
                                  vista.shape[0] - 2), (0, 0, 255), 8)
                msg = "MORDIDA! HAZ CLIC"
                if coord:
                    msg += f" en {coord}"
                cv2.putText(vista, msg, (8, vista.shape[0] - 14),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.putText(vista, f"PROYECTO PESCA WOW - {AUTOR}", (8, vista.shape[0] - 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 215, 255), 1)
            try:
                cv2.imshow("Ojo+Oido de la IA - Pesca", vista)
            except Exception:
                pass

        # panel
        try:
            cv2.imshow(PANEL, dibujar_panel(activo, AUTOCAST, beep_on,
                                            oido.ok, oido.band, oido.umbral))
        except Exception:
            pass

        t = cv2.waitKey(1) & 0xFF
        if t in (ord('q'), 27):
            break
        elif t == ord(' '):
            AUTOCAST = not AUTOCAST
        elif t == ord('c'):
            lanzar_cebo(); estado, t_estado, coord, prev = "esperar", time.time(), None, None
        elif t == ord('w'):
            roi = np.array(sct.grab(bbox))[:, :, :3]
            agua = [int(np.median(cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)[:, :, i]))
                    for i in range(3)]
            print("[w] agua HSV", agua)
        elif t == ord('r'):
            full = np.array(sct.grab(mon))[:, :, :3]
            x, y, w, h = cv2.selectROI("Elige la ZONA DE AGUA (arrastra y Enter)",
                                       full, False, False)
            cv2.destroyWindow("Elige la ZONA DE AGUA (arrastra y Enter)")
            if w > 0 and h > 0:
                bbox = {"left": mon["left"] + int(x), "top": mon["top"] + int(y),
                        "width": int(w), "height": int(h)}
                json.dump(bbox, open(ROI_FILE, "w"))
                coord = prev = None
        elif t == ord('p'):
            pausado = not pausado
        elif t == ord('b'):
            beep_on = not beep_on

    oido.parar()
    cv2.destroyAllWindows()
    print("Fin.  -  PROYECTO PESCA WOW por", AUTOR)


if __name__ == "__main__":
    main()
