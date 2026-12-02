# Automatización de documentales financieros — Industrias en la sombra

Proyecto reorientado a documentales financieros en español sobre empresas, monopolios invisibles, concentración de mercado y cadenas de suministro. El nombre definitivo del canal queda por elegir.

## Calendario editorial previsto

- Un documental nuevo cada día, con objetivo de publicación a las 21:00 (Europe/Madrid).
- Cinco Shorts por documental.
- La cola prototipo actual utiliza cinco franjas (12:00, 14:00, 16:00, 18:00 y 20:00); no coincide con el horario final solicitado de 22:00 y debe rediseñarse antes de activarse.
- Rampa inicial: día 1 = 1 Short; día 2 = 2; día 3 = 3; día 4 = 4; desde el día 5 = 5 Shorts diarios.
- Zona horaria: Europe/Madrid.

## Fábrica continua de temas actuales
- Estrategia de generación continua, actualización diaria, efemérides, verificación de novedades y antirrepetición: `docs/topic_factory_currentness.md`.
- Los 20 temas financieros iniciales son una semilla: 7 pertenecen al Pilar 1 y 13 a otros temas financieros. La fábrica genera nuevos candidatos y selecciona según una cuota móvil aproximada de 35% para el Pilar 1.
- Antes de programar cada episodio, volverá a comprobar el estado del caso y las fuentes. Si no hay actualidad fiable, elegirá un tema evergreen sin inventar una conexión con el día.

## Generación actual

El workflow `.github/workflows/generar-video.yml`:

- Se ejecuta manualmente o mediante el horario diario de GitHub Actions.
- Comprueba la hora local para evitar ejecutar dos veces el mismo día por el cambio horario.
- Fija MoneyPrinterTurbo en la versión `v1.3.10` para evitar cambios inesperados de `main`.
- Usa caché de dependencias Python.
- Genera guiones financieros en español de España con investigación corporativa, fuentes primarias y separación entre hechos, estimaciones e hipótesis.
- Intenta Gemini 3.5 Flash Lite y después Gemini 3.8 Flash; si ambos fallan o generan un vídeo demasiado corto, recurre a OpenRouter.
- Comprueba el MP4 y su duración tras cada intento antes de darlo por válido, evitando aceptar vídeos incompletos o de menos de 9 minutos.
- Da hasta 150 minutos a cada intento de proveedor y hasta 180 minutos al trabajo completo, con registro de errores.
- Usa búsquedas visuales ordenadas por tramos del guion. El modo predeterminado reemplaza el metraje por escenas vectoriales 2D Stickman financieras (fábricas, gafas, cadenas de propiedad, precio/coste y poder de mercado).
- Añade un storyboard temporal basado en la transcripción y busca fotografías/documentos de Wikimedia Commons; solo inserta recursos con licencia identificada y evita repetir la misma imagen.
- Aplica subtítulos karaoke por frases: la frase permanece visible y cada palabra se resalta en amarillo al pronunciarse.
- Añade un renderer financiero 2D Stickman de pantalla completa, manteniendo narración y subtítulos. Las imágenes de Google Flow pueden sustituirlo manualmente.
- Aumenta el tiempo límite de concatenación de FFmpeg y permite procesar dos clips simultáneamente para reducir el cuello de botella del montaje.
- Comprueba que el MP4 exista y dure al menos 10 minutos; el objetivo editorial actual es de 14-17 minutos.
- Guarda el vídeo y los datos básicos como artefacto de GitHub Actions durante 14 días.
- Incluye 20 temas iniciales de finanzas (7 del Pilar 1 y 13 de otras áreas) y mantiene un historial para evitar repeticiones; la fábrica amplía el catálogo.

Los secretos requeridos se configuran en GitHub Actions como `GEMINI_API_KEY` y `PIXABAY_API_KEY`. No deben guardarse en el repositorio ni compartirse en conversaciones.

## Estado de automatización

La generación del documental largo está configurada, pero debe superar pruebas reales de calidad y estabilidad antes de considerarse lista para producción. El perfil financiero activa por defecto el renderer 2D Stickman. El modo `stock` permite conservar el montaje anterior y `flow_images` usar imágenes creadas manualmente en Google Flow.

La cola de Shorts está implementada como lógica de planificación, pero todavía no genera automáticamente los cinco clips, no conserva sus archivos de vídeo y no los publica. La publicación automática del documental largo en YouTube también permanece desactivada.

## Cola de Shorts

La lógica está en `scripts/shorts_queue.py`. Mantiene cada documental y sus cinco Shorts, consulta qué pieza corresponde a una franja y permite marcarla como publicada para evitar duplicados.

Ejemplos:

```bash
python scripts/shorts_queue.py init
python scripts/shorts_queue.py add --video-id doc-001 --publish-date 2026-11-10 --short-paths out/doc-001-short-1.mp4 out/doc-001-short-2.mp4 out/doc-001-short-3.mp4 out/doc-001-short-4.mp4 out/doc-001-short-5.mp4
python scripts/shorts_queue.py due --date 2026-11-12 --slot 12:00
python scripts/shorts_queue.py mark --video-id doc-001 --short-number 3 --published-at 2026-11-12T12:00:00+01:00
```

