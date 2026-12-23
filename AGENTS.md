# Guía para la IA que continúe MigajasGaming

Lee este archivo entero antes de tocar nada. Los **Shorts animados** (`Shorts/`) se hacen con las secciones 4 a 6; los **vídeos largos** (`EpisodioNN/`), con las mismas reglas y los cambios de la sección 9. `README.md` explica el episodio 1, que se hizo con otro método.

## 1. El proyecto

- **Canal:** MigajasGaming, YouTube, videojuegos. Público hispanohablante.
- **Formato:** Shorts de **30 segundos**, verticales, 1080x1920, 30 fps (900 fotogramas), animados en Blender con voz sintética.
- **Hechos:**
  - `Shorts/Creeper`: el creeper iba a ser un cerdo.
  - `Shorts/Herobrine`: el engaño de 2010. Es la **plantilla** para el siguiente: tiene el flujo más completo.
  - `Shorts/FinDelMundo`: la caminata de 14 años hasta las Far Lands. Es la referencia visual más avanzada.
  - `Ghast`: el sonido del ghast es un gato. Solo está en GitHub, no en `E:\migajas\Shorts`.
- **La persona decide y publica.** Tú preparas los archivos; no subes nada a YouTube.

### Cómo se hace un vídeo, de principio a fin

La **voz manda sobre todo lo demás**: primero se graba y después se anima encima, palabra por palabra.

| Orden | Qué se hace | Qué sale | Quién decide |
|---|---|---|---|
| 1 | Tema, datos comprobados, gancho y guion con nota | `guion.txt` | **La persona aprueba el guion** |
| 2 | Voz sintética y el segundo exacto de cada palabra | `voz.wav`, `palabras.json` | |
| 3 | Escena de Blender escrita con Python: planos y movimientos atados a las palabras | `.blend` | Avisar antes de empezar |
| 4 | Muestras sueltas, revisión con la vista y render | `Render/f_0001.png`... | |
| 5 | Zooms e interferencias con Remotion | `efectos.mp4` | |
| 6 | Sonidos, música, mezcla y subtítulos con `montar.py` | MP4 final | |
| 7 | Miniatura, título, descripción y etiquetas | `Entrega/` | |
| 8 | Comprobaciones de la sección 5 | | **La persona lo ve, lo aprueba y lo publica** |

Consecuencias prácticas:

- Si cambia una palabra del guion, cambian la voz, los tiempos, la animación y los subtítulos. Por eso el guion se aprueba antes.
- Los archivos generados no se retocan a mano. Se cambia el script y se vuelve a ejecutar.
- Para empezar un Short, copia el último terminado y cambia lo propio de su historia. No escribas el sistema de cero.

## 2. Reglas

### Trato
1. Habla en español, claro y corto. La persona no es técnica.
2. Entrega y explica; no preguntes lo que puedas decidir tú. Pregunta solo por gustos, gastos, descargas o publicaciones.
3. Sé sincera con las notas y los fallos. Si no has escuchado el audio o visto el vídeo en movimiento, dilo.
4. **Avisa antes de empezar a trabajar en Blender**: la persona quiere poder cambiar de modelo antes.
5. Corrige solo lo que pida. «Baja los sonidos» significa los efectos, no la voz ni la música.

### Estilo
6. **Oscuro, nunca infantil.** Noche, luz dura, contraste, terror. Rechazó una versión por parecer «de niños».
7. **Todo hecho de cubos**, con la forma de Minecraft: personajes, suelo, objetos y decorado. Nada redondeado.
8. **Personajes originales.** Que se reconozca el mundo, pero sin copiar modelos, texturas, logotipos ni sonidos de Mojang. Al principio sale «Recreación con personaje original».
9. Que pase algo en cada momento: movimiento de cámara, un susto, un cambio. Ningún segundo quieto, salvo un silencio buscado antes de un susto.
10. Subtítulos grandes en Impact, de 1 a 4 palabras, con la palabra activa en amarillo. Nada importante debe quedar detrás de ellos.

