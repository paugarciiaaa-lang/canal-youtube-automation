# Google Flow: imágenes manuales + montaje automático

Este modo utiliza Google AI Pro desde la interfaz web de Flow para generar imágenes; no llama a una API de Flow ni automatiza la sesión de Google.

## Preparación

1. Ejecuta el workflow **Generar vídeo del canal** manualmente con el tema.
2. En Google Flow, genera imágenes horizontales 16:9 para las escenas del documental. Mantén una dirección visual coherente y pide que no incluyan texto, marcas de agua ni subtítulos.
3. Descarga las imágenes en PNG, JPG o WebP. Ordénalas con nombres como `001-intro.png`, `002-contexto.png`, `003-prueba.png` para controlar la secuencia.
4. Súbelas al repositorio en `assets/flow/current/` y confirma el cambio. **Si el repositorio es público, las imágenes que subas también serán públicas.** No subas imágenes privadas ni datos personales.
5. En GitHub → Actions → Generar vídeo del canal → Run workflow, selecciona `flow_images` en `visual_mode`.

El workflow primero genera el guion, la narración y los subtítulos con el pipeline existente. Después, el modo Flow reemplaza el vídeo de stock por una presentación de tus imágenes con zoom suave, conserva la narración original y vuelve a aplicar los subtítulos. El resto del flujo (metadatos, miniatura, revisión y artefacto) continúa igual.

## Recomendaciones de generación

- Genera una imagen por cada cambio visual importante; el renderer reparte la duración del vídeo entre todas las imágenes.
- Mantén el mismo estilo artístico, paleta y diseño de personajes/objetos entre escenas.
- No presentes una imagen generada como fotografía real o evidencia documental. Para hechos históricos, rotula las recreaciones como ilustraciones cuando corresponda.
- Revisa manualmente que las imágenes correspondan al guion y que no contengan errores visuales.

## Limitaciones

- La generación de imágenes sigue siendo manual en Flow; Google AI Pro no se convierte en una API para GitHub Actions.
- El modo usa un zoom lento sobre imágenes fijas, no genera movimiento real dentro de la escena.
- No cambia automáticamente la generación de stock: el modo predeterminado sigue siendo `stock`.
- El estilo de subtítulos en Flow se vuelve un subtítulo SRT estándar quemado en la imagen; el render karaoke final del modo stock no se reutiliza en esta sustitución.
