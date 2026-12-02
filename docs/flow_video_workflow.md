## Presupuesto de créditos (obligatorio)

Antes de generar clips, sigue [docs/flow_credit_budget.md](flow_credit_budget.md) y ejecuta el preflight [scripts/flow_credit_budget.py](../scripts/flow_credit_budget.py). Presupuesto por defecto: 100 créditos por episodio, con un máximo planificado de 8 clips aprobados + 2 reemplazos en Veo 3.1 Lite (8 s, 720p, 10 créditos por generación para usuarios no-Ultra). Flow se reserva para los planos más importantes; las demás escenas se animan con imágenes, gráficos, mapas, documentos y movimiento de cámara. No regenerar más allá de la reserva. El preflight estima, no controla la interfaz de Flow; comprueba el coste visible antes de pulsar Generate.

# Workflow de vídeo con Google Flow — Stickman financiero

## Objetivo

Crear documentales financieros de 14–17 minutos con el Stickman recurrente aprobado por el usuario. Google Flow se usa para generar clips animados; la investigación, la narración, los gráficos, los rótulos y el montaje se mantienen separados para poder comprobarlos y editarlos.

**Límite técnico:** este procedimiento es semiautomático. Google AI Pro no habilita por sí solo una API de Google Flow para GitHub Actions. Flow se opera desde su interfaz; GitHub conserva el guion, el paquete de escenas, los recursos y los controles de calidad. No afirmar que GitHub genera/exporta clips de Flow automáticamente.

## 0. Modo de prueba y modo de producción

- **Prueba visual:** crear manualmente un clip de 6–10 segundos en Flow con un único movimiento. No ejecutar el workflow de documental largo para probar el estilo.
- **Producción:** documental de 14–17 minutos, dividido en capítulos y clips cortos. La duración exacta de cada clip depende de los controles disponibles en el modelo elegido.
- La prueba de estilo no consume el tema del historial ni publica nada.

## 1. Investigación antes del guion

Crear un dossier antes de escribir la narración. Cada afirmación central debe tener:
- afirmación exacta;
- fuente primaria o documento original, URL y fecha;
- segmento, país/región y periodo cuando se trate de cifras;
- método de cálculo y unidad;
- estado: confirmado, estimación atribuida, disputado o no verificado;
- cómo se mostrará visualmente.

Prioridad: informes anuales y presentaciones a inversores, registros corporativos, SEC/EDGAR, autoridades de competencia, documentos judiciales, patentes y estudios sectoriales con metodología identificable. La prensa puede servir como pista, pero los datos principales deben rastrearse a la fuente original.

Si no se demuestra una afirmación, reescribirla o eliminarla. No presentar marcas bajo una matriz como si necesariamente compartieran fabricante o fábrica física. No convertir una estimación en un dato confirmado.

## 2. Arquitectura narrativa

El guion se adapta al tema y selecciona uno o combina varios de estos arranques:

- **A — Pregunta/paradoja:** algo cotidiano parece contradictorio; el vídeo descubre el mecanismo.
- **B — Compra cotidiana y quién gana:** empezar por el producto, el precio y el recorrido del dinero.
- **C — Cifra o marca conocida:** empezar con una cifra o empresa llamativa, solo si está verificada.

Los primeros segundos deben incluir una pregunta concreta, una consecuencia o una contradicción y una promesa de explicación. No usar una cifra sensacionalista sin evidencia.

Formato objetivo:
- 2.300–2.500 palabras como referencia, revisando la velocidad real de narración;
- 14–17 minutos;
- capítulos claros con tarjeta de título y timestamp;
- cierre que responda a la pregunta inicial y explique qué se sabe y qué queda incierto.

Estructura sugerida:
1. Hook y promesa.
2. El producto/empresa que el espectador conoce.
3. Quién posee qué: matriz, marcas, proveedores.
4. Cómo funciona el negocio: fabricación, distribución, patentes o intermediarios.
5. Datos y pruebas visuales.
6. Competencia, regulación y límites de la afirmación.
7. Impacto en consumidor/mercado.
8. Conclusión y fuentes clave.

## 3. Biblia visual: personaje y escenarios

### Personaje recurrente

Usar la imagen de referencia aprobada como ingrediente visual principal en Flow:
- cabeza blanca grande y redonda, borde negro grueso;
- ojos ovalados negros, boca simple y expresiva;
- cuello pequeño, extremidades negras;
- camiseta azul sencilla como atuendo base;
- proporciones, grosor de línea y rasgos faciales constantes.

Puede cambiar de expresión y pose, y usar accesorios/ropa contextual, pero no rediseñar la cabeza, los ojos, las extremidades o las proporciones. Crear una hoja de referencia con vista frontal, 3/4, perfil y poses útiles (señalar, caminar, sostener objeto, sorpresa, duda, explicar).

### Dirección artística

- Ilustración cartoon 2D; líneas limpias y contornos gruesos.
- Fondos dibujados en el mismo lenguaje que el personaje.
- Sombras suaves, iluminación cinematográfica y profundidad sencilla.
- Paleta editorial carbón, blanco, azul del personaje y acentos dorados/rojos.
- Movimiento pequeño pero visible: caminar, girar, señalar, levantar objetos, gestos y reacción.
- Evitar: fotorealismo, 3D, mezcla de personaje plano con fondo fotográfico, personaje genérico de líneas finas, cambios de diseño, texto generado dentro de la imagen, cifras falsas y logos innecesarios.

## 4. Storyboard y paquete de escenas

Convertir el guion en una tabla de escenas. Cada escena debe contener:
- ID y capítulo;
- tiempo aproximado de entrada/salida;
- fragmento de narración;
- intención visual;
- acción única del personaje;
- objeto/escenario;
- movimiento de cámara;
- ingrediente(s) que se adjuntan;
- texto/gráfico que se añadirá en edición;
- estado de datos y fuente, si aparece una cifra.

