# PROYECTO PESCA WOW 🎣🤖

**Desarrollado por CUERVO 49 ;)**

Demostración pedagógica de **percepción multimodal supervisada**: una IA que
ayuda a pescar en World of Warcraft **percibiendo como un humano** (viendo y
**oyendo**), sin ser un bot. El programa lanza el cebo y avisa la mordida; **el
clic para sacar el pez lo da la persona**.

---

## ¿Qué hace?

| Sentido | Qué resuelve |
|---|---|
| 👂 **Oído** (audio del sistema) | Detecta **cuándo** muerde el pez por el sonido del chapoteo. Es la alerta (recuadro rojo + pitido). |
| 👁️ **Ojo** (visión de la zona de agua) | Estima **dónde** está el anzuelo (la coordenada donde harás clic). |
| ⌨️ **Tecla 1 (auto)** | Lanza el cebo automáticamente. |

**El clic para sacar el pez lo das TÚ.** Ese es el paso con destreza/timing, y por
eso **no es un bot**: el programa nunca mueve el mouse ni pesca solo.

### ¿Por qué audio y no solo visión?
Con los gráficos nuevos la mordida ya **no hace espuma visible** (el anzuelo solo
se hunde un poco), así que la visión por píxeles no la ve. Medimos el audio: la
mordida salta a banda alta **~1.2–2.0** y pico **~0.25–0.33** sostenido ~1.5 s,
muy por encima del sonido de fondo (~0.2–0.4). El oído la distingue sin problema
y **no le afectan los gráficos**.

---

## Cómo ejecutarlo (en cualquier PC con Windows)

1. Descarga/clona esta carpeta.
2. **Doble clic en `INICIAR.bat`.** La primera vez valida que tengas Python,
   crea su entorno e instala las librerías **solo** (si falta Python intenta
   instalarlo con winget). Las siguientes veces abre directo.
3. La primera vez te pedirá **arrastrar un recuadro sobre la zona de agua**
   donde cae el anzuelo. Queda guardado.
4. Usa los **botones** del panel: **INICIAR / DETENER / REINICIAR / APAGAR**.

> **En WoW, una sola vez** (chat del juego), para que funcione con el juego de
> fondo y suene la mordida:
> ```
> /console Sound_EnableSoundWhenGameIsInBG 1
> /console maxFPSBk 60
> ```
> Y sube el volumen de efectos. Ideal usar **dos monitores** (juego en uno,
> panel en el otro).

### Teclas
`espacio` auto-lanzar on/off · `c` lanzar · `w` aprender agua · `r` zona ·
`p` pausa · `b` pitido · `q`/`ESC` salir.

---

## Ética (importante para la charla)

El programa **lanza y avisa**, pero **no pesca solo**. El paso con destreza
—reaccionar a la mordida con el clic— es **humano**. Un programa que además
**clicara solo** sería un *bot de pesca*: prohibido por los servidores y
sancionable, sobre todo sin supervisión. Aquí la máquina solo aporta percepción
rápida (oído + ojo) y el lanzamiento. Dato curioso: **WoW esconde a propósito el
evento de la mordida** en su API de addons para frenar bots — por eso lo
resolvimos "oyendo" el chapoteo, como un humano.

---

## Archivos

- `detector_pesca.py` — el programa (oído + ojo + auto-lanzar + panel de botones).
- `INICIAR.bat` / `setup.ps1` — preparación automática y ejecución (portable).
- `requirements.txt` — librerías (mss, opencv-python, numpy, soundcard).
- `LEEME.md` — guía detallada para la charla.
- Scripts que usamos para medir y calibrar (evidencia del proceso):
  `audio_test.py`, `audio_detect_test.py`, `test_deteccion.py`, `splash_test.py`.

El entorno (`.venv/`), la zona guardada (`roi.json`) y el registro
(`registro_pesca.csv`) **no** se suben (se generan solos en cada PC).

---

*Percepción multimodal + humano en el clic = asistencia supervisada, no bot.*
**PROYECTO PESCA WOW — CUERVO 49 ;)**
