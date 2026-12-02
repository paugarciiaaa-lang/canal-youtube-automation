# Clips de Flow por episodio

Crea una carpeta por episodio:
`assets/flow/episodes/EPISODE_ID/`

Dentro coloca:
- `clips/001_hook.mp4`, `002_contexto.mp4`, etc. (clips descargados de Flow en el orden de montaje)
- `voiceover.mp3` (narración final)
- `subtitles.srt` (opcional; se quema si activas la opción)

Después abre GitHub → Actions → **Montar documental con clips de Google Flow** → Run workflow, escribe el ID de la carpeta y ejecuta.

El job solo monta los archivos ya generados: no inicia Flow, no genera clips, no publica en YouTube y no modifica el workflow diario de documentales. El vídeo y el informe QA se entregan como artefacto durante 14 días.

Nota: el repositorio es público; subir clips, voz o guion a este directorio los hace públicos. Para material privado, usar un repositorio privado o una transferencia segura que no publique los assets.
