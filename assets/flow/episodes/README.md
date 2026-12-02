# Clips de Flow por episodio

Crea una carpeta por episodio:
`assets/flow/episodes/EPISODE_ID/`

Dentro coloca:
- `clips/001_hook.mp4`, `002_contexto.mp4`, etc. (clips descargados de Flow en el orden de montaje)
- `voiceover.mp3` (narración final)
- `subtitles.srt` (opcional; se quema si activas la opción)
- `music.mp3` (opcional; solo música con licencia comercial documentada)
- `sfx/` (opcional; efectos de sonido individuales)
- `sfx.csv` (opcional; tabla de tiempos y volumen de cada efecto)

Formato de `sfx.csv` (el campo `file` se resuelve desde la carpeta del CSV):

```csv
file,start_seconds,volume
sfx/cash_register.mp3,12.4,0.22
sfx/machinery.mp3,145.0,0.15
sfx/paper.mp3,282.7,0.18
```

El volumen de cada SFX es un multiplicador entre 0 y 2; usa valores bajos para que no compita con la narración. La música se mezcla al 10% por defecto. No subas música o efectos si no tienes derecho a usarlos.

Después abre GitHub → Actions → **Montar documental con clips de Google Flow** → Run workflow, escribe el ID de la carpeta y ejecuta.

El job solo monta los archivos ya generados: no inicia Flow, no genera clips, no publica en YouTube y no modifica el workflow diario. El vídeo y el informe QA se entregan como artefacto durante 14 días.

Nota: el repositorio es público; subir clips, voz, música, efectos o guion a este directorio los hace públicos. No subas material privado ni archivos con datos personales.
