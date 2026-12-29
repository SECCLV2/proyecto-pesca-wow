# El ojo y el oído de la IA — Detector de pesca (demo para la charla)

Percepción **multimodal** supervisada. Con los gráficos nuevos la mordida ya no
hace espuma visible (el anzuelo solo se hunde un poco), así que la señal fiable
es el **sonido** del chapoteo. El programa combina dos sentidos:

- **OÍDO (audio del sistema)** → detecta **cuándo** muerde el pez. Es la alerta.
- **OJO (visión de la zona de agua)** → estima **dónde** está el anzuelo (la
  coordenada donde harás clic).

Además **lanza el cebo solo** (tecla `1`). **El clic para sacar el pez lo das TÚ**:
ese es el paso con destreza, y por eso esto **no es un bot**. El programa nunca
mueve el mouse ni pesca solo.

---

## Por qué audio y no solo visión (para contar en la charla)

Lo probamos y lo medimos:

- La **mordida** en el audio salta a banda alta ~**1.2–2.0** y pico ~**0.25–0.33**,
  **sostenido ~1.5 s**.
- El sonido **de fondo** (olas, música) se queda en banda ~**0.2–0.4** y picos
  instantáneos.
- Por eso el oído distingue la mordida sin problema, y además **no le afectan los
  gráficos**. La visión por píxeles, en cambio, ya no ve la mordida porque no hay
  espuma.

Dato bonito para la charla: WoW **esconde a propósito** el evento de la mordida en
su API de addons para frenar bots. No pudimos usar un addon limpio para eso, así
que resolvimos con percepción externa (sonido), igual que un humano que "oye" el
chapoteo.

---

## Preparar WoW (una sola vez)

1. Abre WoW y pon estos comandos en el chat (Enter, escribe, Enter):
   - `/console Sound_EnableSoundWhenGameIsInBG 1`  (sonido con el juego de fondo)
   - `/console maxFPSBk 60`  (que siga dibujando cuando no tiene el foco)
2. **Sube el volumen de efectos** del juego (la mordida tiene que sonar).
3. Deja la tecla de **pescar en el `1`** (si usas otra, cambia `TECLA_PESCA_SCAN`
   en `detector_pesca.py`).

> Ideal con **dos monitores**: WoW en uno (enfocado), las ventanas del detector en
> el otro, para que no tapen el agua.

---

## Cómo se usa

1. Doble clic en **`Iniciar_detector.bat`**.
2. La primera vez te pide **elegir la zona de agua**: arrastra un recuadro sobre el
   agua donde cae el anzuelo y Enter. **Queda guardada** (`roi.json`) para las
   próximas veces; con `r` la cambias.
3. Se abren **"Ojo+Oído de la IA - Pesca"** y **"Controles"**.
4. Con el agua vacía pulsa **`w`** (aprende el color del agua) y revisa que el
   medidor **"sonido"** se mueva cuando hay audio del juego.
5. Deja **WoW enfocado**. El programa **lanza solo** (tecla 1). Verás la coordenada
   del cebo arriba.
6. Cuando el pez muerda: **recuadro rojo + pitido**. **Tú** haces clic derecho en el
   anzuelo para sacar el pez.

---

## Teclas y controles

| Tecla | Acción |
|-------|--------|
| `espacio` | Auto-lanzamiento (tecla 1) on/off |
| `c` | Lanzar una vez |
| `w` | Aprender el color del agua |
| `r` | Volver a elegir la zona de agua |
| `p` | Pausar la visión · `b` pitido on/off · `q`/`ESC` salir |

Ventana **"Controles"**:
- **Sensib sonido**: umbral de la mordida (÷100). Súbelo si hay falsas alarmas,
  bájalo si no detecta. Lo medido sugiere dejarlo cerca de **90–110**. La barra
  azul del medidor marca el umbral; la barra naranja es el nivel actual del sonido.
- **Contraste ojo / Area min / Area max**: ajustan la detección visual del anzuelo
  (secundaria; en agua muy texturizada el anzuelo es difícil de ubicar, pero el
  oído sigue avisando la mordida).

---

## Ética (para la charla)

El programa **lanza y avisa**, pero **no pesca solo**: el paso con destreza —
reaccionar a la mordida con el clic — es **humano**. Un programa que detectara la
mordida y **clicara solo** sería un *bot de pesca*, prohibido y sancionable, sobre
todo sin supervisión. Aquí la máquina aporta percepción rápida (oído + ojo) y el
lanzamiento; la acción con timing es tuya. Esa es la frontera entre **herramienta
de asistencia supervisada** y **bot**.

---

## Archivos

- `detector_pesca.py` — el programa (oído + ojo + auto-lanzar). Sin clics de mouse.
- `Iniciar_detector.bat` — lanzador (usa su entorno propio, es portable).
- `roi.json` — la zona de agua guardada.
- `registro_pesca.csv` — registro (hora, evento, x, y) de cada cebo y mordida.
- Pruebas que usamos para calibrar: `audio_test.py` (mide el sonido),
  `audio_detect_test.py` (prueba el oído), `test_deteccion.py` / `splash_test.py`
  (pruebas de visión). No hacen falta para la demo, pero quedan como evidencia.

Entorno en `.venv\` (Python 3.12 + mss, opencv-python, numpy, soundcard). Carpeta
portable: muévela donde quieras y el `.bat` seguirá funcionando.