### Guion
11. **Gancho y guion con nota superior a 85** en la herramienta de la sección 4. La nota orienta, no garantiza visitas.
12. **En el segundo 3 ya tiene que verse parte de la respuesta.** En los 4 Shorts medidos del canal, la caída fuerte empezaba hacia el segundo 4, justo cuando se daban nombres y contexto. Es una hipótesis basada en pocos vídeos.
13. Si conviene, busca un gancho en inglés que funcione y adáptalo al español.
14. Cierra con una llamada corta a dar like y suscribirse, unida a la historia: «¿Quieres otra leyenda? Deja tu like y suscríbete». Nada de despedidas largas: «Síguenos para más historias» coincidió con una caída.
15. **No inventes datos.** Comprueba fechas, nombres y versiones en una fuente y pon el enlace en la descripción. Si algo es una recreación, dilo.

### Sonido
16. La voz manda. Los efectos acompañan y no la tapan. La mezcla aprobada deja la voz unos **8,7 dB** por encima del resto mientras habla.
17. Usa sonidos grabados de `Biblioteca/Sonidos` (CC0). Si añades alguno, comprueba su licencia y apúntalo en `FUENTES.txt`.
18. Volumen final cerca de **-14 LUFS**, con pico por debajo de -1 dBFS.

### Permisos y seguridad
19. Pide un sí claro antes de: gastar créditos o dinero, descargar archivos, publicar, subir a GitHub o cambiar la cuenta de YouTube. Un permiso vale para esa vez.
20. No escribas contraseñas ni claves en archivos o mensajes. La clave de voz está en la variable de entorno `FISH_API_KEY`; no la muestres.
21. No publiques datos personales: correo, nombre o rutas de usuario. Los `.blend` pueden guardar rutas, así que no los subas a un repositorio público sin revisarlos.
22. **No borres ni sobrescribas una versión aprobada.** Antes de cambiarla, copia el MP4 y los scripts a `VersionN/`.

## 3. Carpetas

```text
migajas/
  Biblioteca/Sonidos/     efectos CC0 y FUENTES.txt
  Fabrica/voz.py          funciones de voz que usa narrar.py
  Episodio01/             primer episodio (Oeste), con otro método: ver README.md
  Episodio02/Guion/       vídeo largo en curso: guion con escenas y guion.txt
  Shorts/Creeper/         además contiene piezas que Herobrine reutiliza: NO la muevas ni la borres
  Shorts/FinDelMundo/     mismas carpetas que Herobrine; necesita Herobrine y Creeper
  Shorts/Herobrine/
    guion.txt             texto exacto que lee la voz
    Guion_y_titulo.md     gancho, título, tramos y fuente
    Audio/                toma.wav (original), marcas.json, voz.wav, palabras.json, mezcla.wav
    Scripts/              narrar.py, escena.py, montar.py, miniatura.py
    Sombra.blend          escena generada por escena.py: no la edites a mano
    Render/               f_0001.png ... f_0900.png
    Remotion/             index.jsx: zooms e interferencias
    Entrega/              vídeo, miniatura y Publicacion.txt
    Version1..4/          copias de seguridad
```

`Herobrine/Scripts/escena.py` lee y ejecuta la primera parte de `Creeper/Scripts/escena.py`, hasta la línea que empieza por `X = [i * 60`. Si cambias algo ahí, afecta a los dos Shorts.

**Si trabajas desde una copia de GitHub:** el Creeper está en la raíz, no en `Shorts/Creeper`, y Herobrine no encontrará sus piezas. Copia la carpeta `Scripts/` de la raíz a `Shorts/Creeper/Scripts/` antes de ejecutar nada. El Ghast sí está preparado para la estructura de GitHub. Es una variante más simple, sin Remotion y con los sonidos creados en `montar.py`; para el siguiente Short, sigue usando Herobrine como plantilla.

**Programas:** Blender 5.3 (`E:\New Folder\blender.exe`), Python con `numpy`, `Pillow` y `faster_whisper`, ffmpeg y Node.

## 4. Pasos para un Short nuevo

Los comandos son para PowerShell y se ejecutan **desde la carpeta del Short**, por ejemplo `E:\migajas\Shorts\Nuevo`.

