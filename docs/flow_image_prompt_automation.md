# Automatización de prompts para imágenes de Google Flow

El workflow genera automáticamente un paquete de prompts a partir de output/visual_storyboard.json.

## Automatizado
- Un prompt por escena del storyboard.
- Contexto narrativo, foco visual y tipo de escena.
- Bloqueo del diseño Stickman 2D aprobado.
- Composición 16:9, una salida por prompt y prohibición de texto/cifras/logos dentro de la imagen.
- CSV con orden, tiempos, foco y estado.
- Documento PROMPTS_FLOW.md y manifest.json.
- Paquete descargable como artefacto de GitHub Actions durante 14 días.

## Uso
1. Ejecuta Generar vídeo del canal.
2. Descarga el artefacto flow-image-prompts.
3. Abre PROMPTS_FLOW.md y la carpeta prompts.
4. En Google Flow, selecciona Image estándar, adjunta la referencia del Stickman, elige 16:9 y una salida.
5. Pega los prompts escena a escena y descarga las imágenes aprobadas.
6. Renómbralas exactamente como la columna `filename` de `scene_manifest.csv` (por ejemplo `001_factory.png`) y colócalas en `assets/flow/current`.\n7. Mantén en esa carpeta solo las imágenes del episodio actual.\n8. Antes de renderizar, el workflow ejecuta `scripts/flow_image_validation.py --strict`; si falta una escena, hay archivos extra, duplicados exactos, una imagen dañada, resolución inferior a 1280×720 o formato distinto de 16:9, se detiene.\n9. Descarga el artefacto `flow-image-validation-<run>` para revisar el informe Markdown/JSON.

## Créditos y límites
- Preparar prompts no llama a Flow ni consume créditos.
- Generar y descargar imágenes sigue siendo manual en la interfaz; no se automatiza el navegador ni existe una integración Flow comprobada en este workflow.
- La ayuda actual de Google indica que Image estándar usa límites diarios por modelo, no el saldo mensual de créditos Flow. Comprueba el límite actual en la interfaz.
- Las consultas al Agent no consumen créditos, pero la generación de medios con Agent sí. No usar Agent para generar imágenes en lote si el objetivo es ahorrar créditos.

## Calidad
Los prompts se basan en subtítulos y no verifican hechos. No generar documentos falsos que parezcan originales ni cifras/logos sin verificar; los datos se añaden en edición.
