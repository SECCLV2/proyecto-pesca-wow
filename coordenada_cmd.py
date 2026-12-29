# -*- coding: utf-8 -*-
"""
Ventana aparte (CMD) del PROYECTO PESCA WOW - CUERVO 49 ;)

Muestra, sin mencionar ningun juego:
  - La COORDENADA en pantalla donde hay que dar clic (donde esta el anzuelo).
  - Debajo, una FRASE que avisa cuando es momento de dar clic.
  - La HORA de cada reporte y un HISTORICO desplazable de eventos.
  - El CONTADOR de lanzamientos (de este periodo) y el total historico.

Esta ventana NO hace clic: el clic lo das TU, manualmente.
La alimenta el detector por el archivo 'coordenada.txt' (JSON).
El historico de eventos se guarda en 'historial_reportes.csv'.
"""
import os
import json
import time
from collections import deque
from datetime import datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
ARCHIVO = os.path.join(AQUI, "coordenada.txt")
HIST_REPORTES = os.path.join(AQUI, "historial_reportes.csv")

FRASES = {
    "mordida": ">>> ¡AHORA! ES EL MOMENTO: HAZ CLIC YA <<<",
    "anzuelo": "(anzuelo listo... espera la senal para clicar)",
    "buscando": "(buscando el anzuelo...)",
    "fuera_horario": "(fuera del horario programado)",
}


def leer():
    try:
        with open(ARCHIVO, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def guardar_evento(hora, texto):
    nuevo = not os.path.exists(HIST_REPORTES)
    try:
        with open(HIST_REPORTES, "a", encoding="utf-8") as f:
            if nuevo:
                f.write("hora,evento\n")
            f.write(f"{hora},{texto}\n")
    except Exception:
        pass


def main():
    try:
        os.system("title Coordenada de clic - PROYECTO PESCA WOW")
    except Exception:
        pass

    historico = deque(maxlen=12)          # ultimas lineas que se ven en pantalla
    prev_estado = None
    prev_xy = None
    prev_lanz = 0

    while True:
        d = leer()
        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        estado = d.get("estado", "buscando") if d else "buscando"
        x = d.get("x", 0) if d else 0
        y = d.get("y", 0) if d else 0
        lanz = d.get("lanz_sesion", 0) if d else 0
        total = d.get("total", 0) if d else 0
        sesiones = d.get("sesiones", 0) if d else 0

        # --- detectar eventos nuevos y guardarlos con su hora ---
        if lanz > prev_lanz:
            ev = f"Lanzamiento #{lanz} de la cana"
            historico.append(f"[{ahora}] {ev}")
            guardar_evento(ahora, ev)
        if estado == "anzuelo" and (prev_estado != "anzuelo"
                                    or prev_xy is None
                                    or abs(x - prev_xy[0]) + abs(y - prev_xy[1]) > 25):
            ev = f"Anzuelo en ({x}, {y})"
            historico.append(f"[{ahora}] {ev}")
            guardar_evento(ahora, ev)
        if estado == "mordida" and prev_estado != "mordida":
            ev = f"MORDIDA -> clic en ({x}, {y})"
            historico.append(f"[{ahora}] {ev}")
            guardar_evento(ahora, ev)
        prev_estado, prev_xy, prev_lanz = estado, (x, y), lanz

        # --- pintar ---
        os.system("cls" if os.name == "nt" else "clear")
        print("=" * 52)
        print("        COORDENADA PARA DAR CLIC        ")
        print("        PROYECTO PESCA WOW  -  CUERVO 49 ;)")
        print("=" * 52)
        print(f"  Fecha y hora: {ahora}")
        print()
        if estado in ("anzuelo", "mordida"):
            print(f"        >>>   X = {x}      Y = {y}   <<<")
        else:
            print("        >>>   X = ---      Y = ---   <<<")
        print()
        print("   " + FRASES.get(estado, ""))
        print()
        print("-" * 52)
        print(f"  Lanzamientos (este periodo): {lanz}")
        print(f"  Historico total: {total}   (en {sesiones} sesiones)")
        print("-" * 52)
        print("  HISTORICO DE REPORTES (hora | evento):")
        if historico:
            for linea in historico:
                print("   " + linea)
        else:
            print("   (aun sin eventos)")
        print("-" * 52)
        print("  El clic lo das TU. Cierra esta ventana al terminar.")
        time.sleep(0.3)


if __name__ == "__main__":
    main()
