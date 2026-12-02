# Validación automática de imágenes de Google Flow

El script `scripts/flow_image_validation.py` compara las imágenes descargadas con `output/flow_prompt_pack/scene_manifest.csv`.

## Uso local

Después de guardar las imágenes con el nombre exacto de la columna `filename` (por ejemplo `001_factory.png`) dentro de `assets/flow/current`, ejecuta:

```bash
python -m pip install pillow
python scripts/flow_image_validation.py --strict
```

Genera:
- `output/flow_image_validation_report.md`: checklist legible por escena.
- `output/flow_image_validation_report.json`: resultado estructurado.

## Qué valida
- Una imagen presente por escena esperada.
- Archivos decodificables.
- Resolución mínima 1280×720.
- Relación de aspecto 16:9 (tolerancia configurable en el script).
- Duplicados byte a byte.
- Archivos extra que no aparecen en el manifiesto (advertencia).

El modo `--strict` devuelve error si falta una escena, hay duplicados o un archivo no cumple los requisitos técnicos. El workflow de renderizado de imágenes Flow lo ejecuta antes del montaje y se detiene si la validación falla.

## Qué no puede validar
No determina si la imagen representa correctamente la narración, si el personaje coincide visualmente con la referencia o si hay errores semánticos. Esas comprobaciones requieren revisión visual humana. La generación y descarga desde la web de Flow sigue siendo manual; este validador no abre Flow ni genera imágenes.