### Paso 1. Tema, gancho y guion
1. Propón un tema con interés real y comprueba los hechos.
2. Escribe varios ganchos y puntúalos:

   ```powershell
   python ..\Creeper\Scripts\nota.py "primer gancho" "segundo gancho"
   ```

   Necesita la skill `yt-script` en `~/.claude/skills`. La opción `--guion` puntúa siempre `Creeper/guion.txt`; para puntuar otro guion, copia `nota.py` a su carpeta `Scripts`.
3. Escribe unas 95-105 palabras para 30 segundos.
4. Enseña el gancho, el guion y las notas. **Espera el visto bueno.**

### Paso 2. Carpeta
Crea `Shorts/Nuevo` con `Audio`, `Render`, `Entrega` y `Scripts`. Copia de Herobrine los scripts y, de `Remotion`, solo `index.jsx`, `package.json` y `package-lock.json`. Crea `Remotion/public` y ejecuta `npm.cmd ci` dentro de `Remotion`.

**No copies `Audio/toma.wav` ni `Audio/marcas.json`:** si existen, `narrar.py` los reutiliza y sonaría la voz del Short anterior.

### Paso 3. Voz

```powershell
python Scripts\narrar.py
```

Crea `voz.wav` y `palabras.json`, con el segundo exacto de cada palabra. **Toda la animación, los efectos y los subtítulos dependen de ese archivo.** Si cambia el guion, guarda aparte `toma.wav` y `marcas.json`, vuelve a generar la voz y revisa todos los tiempos.

### Paso 4. Escena
Avisa antes de empezar (regla 4). Edita `escena.py`: un plano por idea, con los tiempos ligados a las palabras mediante `t("palabra", n)`, donde `n` es la repetición y empieza en 0. En `escena.py` devuelve fotogramas; en `montar.py`, segundos.

```powershell
& "E:\New Folder\blender.exe" -b --python-exit-code 1 -P Scripts\escena.py
```

### Paso 5. Muestras antes del render
Renderiza unos fotogramas sueltos al 40 % en una carpeta temporal y **míralos**:

```powershell
& "E:\New Folder\blender.exe" -b Sombra.blend --python-expr "import bpy,tempfile; s=bpy.context.scene; s.render.resolution_percentage=40; s.render.filepath=tempfile.gettempdir()+'/muestra_'" -f 36,182,440
```

Busca caras cortadas, manos que atraviesan objetos, texto ilegible, planos demasiado oscuros y cosas detrás de los subtítulos.

### Paso 6. Render
Todo:

```powershell
& "E:\New Folder\blender.exe" -b Sombra.blend -a
```

Solo lo que cambió, por ejemplo del 54 al 200:

```powershell
& "E:\New Folder\blender.exe" -b Sombra.blend -s 54 -e 200 -a
```

Para ir más rápido, usa dos procesos a la vez, uno con `-s 1 -e 900 -j 2 -a` y otro con `-s 2 -e 900 -j 2 -a`. Juntos hacen unos 2,6 fotogramas por segundo en este PC. No abras más.

### Paso 7. Efectos, sonido y montaje
Adapta estas partes, que son propias de cada guion:

| Archivo | Qué cambiar |
|---|---|
| `Remotion/index.jsx` | `GOLPES` (zooms) e `INTERFERENCIAS` |
| `montar.py`, `sonido()` | Los efectos de cada plano y los silencios (`callan`) |
| `montar.py`, `GRUPOS` | Palabras por subtítulo; la suma debe ser igual al número de palabras |
| `montar.py`, `video()` | El nombre del MP4 |
| `escena.py` | El nombre del `.blend` que guarda |
| `miniatura.py` | La pose y el texto |

Los tiempos de la estática en `montar.py` deben coincidir con `INTERFERENCIAS`. El volumen general de los efectos es `VOL_EFECTOS`, y `tope` recorta los más fuertes.

```powershell
python Scripts\montar.py sonido
```

```powershell
python Scripts\montar.py
```

El primero crea solo `Audio/mezcla.wav`. El segundo monta todo y tarda cerca de 100 segundos. **Si solo cambia el sonido**, ejecuta el primero y sustituye la pista sin volver a codificar la imagen:

```powershell
ffmpeg -i Entrega\Herobrine_Short.mp4 -i Audio\mezcla.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.2:LRA=9" -ar 48000 -c:a aac -b:a 192k -movflags +faststart Entrega\nuevo.mp4
```

