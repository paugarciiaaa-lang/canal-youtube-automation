# Montaje automático de clips Flow en GitHub Actions

Esta fase recibe los MP4 descargados manualmente de Flow y los monta con la narración ya grabada. No genera clips dentro de Flow.

## Estructura de episodio

```
assets/flow/episodes/mi-episodio/
├── clips/
│   ├── 001_hook.mp4
│   ├── 002_producto.mp4
│   ├── 003_matriz.mp4
│   └── ...
├── voiceover.mp3
└── subtitles.srt   # opcional
```

Nombra los clips con números al inicio para que el orden sea estable. Usa 16:9 horizontal para documentales largos. Si generas clips verticales, el montaje actual los encuadra en 16:9 con bandas negras; no los estira.

## Ejecutar

1. Genera y descarga los clips desde Google Flow.
2. Guarda la narración final como `voiceover.mp3`.
3. Si tienes subtítulos SRT, colócalos en la misma carpeta.
4. Sube la carpeta al repositorio y confirma el cambio. Si el repositorio es público, estos archivos serán públicos; para materiales privados usa un repositorio privado.
5. En GitHub → Actions → **Montar documental con clips de Google Flow** → Run workflow.
6. Escribe el ID exacto de la carpeta, por ejemplo `mi-episodio`.
7. Descarga el artefacto `flow-video-mi-episodio`.

El job normaliza los clips a 1920×1080, 30 fps, los concatena en orden, añade la narración, quema el SRT si se activa y entrega un MP4 más un informe QA. Si existe `music.mp3`, se mezcla al 10% por defecto; si existe `sfx.csv`, los efectos se colocan en sus marcas de tiempo.

## Controles

- Si los clips no cubren la duración de la narración, el job falla con un mensaje; no repite automáticamente una secuencia ni congela una imagen.
- El audio original de los clips se descarta para evitar diálogos o sonidos inconsistentes. La música y los SFX son opcionales y solo deben añadirse si su licencia comercial está documentada. El SFX se programa con `sfx.csv` (columnas `file,start_seconds,volume`).
- No publica en YouTube ni ejecuta el workflow diario.
- Los artefactos se conservan 14 días.
