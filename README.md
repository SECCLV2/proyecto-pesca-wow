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

> **En WoW, una sola vez** (chat del juego), para que la detección sea correcta:
> ```
> /console Sound_EnableSoundWhenGameIsInBG 1   (suena la mordida de fondo)
> /console maxFPSBk 60                          (renderiza de fondo)
> /console nameplateShowEnemies 0               (oculta nameplates = evita falsos)
> ```
> Y sube el volumen de efectos. Ideal usar **dos monitores** (juego en uno,
> panel + CMD en el otro).

### Para que la coordenada sea EXACTA (lo verificamos en vivo)

- **Mantén el personaje quieto.** Si se mueve, el lanzamiento falla
  ("No puedes hacer eso en movimiento").
- **Oculta los nameplates** (comando de arriba): son barras estables que el
  "ojo" podría confundir con el anzuelo.
- **Zona de agua ceñida** al punto donde cae el anzuelo (no a toda la pantalla):
  así el anzuelo es lo único estable y la coordenada sale exacta.
- El detector **solo reporta cuando la detección es ESTABLE** (el anzuelo real
  se queda quieto; el ruido del agua salta). Por eso ya **no da coordenadas
  falsas** cuando no hay anzuelo.

### Ventana CMD de coordenadas (aparte)

Al abrir el detector se abre sola una ventana negra **"Coordenada de clic"** que
**solo** muestra:
- La **coordenada** en pantalla donde está el anzuelo (donde clicar).
- Debajo, la **frase** de cuándo clicar (p. ej. *"¡AHORA! HAZ CLIC YA"* en la
  mordida).
- **Fecha y hora** de cada reporte y un **histórico** de eventos.
- El **contador** de lanzamientos del periodo y el **total histórico**.

No menciona ningún juego y **no hace clic**: el clic lo das tú.

### Contador e histórico de lanzamientos

- El contador sube con cada lanzamiento del periodo activo.
- Cada periodo (de INICIAR a DETENER/APAGAR) se guarda en **`historial.csv`**
  (inicio, fin, duración, lanzamientos) → sirve para saber cuántas veces lanzó
  en un lapso de funcionamiento.
- Los eventos (anzuelo, mordidas) con fecha y hora quedan en
  **`historial_reportes.csv`**.
- **Programar por horario** (opcional): crea un archivo `horario.txt` con una
  línea `08:00-10:00` y el agente solo lanzará dentro de esa franja.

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
