# Política de presupuesto de Google Flow (créditos)

## Objetivo
Producir varios documentales al mes, manteniendo el estilo del Stickman aprobado, sin gastar una parte desproporcionada del saldo en un único vídeo.

## Presupuesto por defecto
- Presupuesto objetivo por episodio: **100 créditos**.
- Presupuesto mensual de planificación: **1.000 créditos** de la asignación mensual de Google AI Pro.
- No se cuentan los créditos diarios como presupuesto garantizado; se consideran un extra y se revisan en el saldo real.
- Objetivo orientativo: hasta **10 episodios al mes** si cada uno se mantiene en 100 créditos y el saldo mensual disponible lo permite. La cifra real depende de los créditos restantes, generaciones múltiples por solicitud y otros usos de la cuenta.
- La generación de clips no empieza hasta que el creador revisa la estimación y el coste mostrado en Flow.

## Plan de producción recomendado por episodio
Preset económico:
- 8 clips aprobados de **Veo 3.1 Lite**, 8 segundos, 720p: 80 créditos.
- Reserva máxima de 2 generaciones de reemplazo: 20 créditos.
- Total máximo planificado: **100 créditos**.

Esto da alrededor de 64 segundos de vídeo generado para un documental de 14–17 minutos. Flow se reserva para momentos de alto impacto; el resto se construye con ilustraciones del personaje, fotografías con licencia, gráficos, mapas, documentos, zoom/pan, parallax y animación local.

## Reglas anti-derroche
1. Preparar guion, narración y storyboard completos antes de abrir Flow.
2. Marcar solo las escenas imprescindibles para generación de vídeo; por defecto, no más de 8 clips aprobados por episodio.
3. Generar en Veo 3.1 Lite para escenas de 4/6/8 segundos a 720p, si el coste visible sigue siendo 10 créditos por generación para el plan no-Ultra.
4. No generar 2 resultados por prompt si Flow muestra que eso duplica el consumo, salvo que se haya incluido en el presupuesto.
5. Máximo 2 regeneraciones/reemplazos por episodio dentro de la reserva. Si se agotan, sustituir la escena con una imagen animada o reescribir el plano; no seguir probando prompts.
6. No usar Omni Flash 1.2 a 720p para escenas rutinarias: 8 segundos cuestan 24 créditos. Reservarlo para tomas muy específicas; el modo 360p cuesta menos, pero puede no servir para el acabado final.
7. No extender ni editar clips repetidamente sin comprobar el coste: las extensiones y ediciones pueden consumir créditos.
8. No hacer upscale de rutina si no aporta mejora perceptible. Revisar el coste de la opción en Flow antes de aceptarla.
9. Registrar el saldo antes y después de cada sesión. Detenerse cuando se alcance el presupuesto del episodio o cuando el saldo mensual reservado para otros vídeos esté comprometido.

## Modelo y coste de referencia (verificar siempre en la UI)
Según la tabla oficial consultada el 2 de diciembre de 2026:
- Veo 3.1 Lite: 4, 6 u 8 s a 720p; 10 créditos por generación para usuarios que no son Ultra.
- Omni Flash 1.2: hasta 10 s, 1 crédito/s a 360p o 3 créditos/s a 720p. Entre 11 y 15 s, cada segundo extra cuesta 2 créditos a 360p o 6 a 720p.
- Google Flow advierte que el coste es por generación y una solicitud puede producir varias generaciones.

Los precios, modelos, planes y créditos pueden cambiar. El coste mostrado en la interfaz de Flow tiene prioridad sobre esta guía.

## Preflight
Ejemplo de plan CSV:
```csv
clip_id,model,duration_seconds,resolution,generations
01_hook,veo31_lite,8,720p,1
02_factory,veo31_lite,8,720p,1
03_brand_reveal,veo31_lite,8,720p,1
04_money_flow,veo31_lite,8,720p,1
05_product_closeup,veo31_lite,8,720p,1
06_store,veo31_lite,8,720p,1
07_worker,veo31_lite,8,720p,1
08_final_reveal,veo31_lite,8,720p,1
09_retry_reserve,veo31_lite,8,720p,1
10_retry_reserve,veo31_lite,8,720p,1
```

Ejecuta antes de generar:
```bash
python scripts/flow_credit_budget.py --plan docs/examples/flow_budget_plan.csv --episode-budget 100 --monthly-budget 1000 --report output/flow-budget.json
```

El planificador no accede a Flow ni puede impedir físicamente que pulses Generate en su interfaz. Es una barrera de planificación: respeta el presupuesto manual y no generes si el preflight falla.