### Paso 8. Miniatura y textos

```powershell
& "E:\New Folder\blender.exe" -b -P Scripts\miniatura.py
```

```powershell
python Scripts\miniatura.py
```

- **Miniatura:** tres palabras como máximo, distintas de las del título.
- **`Entrega/Publicacion.txt`:** título, descripción con fuente y aviso de vídeo no oficial, 3 hashtags, etiquetas y comentario para fijar. Usa el de Herobrine como modelo.

## 5. Comprobaciones antes de entregar

- [ ] 900 fotogramas, 30 segundos, 1080x1920 y con audio.
- [ ] Volumen cerca de -14 LUFS y pico por debajo de -1 dBFS.
- [ ] Una transcripción automática del **vídeo final** coincide con el guion. Los nombres propios pueden salir mal escritos.
- [ ] Una hoja de fotogramas de todos los planos, revisada con la vista.
- [ ] Ningún tramo quieto sin motivo.
- [ ] Los datos, el título y la descripción coinciden con la fuente.
- [ ] La versión anterior está guardada.

```powershell
ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,duration,nb_read_packets -of csv=p=0 Entrega\Herobrine_Short.mp4
```

```powershell
ffmpeg -hide_banner -nostats -i Entrega\Herobrine_Short.mp4 -vn -af ebur128=peak=true -f null -
```

## 6. Entrega

- `Nombre_Short.mp4` es el que se sube a YouTube.
- `Nombre_Short_movil.mp4` es una copia comprimida, solo para enviarla por el chat.
- Di qué cambió, qué comprobaste y qué debe mirar o escuchar la persona.
- Unos días después de publicarlo, mirad la retención en YouTube Studio y usad ese dato en el siguiente guion.

## 7. Problemas conocidos

| Problema | Solución |
|---|---|
| `faster_whisper` falla al abrir un archivo de audio | Decodifícalo con ffmpeg a `float32`, 16 kHz, mono, y pásale el array (como en `narrar.py`) |
| ffmpeg no acepta patrones con `*` | Haz las hojas de fotogramas con Pillow |
| `montar.py` dice «faltan fotogramas» | Renderiza los que indica |
| `t("palabra")` falla | La palabra debe ir en minúsculas y como aparece en `palabras.json`; revisa también el número de repetición |
| El vídeo pesa más de unos 30 MB y no llega al chat del móvil | Envía la copia `_movil` |

**Antes de grabar una voz o publicar**, lee `Privado/Voz.md` (licencia y saldo). La carpeta `Privado/` está solo en el PC: no la subas a GitHub.

## 8. Estado a 22-12-2026