Una escena = una acción principal. No pedir a Flow que dibuje subtítulos, porcentajes, gráficos exactos, tablas o párrafos. Se añadirán en edición.

Para evitar una presentación estática, alternar:
- planos medios del personaje;
- planos de objetos (gafas, etiqueta, caja, máquina);
- escenarios amplios (fábrica, almacén, tienda);
- metáforas visuales (cadena de propiedad, flujo de dinero);
- gráficos editoriales en postproducción.

## 5. Google Flow: generación de clips

1. Crear un proyecto por episodio.
2. Añadir la referencia aprobada del personaje y los ingredientes de escenario/objeto pertinentes.
3. Seleccionar Video y un modelo que admita las referencias necesarias. Para continuidad con ingredientes/fotogramas y clips de hasta 15 s con Google AI Pro, la opción recomendada actualmente es Omni Flash 1.2. Veo 3.1 Lite es una alternativa de coste menor, pero la referencia Ingredients to Video está limitada a clips de 8 s. Comprueba los controles y créditos visibles en Flow antes de cada lote: las funciones pueden variar por región y plan.
4. Para cada clip, describir con precisión sujeto, acción, escenario, cámara, iluminación y estilo. Evitar instrucciones contradictorias.
5. Generar primero el clip de apertura y revisar cara, ropa, manos, estilo y movimiento.
6. Si el clip es correcto, guardar un fotograma final limpio y usarlo como referencia/primer fotograma del siguiente clip. Repetir para mantener continuidad.
7. Si la escena cambia de ubicación, conservar la referencia del personaje y crear un fotograma inicial nuevo del entorno; no forzar continuidad de fondo cuando la narración pide un corte.
8. Guardar cada clip y prompt con nombre ordenado: `C01_Hook`, `C02_Producto`, `C03_Propiedad`, etc. Flow permite guardar fotogramas de un clip para usarlos como ingredientes o frames de generaciones posteriores; Scenebuilder también permite ordenar, recortar y descargar una secuencia.

**Regla de continuidad:** el fotograma final es una guía, no garantía. Revisar cada clip y regenerar si cambia el personaje, aparecen deformaciones, texto ilegible o movimientos incoherentes.

## 6. Prompt base de clip

Usar la plantilla de `prompts/flow_scene_prompt_template.md`. El prompt debe describir solo lo que se verá en ese clip, no repetir todo el guion. Mantener el personaje como ingrediente y describir una acción sencilla.

## 7. Narración, montaje y gráficos

1. Cerrar el guion y el dossier antes de grabar la voz.
2. Generar la narración completa en español de España con un proveedor cuya licencia comercial para YouTube esté confirmada. La licencia de Edge TTS usada en el pipeline actual no está confirmada; no marcar monetización como validada.
3. Montar clips en orden en CapCut o editor equivalente; recortar silencios y repeticiones.
4. Ajustar los cortes visuales a la narración. Si una escena queda corta, usar un segundo plano, detalle o movimiento editorial, no alargar artificialmente una imagen sin propósito.
5. Añadir tarjetas de capítulo y timestamps.
6. Añadir gráficos animados en edición: precio frente a coste, árbol de propiedad, mapa de cadena de suministro, concentración de mercado o flujo de dinero. Cada cifra debe estar enlazada a una fuente del dossier.
7. Añadir palabras clave y rótulos en edición, sincronizados y legibles. Nunca confiar en texto generado por imagen/video.
8. Música y efectos: música de fondo sutil solo con licencia comercial documentada; SFX ocasionales (caja registradora, pasos, maquinaria, papel, transición) sin tapar la voz. En el montaje GitHub, coloca una pista licenciada como `music.mp3` (mezcla por defecto al 10%) y programa efectos en `sfx.csv` con sus tiempos y volumen. Si no añades archivos, el montaje sale sin música ni SFX.
9. Mantener movimiento: paneos, zooms lentos, parallax, animación de elementos y gestos. Evitar una sucesión de imágenes inmóviles.

## 8. Control de calidad antes de exportar

### Editorial
- [ ] La pregunta del hook se responde.
- [ ] Cada capítulo aporta información nueva.
- [ ] Datos centrales tienen fuente y contexto.
- [ ] Hechos, estimaciones e incertidumbres están diferenciados.
- [ ] No se confunde matriz, marca, proveedor y fábrica.
- [ ] No se insinúa ilegalidad sin evidencia.

### Visual
- [ ] El Stickman mantiene el diseño aprobado.
- [ ] El escenario coincide con el estilo 2D.
- [ ] Cada clip tiene una acción comprensible.
- [ ] No hay texto generado defectuoso, logos falsos ni cifras inventadas.
- [ ] Los fotogramas de continuidad no causan saltos de personaje.
- [ ] Los gráficos coinciden con el dossier.

### Técnico y derechos
- [ ] Voz sincronizada y mezcla clara.
- [ ] Subtítulos revisados manualmente.
- [ ] Música/SFX con licencia documentada o sin música.
- [ ] MP4, resolución, duración y audio comprobados.
- [ ] Revisar derechos de cada recurso y autorización comercial de voz antes de publicar.

## 9. Estado de integración

El workflow de producción es semiautomático: Flow se opera manualmente, pero GitHub ya tiene una acción separada para montar los clips descargados, la narración, subtítulos opcionales, música licenciada opcional y SFX con marcas de tiempo. No automatiza el navegador ni genera clips dentro de Flow. La generación de clips sigue siendo manual; el montaje no publica en YouTube.