Los vídeos deben estar generados y disponibles antes de su hora de publicación. La cola solo decide qué archivo corresponde a cada franja; la integración de renderizado y publicación se añade en fases posteriores.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

El workflow de GitHub Actions ejecuta las pruebas de la cola cuando cambia ese código.

## Protección de monetización y calidad editorial

La política completa está en [MONETIZATION_POLICY.md](MONETIZATION_POLICY.md). El prompt exige investigación contrastable, fuentes corporativas y regulatorias, separación entre hechos y estimaciones, análisis original y revisión de derechos. La música permanece desactivada.

**Riesgos pendientes:** el pipeline no verifica de forma independiente cada fuente; no crea todavía un inventario completo de licencias por clip; y la autorización comercial de Edge TTS no está confirmada. Por tanto, no puede certificar que un vídeo sea monetizable. Cada ejecución debe mostrar estos puntos como revisión pendiente.

Referencias oficiales: [políticas de monetización de YouTube](https://support.google.com/youtube/answer/1311392), [contenido adecuado para anunciantes](https://support.google.com/youtube/answer/6162278) y [licencia de Pixabay](https://pixabay.com/service/license-summary/).


## Google Flow (Google AI Pro) — modo visual opcional

El workflow permite seleccionar `visual_mode: flow_images` para sustituir los clips de stock por imágenes creadas manualmente en Google Flow. Consulta [docs/google_flow_images.md](docs/google_flow_images.md) para el proceso completo.

La generación dentro de Flow sigue siendo manual: Google AI Pro no proporciona por sí solo una API de Flow para GitHub Actions. El renderer local de GitHub Actions añade movimiento de cámara suave, conserva la narración y aplica subtítulos. El modo predeterminado del workflow es `stickman_2d`; no se requieren imágenes subidas para que la ejecución programada tenga este estilo.

## Perfil financiero: Pilar 1

El perfil editorial está en `data/channel_profile_finance.json` y la guía del Pilar 1 en [docs/finance_pillar_1.md](docs/finance_pillar_1.md). El objetivo editorial de «Monopolios invisibles e industrias en la sombra» es aproximadamente el 35% del calendario. El tema piloto de las gafas está marcado como pendiente de verificación: el sistema no debe asumir que el 80%, el coste de 15 dólares ni la afirmación de una fábrica común son hechos.

El workflow manual permite elegir `stickman_2d` (predeterminado), `stock` o `flow_images`. En las ejecuciones programadas se aplica el renderer Stickman 2D financiero automáticamente.


## Nuevo workflow Google Flow — Stickman financiero

La guía de producción de clips animados con el personaje recurrente aprobado está en [docs/flow_video_workflow.md](docs/flow_video_workflow.md). Incluye investigación previa, guion por capítulos, storyboard, continuidad con fotogramas de referencia, montaje, gráficos verificados y control de calidad. Usa [prompts/flow_scene_prompt_template.md](prompts/flow_scene_prompt_template.md) para cada clip y [docs/flow_episode_package_template.md](docs/flow_episode_package_template.md) para preparar el paquete del episodio.

**Importante:** Flow se opera manualmente; este repositorio no automatiza su navegador ni genera clips dentro de Google Flow. La guía separa una prueba visual corta de la generación de documentales largos para evitar ejecutar todo el pipeline al probar el estilo.


### Control de créditos de Google Flow

Antes de generar clips, consulta [docs/flow_credit_budget.md](docs/flow_credit_budget.md) y ejecuta [scripts/flow_credit_budget.py](scripts/flow_credit_budget.py) con el CSV de planificación. El presupuesto predeterminado es 100 créditos por episodio (8 clips de 8 s + hasta 2 reemplazos en Veo 3.1 Lite, sujeto al coste que muestre Flow). La generación en Flow sigue siendo manual; el planificador sirve como barrera de presupuesto.

### Montaje de clips animados de Google Flow

Tras descargar los clips y la narración, sigue [docs/flow_clip_montage.md](docs/flow_clip_montage.md) y ejecuta la acción **Montar documental con clips de Google Flow**. El script [scripts/flow_clip_montage.py](scripts/flow_clip_montage.py) normaliza y concatena clips, añade voz y subtítulos opcionales y entrega un MP4 con informe QA. La generación en Flow sigue siendo manual; este job solo monta los archivos que subas.

### Paquete automático de prompts para imágenes Flow

Cada generación de documental crea un storyboard visual y lo convierte automáticamente en un paquete de prompts para Google Flow. Descarga el artefacto `flow-image-prompts-<run>` desde GitHub Actions. Incluye `PROMPTS_FLOW.md`, un CSV de escenas y un prompt TXT por escena. La generación de imágenes sigue siendo manual en Flow.
\n\n### Validación automática de imágenes Google Flow\n\nAntes de renderizar el modo `flow_images`, GitHub Actions valida las imágenes de `assets/flow/current` contra `output/flow_prompt_pack/scene_manifest.csv`. Comprueba escenas faltantes o sobrantes, archivos dañados, resolución mínima 1280×720, relación 16:9 y duplicados byte a byte. Si hay errores, el render se detiene y se sube el informe `flow-image-validation-<run>` (Markdown y JSON) como artefacto durante 14 días. La validación técnica no reemplaza la revisión visual de que cada imagen encaje con la narración y respete la referencia del personaje.\n