- **Creeper:** terminado.
- **Herobrine:** terminado y aprobado (versión 4 con los efectos más bajos). El vídeo bueno es el de `Entrega`; `Version4` guarda el anterior, con los efectos altos.
- **Ghast:** terminado y subido a GitHub.
- **Episodio 2 (vídeo largo):** guion escrito, «El mundo de Herobrine existe». Guion **aprobado el 22-12-2026**, con tres líneas cambiadas ese día para que no parezca que se juega (el anterior está en `Guion/Version1`): no lo cambies sin permiso. `Episodio02/Scripts/narrar.py` está listo para hacer la voz por capítulos (sin argumentos enseña el coste y no gasta: unos 0,14 $ todo el guion). La persona **aprobó la voz** «Rico anime puech» el 22-12-2026 tras oír una prueba. En `Audio/Pruebas/01` a `10` está todo el guion en **borrador** (modelo gratuito: sirve para probar tiempos, no para el vídeo final): 8 min y 5 s sin pausas entre capítulos, a unas 200 palabras por minuto. `Borrador_voz_completa.mp3` los une. Revisa al oído «Herobrine», «cavado» (capítulo 2) y «borrado» (capítulo 4): la transcripción automática no los entendió. Falta grabar la definitiva. Todavía no hay escena ni montaje.
- **GitHub (22-12-2026):** el proyecto está subido a https://github.com/HenryAcevedo16/migajasgaming, que es **público**. Allí el Creeper está en la raíz, el Ghast en `Ghast/` y lo demás con las mismas carpetas que en el PC. No se suben `Privado`, `Render`, `node_modules`, los fotogramas de `Episodio01/Remotion/public/planos`, los zips ni archivos de más de 100 MB. En el PC, solo `Shorts/Creeper` es un repositorio de Git y va por detrás de GitHub: para subir algo, usa una copia aparte del repositorio. Los `.blend` guardan el nombre de usuario de Windows: quítalo de la copia antes de subirla.
- **FinDelMundo** (Short para el 23-12-2026): la persona pidió mejorar la versión 1 (guardada en `Version1`). La versión 2 (en `Version2`) tiene el mismo guion y la misma voz, con 22 planos nuevos. La **versión 3**, en `Entrega`, cambia la apertura (cara a cara y giro de cámara) y pone una sombra oscura detrás de los subtítulos; está **aprobada el 22-12-2026**: no la cambies sin permiso y sin copiarla antes. Está en GitHub sin `Version1`, `Version2` ni los vídeos intermedios de `Remotion/public`. Es la referencia visual más avanzada: textura de píxeles (`pixela`), niebla por plano (`niebla`), viajero que envejece (`caminante(edad=0..3)`) y figura que lo sigue (`eco`). Su `Scripts/render.py` carga solo el plano que toca y es mucho más rápido que `-a`; sirve también para muestras al 40 %. Si Blender avisa de «Shadow buffer full», sube `shadow_pool_size` (aquí 2048): si no, las luces parpadean. Un foco con `bruma` alta se ve como un cuadrado en la niebla: sácalo del encuadre.
- **Disco11:** historia descartada por la persona. No la retomes.
- **Siguiente Short:** sin tema elegido.

## 9. Vídeos largos

**Este método está decidido, pero todavía no se ha terminado ningún vídeo con él.** Corrige esta sección con lo que se aprenda en el episodio 2.

### Formato
- De 8 a 10 minutos, horizontal, 1920x1080 y 30 fps. Mismo estilo oscuro de cubos y misma voz que los Shorts.
- Dividido en capítulos. Cada uno contesta una pregunta y abre la siguiente.
- De 5 a 6 escenarios que se reutilizan con otra luz, cámara u objetos.
- **La persona no juega ni graba partidas.** Todo lo que se ve se recrea en Blender, también las partes en las que «entramos» en un mundo. No pidas capturas del juego y deja claro en pantalla que es una recreación.

### Guion
- El original es `EpisodioNN/Guion/Guion_y_escenas.md`: las líneas con `>` son lo que se ve y el resto lo dice la voz. Al final, tras `---`, van las fuentes.
- `guion.txt` contiene solo lo que dice la voz. Si cambias el `.md`, actualízalo también.
- Usa `nota.py` solo para el gancho. La nota de `--guion` está pensada para 30 segundos y no sirve aquí.
- Calcula entre 150 palabras por minuto y las 206 del Short de Herobrine. La duración real se sabe al tener la voz.

### Orden de trabajo
1. La persona aprueba el guion.
2. Voz **por capítulos**, para poder repetir uno sin rehacer todo. Antes, comprueba el coste y pide permiso.
3. **Piloto:** el primer minuto terminado del todo, con voz, animación, sonido y subtítulos. La persona lo ve y lo aprueba antes de seguir.
4. El resto de capítulos, uno a uno.
5. Unión, volumen final, miniatura horizontal y textos.
6. De 2 a 3 Shorts sacados del vídeo.

### Qué hay que adaptar de los scripts de Herobrine
Están hechos para 30 segundos en vertical:

- `narrar.py`: lee un solo `guion.txt` y guarda una sola toma.
- `escena.py`, `montar.py`, `miniatura.py` e `index.jsx`: tamaño de imagen, posición de los subtítulos y los 900 fotogramas fijos.
- Rutas: `../../Fabrica` y `../Creeper` cuentan carpetas desde `Shorts/Nombre`.
- Comprobaciones de la sección 5: cambian el tamaño, la duración y el número de fotogramas.

Al ritmo de la sección 4, 8 minutos son unos 14.400 fotogramas: cerca de hora y media de render, o más si la escena es pesada.
