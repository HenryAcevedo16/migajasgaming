# MigajasGaming

**¿Vas a continuar el proyecto? Empieza por [AGENTS.md](AGENTS.md):** explica cómo hacemos los Shorts y los vídeos largos, las reglas y el estado actual. Este archivo guarda los detalles del episodio 1.

## Episodio 1 · Paso del Cobre

- [Vídeo y miniatura](Episodio01/Entrega/) para publicar.
- [Textos para las cuatro redes](Episodio01/Publicacion/Redes.txt).
- [Proyecto 3D animado](Episodio01/Blender/Paso_del_Cobre_Fluido.blend).
- [Montaje final](Episodio01/Remotion/index.jsx) con capas, efectos y subtítulos. En Episodio01/Remotion ejecuta `npm.cmd run studio` para editar, `npm.cmd run verificar` para comprobar los recursos y `npm.cmd run render` para exportar.
- El subtítulo inicial elegido es «¿Cómo enfrentarías…?». El audio original se mantiene. Para exportar la alternativa «¿Tú…?» ejecuta `npm.cmd run render:tu`. La miniatura es el primer fotograma.
- Guion contiene el texto aprobado. Audio guarda la toma original de Fish, las marcas locales, la voz procesada y los efectos. Remotion/public guarda la mezcla final y las imágenes que usa el vídeo.

## Episodio 2

El episodio 2 trata del mundo de Herobrine y sigue el método de la sección 9 de [AGENTS.md](AGENTS.md). Los pasos de abajo eran el plan anterior, para continuar la historia del Oeste.

1. Trabaja en Episodio02. Empieza por Guion/guion.txt y define las escenas antes de generar la toma.
2. Reutiliza los modelos de Biblioteca/Blender. Paso_del_Cobre_Eevee contiene el pueblo, Paso_del_Cobre_Vaquero añade al protagonista y Forajidos incluye los personajes secundarios y la utilería. Guarda una copia del set elegido en Episodio02/Blender antes de editar. Biblioteca/Planos permite revisar los encuadres y las poses.
3. Conserva la toma y las marcas nuevas en Audio. Fabrica/voz.py es el archivo de referencia original. Necesita los módulos de la fábrica claves e idiomas. El episodio 1 adaptó esas importaciones en Audio/Scripts.
4. En Episodio02/Remotion instala las dependencias con `npm.cmd ci --ignore-scripts`. Crea la composición del segundo episodio con sus propias marcas y renders. Los cortes, la duración y la interfaz de Episodio01/Remotion/index.jsx pertenecen al primer guion.
5. Guarda el MP4 y la miniatura en Entrega y los textos de cada red en Publicacion.

## Reconstruir el episodio 1

La edición de Remotion usa 943 imágenes de Remotion/public/planos. Para regenerar imágenes faltantes desde Forajidos.blend, el script Blender/Scripts/movimiento.py acepta los argumentos banda, actor y vuelo después de -- en ejecuciones separadas de Blender. Si un PNG ya existe se reutiliza. El archivo .blend animado permite editar los movimientos 3D. La composición del gancho, los textos y el sonido están en Remotion.
