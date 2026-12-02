# Generación de imágenes con Google Flow — modo económico

Este módulo complementa el workflow del canal. Flow se usa para crear imágenes 2D con el Stickman recurrente; GitHub prepara el guion visual y monta las imágenes descargadas.

## Importante: imágenes vs. vídeo y Agent

Según la ayuda oficial de Google Flow consultada el 2 de diciembre de 2026:

- La generación de imágenes y el upscale en el **prompt estándar de imagen** no descuentan los créditos mensuales de Flow/AI; tienen límites diarios por modelo.
- En Google AI Plus/Pro, Nano Banana Pro dispone de hasta 100 imágenes/día; Nano Banana 2.1 y Nano Banana 2 Lite comparten un límite combinado de hasta 1.000 imágenes/día.
- **El contenido multimedia generado por Flow Agent sí usa créditos de Flow.** Por tanto, para este canal no se debe pedir al Agent que genere imágenes por lotes si el objetivo es ahorrar créditos. Usa Agent para organizar, crear el storyboard o mejorar prompts, y genera las imágenes desde el modo estándar Image.
- Las cuotas son máximos, no garantía de disponibilidad continua; pueden aplicarse límites temporales. Comprueba el modelo y el saldo/cuota visible en Flow.

Fuentes oficiales:
- https://support.google.com/flow/answer/16729550
- https://support.google.com/flow/answer/17093911

## Proceso semiautomático

### 1. Preparación automática en el workflow

1. Ejecuta **Generar vídeo del canal** con el tema y el modo visual que corresponda.
2. Cierra primero la investigación, el guion, la narración y los subtítulos.
3. Usa el storyboard del episodio para seleccionar únicamente los cambios visuales importantes. No generar una imagen por frase ni por cada segundo.
4. Prepara un prompt por imagen con el ID de escena, capítulo, narración asociada, acción del personaje, escenario y composición. Mantén una imagen de referencia fija del Stickman en cada prompt.

### 2. Generación en Flow sin gastar el paquete mensual de créditos

1. Abre el proyecto de episodio en Google Flow.
2. En el prompt box estándar, selecciona **Image** (no Video ni Agent-generated media).
3. Elige Nano Banana 2.1 o Nano Banana 2 Lite para imágenes de escenas. Usa Nano Banana Pro solo para imágenes clave que necesiten más detalle.
4. Configura 16:9 horizontal y **1 salida por prompt** para controlar la cuota diaria y evitar variaciones innecesarias.
5. Adjunta la imagen de referencia del Stickman y cualquier referencia de objeto/escenario.
6. Pega el prompt de la escena y genera la imagen.
7. Revisa antes de continuar. Si falla el diseño, intenta como máximo una corrección de prompt; si sigue fallando, cambia la escena por un gráfico, documento o recurso editorial.
8. Descarga las imágenes aprobadas como PNG, JPG o WebP.

Google Flow permite generar imágenes con el prompt estándar y añadir ingredientes visuales. También permite generar varias variaciones, pero este workflow usa una salida por defecto para limitar desperdicio.

### 3. Guía de cantidad por episodio

Para un documental de 14–17 minutos:
- Objetivo inicial: **25–40 imágenes** (no una imagen por cada línea del guion).
- Reutilizar imágenes aprobadas para volver a encuadrar, hacer zoom/pan, parallax o recortes editoriales.
- Reservar imágenes nuevas para cambios de capítulo, objetos clave, revelaciones, documentos y escenarios distintos.
- Si el vídeo necesita más variedad, añadir gráficos, mapas, titulares o documentos verificados en edición en lugar de generar decenas de imágenes nuevas.

Esta cantidad es una recomendación editorial, no una cuota de Flow.

## Biblia visual del Stickman

Adjuntar la imagen de referencia aprobada. Mantener:
- cabeza blanca grande y redonda con borde negro grueso;
- ojos ovalados negros y boca simple;
- cuello pequeño y extremidades negras;
- camiseta azul sencilla como atuendo base;
- proporciones, grosor de línea y rasgos constantes;
- cartoon 2D, escenarios dibujados a juego, sombras suaves y paleta editorial coherente.

No convertirlo en un stickman de líneas finas, 3D, fotorealista ni cambiar la forma de la cabeza o las proporciones. Puede cambiar de pose, expresión y accesorio si la escena lo requiere.

## Prompt maestro para imágenes

Usa este bloque como base y completa los campos de escena:

```text
Create one 16:9 horizontal 2D cartoon illustration for a financial documentary.

Use the attached reference image as the exact recurring main character:
large white round head, thick black outline, simple black oval eyes,
small curved mouth, short neck, black arms and legs, simple blue T-shirt.
Preserve the same head shape, face, body proportions, line thickness and
character design. Do not redesign the character.

Scene ID: [SCENE_ID]
Chapter: [CHAPTER]
Narration context: [ONE SENTENCE]
Visible action: [ONE CLEAR ACTION]
Environment and props: [SCENE DETAILS]
Composition: [SHOT SIZE, CAMERA ANGLE, FOREGROUND/BACKGROUND]
Lighting and mood: [MOOD]
Visual emphasis: [OBJECT OR METAPHOR]

Draw the character and environment in the same clean 2D cartoon style.
Use clear silhouettes, bold outlines, simple readable shapes, soft shadows,
and the established channel palette. Leave clean negative space for labels
that will be added in editing.

No text, letters, captions, subtitles, numbers, logos, watermarks,
photorealism, 3D rendering, extra limbs, distorted hands, or changes
to the recurring character.
```

## Organización de imágenes

Descarga y nombra con número de escena para mantener el orden:

```
assets/flow/current/
├── 001_hook.png
├── 002_product.png
├── 003_company_structure.png
├── 004_factory.png
└── ...
```

Antes de subir al repositorio, revisa que no haya información privada. Si el repositorio es público, los recursos subidos también serán públicos.

## Montaje en GitHub

1. Sube las imágenes aprobadas a `assets/flow/current/`.
2. Ejecuta **Generar vídeo del canal** y selecciona `flow_images` en `visual_mode`.
3. El pipeline reemplaza el stock por la secuencia de imágenes, aplica movimiento de cámara, conserva la narración y vuelve a aplicar los subtítulos.
4. Revisa el artefacto final: el renderer distribuye la duración entre las imágenes, por lo que la secuencia debe seguir el orden del storyboard.

## Qué es y qué no es automático

Automático en el repositorio:
- estructurar la producción y el storyboard;
- preparar prompts por escena a partir de la planificación;
- montar imágenes descargadas con narración y subtítulos;
- validar el vídeo generado.

Manual en Google Flow:
- seleccionar el modelo y pegar los prompts en el prompt box estándar;
- adjuntar ingredientes/referencias;
- generar, revisar y descargar las imágenes.

No se automatiza el navegador de Flow ni se llama a una API de Flow desde GitHub Actions. No se debe declarar que GitHub genera imágenes dentro de Flow sin una integración oficial y comprobada.

## Paquete de prompts automatizado

El workflow de GitHub convierte automáticamente el storyboard generado desde los subtítulos en un paquete descargable de prompts: `PROMPTS_FLOW.md`, `scene_manifest.csv` y un TXT por escena. Consulta [docs/flow_image_prompt_automation.md](flow_image_prompt_automation.md). El artefacto se guarda 14 días. Esto automatiza planificación y preparación, no la generación dentro de Flow.
