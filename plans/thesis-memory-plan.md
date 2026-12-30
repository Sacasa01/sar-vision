# Plan maestro de la memoria final (Assessment 2: Final Dissertation)

Este documento define la arquitectura completa, los contenidos capítulo por capítulo, las plantillas de apéndices y el calendario de redacción para la memoria final de `SAR-VISION` (**Assessment 2**, **85%** de la nota del módulo `U19964` / plantilla `U10838`). Está diseñado para alcanzar la banda **First Class (70% a 100%)** cumpliendo cada requisito formal de Canterbury Christ Church University (CCCU) y las cinco condiciones fijadas por Victor Deutsch el `16/10/2026`.

## 1. Datos clave de entrega y estrategia para First Class

La entrega oficial cierra el **miércoles 05/05/2027 a las 14:00 hora UK (15:00 hora peninsular española)** en **Blackboard (Turnitin)**. Aunque el diagrama de Gantt interno contemplaba margen hasta el `14/05/2027`, la fecha vinculante es siempre la de Blackboard. En CCCU, entregar hasta 2 días laborables tarde aplica un recorte fijo del **10%** sobre la nota disponible; superar esos 2 días laborables supone un **0 automático** (*non-submission*).

La extensión objetivo del cuerpo principal (desde `Chapter 1` hasta `Chapter 7`, excluyendo portada, índices, referencias y apéndices) se sitúa entre **8.500 y 10.000 palabras** (equivalente oficial de 8.500 palabras en el *Module Handbook*). Todo el documento se redacta en **inglés británico académico** (`colour`, `optimisation`, `analyse`, `artefact`, `programme`, `licence` como sustantivo).

### Mapeo exacto de la rúbrica oficial (`U10838-IS40`)

Muchos estudiantes pierden puntos en CCCU por colocar buen trabajo en el capítulo equivocado. La plantilla `U10838` penaliza de forma explícita si la gestión del proyecto no está en `Appendix D` o si se alteran los títulos de los apéndices fijos. Esta tabla muestra dónde se gana cada porcentaje de la nota:

| Bloque y criterio de evaluación | Peso | Dónde lo busca el tribunal | Qué exige para puntuar entre 70% y 100% (First Class) |
| :--- | :---: | :--- | :--- |
| **Part A: Development** | **15%** | | |
| 1. Developing a Work Plan | 5% | **Exclusivamente en `Appendix D`** *(ningún otro capítulo suma puntos aquí)* | Plan base (`Baseline v1.0`) con WBS de 400h y tareas de máximo 20h, diagrama Gantt, camino crítico (CPM), matriz de riesgos RAG (`R1` a `R6`) y comparativa honesta entre planificación inicial y progreso real (`v2.0`) explicando cómo se resolvieron las desviaciones. |
| 2. Working Independently | 5% | **`Appendix E`**, **`Appendix C`** e historial del repositorio GitHub | Actas completas de todas las tutorías con Victor Deutsch (preparadas con agenda previa y cierre de acciones), autonomía resolviendo bloqueos técnicos y trazabilidad continua de commits. |
| 3. Initiative and Imagination in Scope | 5% | **`Chapter 4`**, **`Chapter 5`** y **`Chapter 6`** + artefacto en GitHub | Propuesta tripartita original frente a papers previos de `HERIDAL` (`YOLOv11 + SAHI` + ponderación cromática no destructiva `HSV/Lab` + mando offline con mapa GPS), estudio de ablación en `FP16/ONNX` y prueba comparativa opcional con embeddings `CLIP/SigLIP`. |
| **Part B: Report** | **85%** | | |
| 4. Introduction | 10% | **`Chapter 1`** | Planteamiento directo del problema operativo en rescate de montaña (15 a 40 px a 40-100 m), alcance acotado, subapartado obligatorio llamado literalmente `Aims and Objectives`, preguntas `RQ1` a `RQ4`, hipótesis medible y resumen real de lo intentado frente a lo conseguido. |
| 5. Literature Review | 20% | **`Chapter 2`** | Síntesis crítica agrupada por temas (*from listing to linking*), combinando papers revisados por pares, datasets aéreos (`HERIDAL`, `VisDrone`, `SeaDronesSee`), herramientas reales (`Loc8`, `DroneFinder`, repositorios open-source) y marco regulatorio, cerrada con una tabla comparativa que justifica los requisitos de `SAR-VISION`. |
| 6. Main Chapters | 35% | **`Chapter 3`**, **`Chapter 4`**, **`Chapter 5`** y **`Chapter 6`** | Cobertura rigurosa de ética CCCU, GDPR, licencias (ojo a AGPL-3.0 de Ultralytics) y normativa AESA/EASA; justificación de cada decisión arquitectónica con sus pros y contras; implementación limpia sin volcar archivos enteros de código; protocolo experimental sin fuga de datos, curva dual `Victim Recall vs False Positive Rate` y discusión a tres bandas sin meter bibliografía nueva. |
| 7. Conclusions | 8% | **`Chapter 7`** | Síntesis firme sin ideas nuevas, auditoría objetivo por objetivo comparando resultados contra el *Research Proposal* del `14/10/2026` (qué se cumplió y qué no), lecciones aprendidas, recomendaciones operativas para equipos de rescate y líneas futuras concretas. |
| 8. References | 7% | **Citas en texto + sección `References`** | Formato **Harvard** impecable (guía *Cite Them Right 13th Edn*), fuentes académicas sólidas (IEEE, ACM, CVPR, Springer, MDPI Sensors, arXiv), atribución de todas las figuras/software/datasets de terceros y referencia adecuada al uso de GenAI si aplica. |
| 9. Presentation, Organisation and Style | 5% | **Todo el documento** | Respeto estricto a la plantilla `U10838`, inglés académico fluido, figuras (`Figure X.Y`) y tablas (`Table X.Y`) numeradas por capítulo con unidades legibles, índices automáticos exactos y paginación independiente (`A1`, `B1`, `C1`, `D1`, `E1`) en los apéndices. |

### Las 5 condiciones del comité integradas en el hilo conductor

El `16/10/2026` Victor aprobó la propuesta con cinco condiciones. El segundo corrector comprobará que las cinco están cerradas en la memoria:
1. **Ética y consentimiento informado:** documentado en `Chapter 3` y respaldado en `Appendix F` con las plantillas aprobadas (sin incluir nunca datos personales reales ni firmas de voluntarios).
2. **Normativa aérea AESA / EASA:** detallada en `Chapter 3` (Categoría Abierta A1/A3, registro de operador, consulta ENAIRE Drones) y conectada en `Chapter 4` y `Appendix D` con el plan de contingencia `R2` (uso exclusivo de datasets públicos si la meteorología o el espacio aéreo impiden volar).
3. **Novedad frente a trabajos previos en `HERIDAL`:** demostrada en la matriz comparativa de `Chapter 2` y validada empíricamente en `Chapter 6`.
4. **Protocolo experimental limpio y métrica dual del color:** partición congelada `train / val / test` explicada en `Chapter 4`, y evaluación simultánea de reducción de *False Positive Rate (FPR)* frente a retención de *Victim Recall* en `Chapter 6`.
5. **Gestión formal de riesgos y proyecto:** desarrollada al completo en `Appendix D`.

## 2. Preliminares obligatorios de la plantilla `U10838`

Antes de `Chapter 1`, la plantilla oficial exige una secuencia fija de páginas preliminares. Cada bloque va en su **propia página independiente** (usar saltos de página limpios en Word).

### 2.1. Portada oficial y declaración legal firmada (Página 1)

Usar directamente el archivo oficial `U10838-Individual_Study_40_Template.docx` sustituyendo únicamente los marcadores entre `<...>`:
- Cabecera superior derecha: `FAO Victor Deutsch`
- Escuela y titulación: `School of Engineering, Technology and Design` / `BSc (Hons.) Computer Science`
- Año académico: `2026-2027`
- Subtítulo fijo: `Individual Study (IS 40)`
- Título exacto: `Title: SAR-VISION: An Open-Source Computer Vision Framework for Small-Target Person Detection in Aerial Search and Rescue Operations`
- Autor: `Author: Santiago Castro Salt`
- Supervisor: `Supervisor: Victor Deutsch`
- Correo universitario: `E-mail: SC1872@canterbury.ac.uk` (o `santiagocs@msmk.university`, manteniendo el mismo en toda la entrega)
- Declaración legal: conservar **intactos** los tres párrafos legales de la plantilla (incluidos los dos párrafos en rojo sobre cesión de copias tras la evaluación y no devolución del ejemplar). Atención especial a la primera frase: *"containing no personal data as defined in the Data Protection Act (1998)"*. Esto prohíbe meter en la memoria nombres, caras reconocibles sin permiso explícito de publicación o hojas de consentimiento firmadas por voluntarios.
- Firma y fecha: `Signed: Santiago Castro Salt` (firma manuscrita digitalizada o tipográfica limpia) y `Date of Submission: 05/05/2027`.

### 2.2. Declaración obligatoria de Inteligencia Artificial Generativa (AIAS Level 2)

El *Module Handbook 2026/27* fija el **Nivel 2 de la escala AIAS** para Assessment 2 y obliga a insertar una declaración al comienzo del trabajo. Omitirla se tramita como falta de integridad académica. Colocarla justo después de la portada (o al pie de la página de declaraciones si se quiere mantener la estructura limpia) con la fórmula literal del Handbook:

> **Generative AI Declaration (AIAS Level 2)**
> I acknowledge the use of outputs from [indicar herramientas exactas usadas, por ejemplo: Google Gemini / GitHub Copilot / Grammarly] in the learning, preparation, planning or proofreading of this work. [AIAS Level 2]

Reglas prácticas para cumplir AIAS Level 2 sin problemas en Turnitin:
- La redacción final de cada párrafo de la memoria debe ser tuya. Puedes apoyarte en IA para planificar esquemas, revisar gramática inglesa, depurar errores o contrastar ideas, nunca para pegar capítulos generados en bruto.
- Si en algún punto del cuerpo utilizas una salida específica de una herramienta GenAI, debes citarla en el texto y en la sección `References` siguiendo **Cite Them Right (13th Edn)**, formato Harvard para comunicaciones/herramientas de IA: `OpenAI (2026) ChatGPT (20 December version) [Large language model]. Available at: https://chatgpt.com (Accessed: 20 December 2026).` (adaptado al modelo real utilizado).

### 2.3. Abstract (Página propia, máximo 300 palabras, interlineado sencillo)

El `Abstract` es lo primero que leen los dos evaluadores. La plantilla impone tres reglas duras: **obligatorio**, **máximo 300 palabras** (lo ideal es clavar entre 250 y 285 palabras) e **interlineado sencillo** (*single-spaced*) en su propia página. No lleva citas bibliográficas, ni ecuaciones, ni acrónimos sin definir la primera vez.

Estructura recomendada en cuatro movimientos directos:
1. **Problema operativo (2 frases):** En misiones aéreas de búsqueda y rescate en montaña a 40-100 metros de altura, una persona ocupa entre 15 y 40 píxeles. Los detectores estándar redimensionan el fotograma completo perdiendo esos objetivos diminutos, mientras que los operadores sufren fatiga visual y las herramientas comerciales cerradas quedan fuera del presupuesto de unidades voluntarias o municipales.
2. **Método propuesto (2 a 3 frases):** Este estudio presenta `SAR-VISION`, un framework open-source y 100% offline para portátiles con GPU que integra inferencia troceada mediante *Slicing Aided Hyper Inference* (`SAHI`) con `YOLOv11`, un módulo de ponderación cromática ajustable en espacios `HSV` y `CIE Lab`, cuantización `FP16/ONNX` y un panel local de mando (`Streamlit` y `Leaflet`) que geolocaliza detecciones a partir de metadatos GPS/EXIF del dron.
3. **Resultados cuantitativos reales (2 a 3 frases):** Evaluado sobre una partición estricta sin fuga de datos del dataset público `HERIDAL` (y metraje de validación), `YOLOv11 + SAHI` eleva el *recall* sobre objetivos pequeños de `[X]%` a `[Y]%` (`mAP@50` de `[A]` a `[B]`) respecto a la inferencia a fotograma completo. La etapa cromática reduce los falsos positivos del terreno en un `[Z]%` conservando un `[W]%` de sensibilidad sobre víctimas, mientras que la exportación a `FP16/ONNX` alcanza `[F]` FPS con `[M]` GB de VRAM.
4. **Conclusión práctica (1 frase):** Los resultados demuestran que la asistencia visual abierta y sin dependencia de nube ofrece una alternativa viable de cribado (*human-in-the-loop*) para acelerar la localización de desaparecidos con drones comerciales convencionales.

### 2.4. Acknowledgements (Página propia, obligatorio)

La plantilla `U10838` exige esta página siempre. Debes agradecer la supervisión académica de Victor Deutsch y, si hubo voluntarios en pruebas de campo (sin dar datos personales sensibles si prefieres mantener anonimato: *"the volunteers who participated in the controlled aerial field trials"*) o asesoramiento informal de algún miembro de Protección Civil/rescate, mencionarlo aquí. Si no se recibió ninguna ayuda externa, la plantilla obliga a escribir explícitamente una frase declarando que no se recibió ayuda de terceros.

### 2.5. Contents, List of Figures y List of Tables (Páginas propias)

- **Contents:** Tabla de contenidos automática de Word en su propia página. Debe incluir todos los capítulos numerados, `References` y **todos los apéndices (`Appendix A` a `Appendix G`) con su numeración de página propia (`A1`, `B1`, etc.)**.
- **List of Figures:** Página propia con número, título descriptivo y página de cada figura. Numeración por capítulo: `Figure 1.1`, `Figure 2.1`, `Figure 4.1`, `Figure 6.1`. Según la nota 2 de la plantilla, cualquier elemento visual (diagramas de arquitectura, gráficas de barras, curvas Recall vs FPR, capturas del dashboard, recortes comparativos de `HERIDAL`) se denomina `Figure`.
- **List of Tables:** Página propia con número, título y página de cada tabla (`Table 1.1`, `Table 2.1`, `Table 6.1`).

## 3. Guía exhaustiva capítulo por capítulo (Chapters 1 a 7)

El reparto de palabras propuesto suma **9.250 palabras**, dejando un colchón cómodo dentro del rango óptimo de un proyecto técnico de 40 créditos en CCCU:

| Capítulo | Título en inglés (en la memoria) | Palabras objetivo | Peso directo en rúbrica |
| :--- | :--- | :---: | :---: |
| **Chapter 1** | `1. Introduction` | ~950 | 10% (`Introduction`) |
| **Chapter 2** | `2. Literature Review` | ~2.100 | 20% (`Literature Review`) |
| **Chapter 3** | `3. Legal, Ethical, Social and Professional Considerations` | ~1.050 | Parte del 35% (`Main Chapters`) |
| **Chapter 4** | `4. Methodology and System Architecture` | ~1.550 | Parte del 35% (`Main Chapters`) |
| **Chapter 5** | `5. Implementation` | ~1.350 | Parte del 35% (`Main Chapters`) |
| **Chapter 6** | `6. Experimental Results, Evaluation and Discussion` | ~1.500 | Parte del 35% (`Main Chapters`) |
| **Chapter 7** | `7. Conclusion and Future Work` | ~750 | 8% (`Conclusions`) |
| **Total cuerpo** | | **~9.250 palabras** | *(+ 15% Part A en Appendices + 12% Refs/Style)* |

### El hilo conductor (*Golden Thread*)

En el taller de *Literature Review* de CCCU recalcaron que los examinadores buscan una línea recta desde el capítulo 2 hasta el 7: cada limitación detectada en `Chapter 2` se convierte en un requisito de diseño en `Chapter 4`, se construye en `Chapter 5`, se somete a prueba cuantitativa en `Chapter 6` y se contrasta de vuelta con los autores originales en la sección `Discussion` de `Chapter 6`. Si hablas de un tema en `Chapter 2` (por ejemplo, redes térmicas militares) y no vuelve a influir en tu diseño ni en tu discusión, recórtalo a tres líneas de contexto.

### Chapter 1: Introduction (~950 palabras)

Este capítulo debe poder leerse de forma autónoma y dejar claro en cinco minutos qué problema real atacas, qué preguntas vas a responder con datos y hasta dónde llega tu trabajo.

Subapartados obligatorios y contenido exacto:
- **`1.1 Operational Background and Problem Context` (~300 palabras):** Explicar la ventana crítica de supervivencia de 24 a 48 horas en desapariciones de montaña (hipotermia, deshidratación, traumatismos). Describir cómo operan unidades como el GREIM de la Guardia Civil, bomberos o agrupaciones de Protección Civil con drones comerciales (serie DJI Mavic/Air/Mini). Introducir el cuello de botella físico y computacional: a altitudes seguras de barrido (40 a 100 m), una persona proyecta entre **15 y 40 píxeles** sobre un fotograma 4K (`3840 x 2160`). Cuando una red neuronal convencional redimensiona la imagen completa a `640 x 640`, esa persona queda reducida a 3 o 6 píxeles y se funde con las rocas o el matorral, mientras que la inspección ocular directa provoca fatiga cognitiva rápida en pantallas pequeñas de campo.
- **`1.2 Research Motivation and Gap` (~200 palabras):** Señalar la brecha práctica entre tres mundos desconectados: software comercial basado únicamente en color de píxel como `Loc8` (de pago y propenso a falsas alarmas ante objetos artificiales o follaje), plataformas institucionales cerradas como `DroneFinder` en España (ligadas a sensores térmicos duales costosos e inaccesibles para voluntarios) y estudios académicos sobre `HERIDAL` que evalúan detectores aislados en notebooks sin ofrecer una herramienta local de mando sin internet (*zero-cloud*).
- **`1.3 Aims and Objectives` (~250 palabras):** **Atención:** la plantilla `U10838` (página 2) ordena literalmente que este subapartado lleve el título exacto **`Aims and Objectives`**. Aquí debes:
  1. Enunciar el *Main Aim* en un párrafo conciso.
  2. Formular las cuatro preguntas de investigación (`RQ1` sobre detección fiable en 15-40 px, `RQ2` sobre `YOLOv11` full-frame frente a `SAHI`, `RQ3` sobre el equilibrio entre reducción de falsos positivos y retención de *recall* del filtro cromático `HSV/Lab`, y `RQ4` sobre viabilidad *offline* en portátil con GPU y extracción GPS).
  3. Formular la hipótesis central.
  4. Incluir **`Table 1.1: Project Objectives and Success Verification Measures`**, reproduciendo y afinando los 7 objetivos (`O1` a `O7`) comprometidos en el *Research Proposal* con sus métricas verificables.
- **`1.4 Summary of Achievements and Scope Boundaries` (~100 palabras):** La plantilla pide avanzar brevemente qué se intentó y qué se consiguió realmente. Dejar claro desde el minuto uno que `SAR-VISION` se ejecuta en un **portátil con GPU en el puesto de mando en tierra** (procesando tarjeta SD o flujo de vídeo local, sin requerir cómputo embarcado dentro del dron ni conexión a la nube) y actúa como herramienta de asistencia *human-in-the-loop*.
- **`1.5 Thesis Structure` (~100 palabras):** Un párrafo breve describiendo qué aporta cada capítulo del 2 al 7.

### Chapter 2: Literature Review (~2.100 palabras)

Vale un **20% de la nota**. La regla principal del taller de CCCU es pasar **de listar a enlazar (*from listing to linking*)**. Evita párrafos que empiecen uno tras otro por apellido (*"Božić-Štulić et al. (2019) did X. Akyon et al. (2022) did Y."*). Agrupa por problemas técnicos y compara a los autores entre sí.

Subapartados recomendados:
- **`2.1 Scope of the Review` (~120 palabras):** La plantilla exige que el primer párrafo indique el alcance de la revisión y mencione revisiones previas sobre visión artificial en UAVs para búsqueda y rescate. Explicar qué fuentes se cubren: literatura científica de detección de objetos pequeños, benchmarks aéreos SAR, sistemas comerciales e institucionales existentes y técnicas de inferencia eficiente en el borde (*edge*).
- **`2.2 Visual Bottlenecks in Aerial SAR: Scale, Nadir Geometry and Operator Fatigue` (~350 palabras):** Analizar la geometría de captura cenital/oblicua en montaña (pérdida de la proporción humana clásica cabeza-torso-piernas típica de datasets peatonales como COCO), oclusión parcial por copas de árboles, sombras duras y estudios sobre fatiga visual humana en monitorización de vídeo aéreo. Incluir **`Figure 2.1`**, un esquema geométrico propio que relacione altitud de vuelo, FOV de cámara 4K y tamaño en píxeles de una persona en el suelo.
- **`2.3 Deep Learning Object Detectors vs Tiled Hyper-Inference` (~450 palabras):** Analizar la evolución de detectores de una etapa (familia YOLO hasta `YOLOv8` y `YOLOv11`, mecanismos FPN/PANet y pérdida de características de alta frecuencia en las capas *stride* 8, 16 y 32 al hacer *downsampling* de fotograma completo). Contrastar frente a detectores de dos etapas (Faster R-CNN, RetinaNet) y presentar *Slicing Aided Hyper Inference* (`SAHI`, Akyon et al., 2022): cómo divide fotogramas de alta resolución en parches solapados, ejecuta inferencia por parche y recompone predicciones mediante NMS/NMM, analizando su coste cuadrático en latencia cuando crece el número de parches.
- **`2.4 Aerial SAR Datasets and Prior HERIDAL Benchmarks` (~400 palabras):** Comparar los datasets públicos disponibles (`HERIDAL`, `VisDrone`, `SeaDronesSee`, `SARD`). Justificar por qué `HERIDAL` (Božić-Štulić et al., 2019) sigue siendo el referente más realista para montaña mediterránea/europea con imágenes de alta resolución (`4000 x 3000`). Revisar críticamente qué métricas lograron trabajos previos sobre `HERIDAL` y señalar un defecto habitual en varios repositorios secundarios: particiones difusas o evaluación a nivel de parche aislado sin penalizar falsas alarmas por fotograma completo.
- **`2.5 Chromatic Anomaly Filtering and Multimodal Re-Ranking` (~300 palabras):** Revisar métodos basados en anomalías de color en SAR (espacios `RGB` frente a `HSV` y `CIE Lab`, donde la luminancia se desacopla de la cromaticidad para resistir cambios de sombra en montaña). Explicar por qué los filtros de umbral duro fallan si el desaparecido viste tonos oscuros o tierra, fundamentando teóricamente tu diseño de bonificación suave de confianza (*soft confidence weighting*). Mencionar brevemente el estado actual de descriptores visión-lenguaje (`CLIP`, `SigLIP`) y sus límites de resolución en recortes menores de `32 x 32` píxeles.
- **`2.6 Critical Comparison of Existing Commercial, Institutional and Open-Source Tools` (~330 palabras):** En informática, el software existente forma parte de la literatura. Analizar críticamente:
  - **`Loc8` (USRI):** escaneo de color a nivel de subpíxel; potente cuando se conoce el color exacto de una prenda llamativa, pero ciego a la morfología humana (genera falsos positivos con lonas, basura u hojas otoñales), con curva de aprendizaje compleja y licencia de pago.
  - **`DroneFinder` (UTE Indra, Aeromedia e ITG en España):** solución institucional avanzada que fusiona vídeo RGB, cámara térmica y detección de radiofrecuencia de móviles, pero cerrada comercialmente y dependiente de cargas de pago caras fuera del alcance de Protección Civil o grupos voluntarios.
  - **Repositorios open-source recientes:** `Accenture/AIR` (evaluado en `HERIDAL`, sin `SAHI` moderno ni mapa GPS local), `Spottie97/drone-tracking-human-detection` (`YOLOv8 + SAHI` en escritorio sin benchmark `HERIDAL` ni geolocalización en mapa), `emir-mutlu/skytrack-uav-vision` (`YOLOv11 + SAHI` orientado a HUD de seguimiento, sin módulo cromático ni exportación cartográfica SAR).
  - Insertar **`Table 2.1: Feature and Architectural Gap Matrix of Existing Aerial SAR Systems`**, comparando las herramientas anteriores frente a `SAR-VISION`.
- **`2.7 Summary and Derivation of System Requirements` (~150 palabras):** Cerrar como pide la plantilla: resumir las conclusiones de la revisión y enlazar cada vacío detectado con los requisitos concretos que gobernará `Chapter 4`.

### Chapter 3: Legal, Ethical, Social and Professional Considerations (~1.050 palabras)

La plantilla `U10838` dedica viñetas expresas a *Legal Considerations* y *Ethical Considerations*, y además cubre las condiciones 1 y 2 de Victor Deutsch y el *Learning Outcome 4* del módulo.

Subapartados recomendados:
- **`3.1 Data Protection and Privacy Legislation (UK GDPR, EU GDPR and LOPDGDD)` (~250 palabras):** Analizar el tratamiento de imágenes aéreas donde pueden aparecer personas identificables. Distinguir entre el uso del dataset público académico `HERIDAL` (publicado con fines de investigación sin datos identificativos) y la captura propia con dron en España (sujeta al RGPD europeo y la LOPDGDD española, además del marco UK GDPR / Data Protection Act 2018 exigido por CCCU). Explicar las medidas técnicas aplicadas: minimización de datos, almacenamiento cifrado en OneDrive institucional de CCCU, ausencia total de subida a servidores cloud externos (*zero-cloud by design*), exclusión de vídeos crudos de voluntarios en el repositorio público de GitHub y política de retención/borrado al cierre de la evaluación académica.
- **`3.2 Civil Aviation Regulation (EASA and Spanish AESA Open Category)` (~250 palabras):** Desarrollar el marco legal para vuelos de prueba en España bajo el Reglamento de Ejecución (UE) 2019/947 (EASA) supervisado por **AESA**: registro como operador UAS, formación de piloto en **Categoría Abierta A1/A3**, vuelo estricto en línea visual (*VLOS*), techo máximo de 120 metros AGL, distancia de seguridad a personas ajenas a la operación y núcleos urbanos, seguro de responsabilidad civil cuando aplique y verificación previa obligatoria de espacio aéreo, zonas ZGUAS y NOTAMs activos mediante **ENAIRE Drones**. Conectar este apartado con la contingencia metodológica si las restricciones aéreas impiden volar.
- **`3.3 Institutional Research Ethics (CCCU Governance Protocol)` (~250 palabras):** Describir el cumplimiento del proceso ético de CCCU antes de cualquier toma de datos con humanos: presentación y aprobación del formulario `ETHICS-REVIEW-FORM-Taught-Programmes-0924` ante el supervisor, entrega previa de la hoja informativa `Participant Information Sheet (PIS)` redactada en lenguaje claro y firma por duplicado del `Consent Form` por voluntarios adultos (mayores de 18 años), garantizando derecho de retirada en cualquier momento sin justificación.
  - **Detalle práctico importante al rellenar los formularios de CCCU:** en el `Consent Form` oficial está prohibido poner tu número de móvil personal (la propia plantilla indica usar datos de contacto institucionales de CCCU y tu correo oficial `SC1872@canterbury.ac.uk`), y debes incluir el enlace oficial al *CCCU Research Privacy Notice*. Recordar que en la memoria (`Appendix F`) solo se adjuntan las plantillas en blanco o el certificado de aprobación sin nombres ni firmas de participantes para respetar la declaración de ausencia de datos personales de la portada.
- **`3.4 Operational Safety, Algorithmic Bias and Human-in-the-Loop Responsibility` (~180 palabras):** Bajo el código de conducta profesional de **BCS (The Chartered Institute for IT)**, discutir el peligro mortal de los **falsos negativos** si un equipo de rescate confiara ciegamente en la IA y dejara de revisar una ladera. Justificar por qué `SAR-VISION` se diseña obligatoriamente como sistema de apoyo a la decisión (*human-in-the-loop*) y nunca como sistema autónomo de descarte, y analizar el sesgo cromático (víctimas con ropa mimetizada con roca o tierra), razón ética y técnica por la que el filtro de color solo bonifica prioridad sin eliminar detecciones de baja coincidencia cromática.
- **`3.5 Software Licensing and Intellectual Property` (~120 palabras):** Analizar con rigor las licencias del stack: `SAHI` (MIT), `Streamlit` (Apache-2.0), `OpenCV` (Apache-2.0) y **Ultralytics `YOLOv11` (AGPL-3.0)**, explicando qué implica publicar `SAR-VISION` como software libre compatible con `AGPL-3.0` para uso abierto por unidades de emergencia sin infringir propiedad intelectual de terceros.

### Chapter 4: Methodology and System Architecture (~1.550 palabras)

La plantilla exige aquí dos cosas muy concretas: describir paso a paso el método de investigación asegurando su validez, e incluir una **justificación explícita de cada decisión estratégica** comentando sus ventajas, sus desventajas y cómo se superaron.

Subapartados recomendados:
- **`4.1 Research Methodology and Experimental Design` (~250 palabras):** Posicionar el trabajo dentro de una metodología cuantitativa experimental basada en desarrollo de prototipo (*Design Science / Proof-of-Concept Engineering* bajo el marco CDIO del *Module Handbook*). Definir las variables independientes (resolución de entrada, tamaño y solapamiento de parche en `SAHI`, espacio y peso del bono cromático, precisión numérica `FP32` vs `FP16/ONNX`) y las variables dependientes (`Recall`, `Precision`, `F1-score`, `mAP@50`, `mAP@50:95`, `False Positive Rate`, `FPS`, latencia por fotograma y pico de VRAM).
- **`4.2 Dataset Curation and Zero-Leakage Partitioning Protocol` (~300 palabras):** Cumplir la condición 4 de Victor Deutsch. Explicar la composición de `HERIDAL`, la distribución real de áreas de *bounding boxes* en píxeles y el protocolo de partición estricta `train / val / test` congelado mediante manifiesto con hashes antes de entrenar o ajustar ningún umbral. Explicar cómo se evita la fuga de datos entre fotogramas correlativos de una misma secuencia de vuelo (agrupando por vuelo/ubicación para que imágenes casi idénticas no caigan a la vez en `train` y `test`) y cómo el conjunto `test` permanece sellado hasta la evaluación final.
- **`4.3 Tripartite System Architecture` (~350 palabras):** Presentar **`Figure 4.1: SAR-VISION End-to-End Offline System Architecture`**. Explicar el flujo completo en cinco etapas desacopladas: ingesta de fotograma/vídeo y metadatos, motor de detección troceada `YOLOv11 + SAHI`, re-ponderación cromática no destructiva, runtime optimizado `FP16/ONNX` y panel cartográfico local.
- **`4.4 Rationale for Strategic Architectural Decisions` (~450 palabras):** Incluir **`Table 4.1: Strategic Design Decisions, Alternatives Considered and Trade-off Mitigation`** y desarrollar la justificación de:
  1. `YOLOv11` frente a Faster R-CNN, RT-DETR o `YOLOv8` (equilibrio entre extracción de características pequeñas y coste computacional por parche).
  2. `SAHI` (*tiled inference*) frente a entrenar un modelo monolítico a `3840 x 2160` (evita colapsar la VRAM manteniendo compatibilidad con pesos preentrenados y fine-tuning ligero; su desventaja de latencia multiplicada se mitiga ajustando solapamiento, batching de parches y `FP16`).
  3. Espacios de color `HSV` y `CIE Lab` como **bonificación ponderada de confianza** ($s' = \min(1.0, s + \alpha \cdot c_{match})$) frente a una puerta binaria dura o frente a `CLIP` (evita perder víctimas con ropa oscura y funciona en cajas de 15-30 px; su sensibilidad a iluminación extrema se estudia comparando `HSV` contra `CIE Lab`).
  4. Ejecución en portátil en tierra con `Streamlit + Folium/Leaflet` y caché local de teselas frente a computación embarcada en el dron o arquitectura cloud (compatibilidad inmediata con cualquier dron comercial barato y funcionamiento garantizado sin cobertura móvil en alta montaña).
- **`4.5 Geolocation and Telemetry Approximation Model` (~200 palabras):** Formular con honestidad matemática cómo se pasa de una detección en píxeles $(u, v)$ más metadatos EXIF/SRT del dron (latitud, longitud, altitud relativa sobre punto de despegue, orientación y FOV de cámara en toma nadir) a una coordenada GPS estimada sobre el terreno, dejando explícitas sus asunciones (terreno localmente plano, error de barómetro en ladera pronunciada) para evaluarlas después con rigor en `Chapter 6`.

### Chapter 5: Implementation (~1.350 palabras)

Este capítulo demuestra tu nivel de ingeniería de software (SOLID, modularidad, reproducibilidad) sin convertir la memoria en un volcado ilegible de código. Regla visual: ningún fragmento de código en el cuerpo debe superar 12 a 15 líneas, y solo se incluye si muestra una fórmula o algoritmo nuclear (el resto se explica con diagramas limpios y estructura de módulos).

Subapartados recomendados:
- **`5.1 Software Engineering Structure and Reproducible Environment` (~200 palabras):** Describir la organización modular del paquete Python `sar_vision` (`data`, `detection`, `chromatic`, `optimization`, `telemetry`, `evaluation`, `dashboard`), la gestión determinista de configuración mediante archivos YAML, fijación de semillas globales y suite de tests automatizados con `pytest` para verificar ausencia de *data leakage* y validez geométrica.
- **`5.2 HERIDAL Preprocessing and Tiled Slicing Pipeline` (~250 palabras):** Detallar la conversión y auditoría de anotaciones originales de `HERIDAL` al formato normalizado YOLO, la generación de parches de entrenamiento/validación preservando objetos pequeños cortados en bordes y la parametrización de `SAHI` (`slice_height`, `slice_width`, `overlap_height_ratio`, método de fusión `NMS` / `GREEDYNMM`).
- **`5.3 YOLOv11 Fine-Tuning and Chromatic Confidence Weighting Module` (~300 palabras):** Explicar el flujo de entrenamiento del baseline *full-frame* y del modelo especializado en parches, seguido de la implementación exacta del módulo cromático en OpenCV: recorte de la región interior de la caja predicha (recortando márgenes exteriores para reducir píxeles de roca/hierba del fondo), conversión a `HSV` / `CIE Lab`, cálculo de proporción de píxeles dentro del perfil cromático objetivo y aplicación del factor de bonificación $\alpha$ sin eliminar candidatos por debajo del umbral cromático. Si se implementa el experimento adicional de *re-ranking* con embeddings `CLIP/SigLIP`, describir aquí su módulo desacoplado en un subpárrafo claro.
- **`5.4 Edge Inference Optimisation (FP16 and ONNX Runtime)` (~250 palabras):** Detallar el pipeline de exportación desde pesos PyTorch (`.pt`) a media precisión `FP16` y grafo `ONNX` (y `TensorRT` si la GPU NVIDIA local lo soporta), incluyendo calentamiento de GPU (*warm-up iterations*) y sincronización CUDA (`torch.cuda.synchronize()`) para medir tiempos de inferencia reales sin sesgos asíncronos.
- **`5.5 Offline Incident Command Dashboard and GPS Export` (~350 palabras):** Mostrar **`Figure 5.1: SAR-VISION Offline Incident Command Interface`** (captura limpia anotada con llamadas numeradas). Explicar el parser de metadatos `EXIF` (imágenes) y archivos `.SRT` (subtítulos de telemetría de vídeo DJI), el servidor local de teselas cartográficas *offline* en `Leaflet/Folium` (verificado con interfaz de red desconectada), la bandeja de verificación visual rápida para el operador humano y el exportador estándar a formatos `GPX` y `GeoJSON` compatibles con aplicaciones de rescate terrestre (como OsmAnd, Garmin o QGIS).

### Chapter 6: Experimental Results, Evaluation and Discussion (~1.500 palabras)

Es el corazón científico del `35%` de *Main Chapters*. La plantilla `U10838` distingue tres funciones que conviene separar en subapartados nítidos: **Findings** (presentar tus datos objetivos), **Evaluation** (juzgar hasta qué punto responden a tus preguntas e hipótesis) y **Discussion** (conversación a tres bandas entre literatura, método y resultados).

> **Regla estricta de la plantilla `U10838` (página 4):** En la sección de *Discussion* **no debes introducir ninguna fuente bibliográfica nueva** que no haya sido presentada previamente en `Chapter 2`. Si al discutir un resultado necesitas citar un paper para compararte, asegúrate de haberlo introducido antes en `Chapter 2`.

Subapartados recomendados:
- **`6.1 Experimental Setup and Hardware Environment` (~150 palabras):** Tabla concisa (`Table 6.1`) con GPU exacta, VRAM, CPU, RAM, versión de CUDA/PyTorch/Ultralytics/SAHI y tamaño exacto de los subconjuntos `train`, `val` y `test` empleados.
- **`6.2 Quantitative Findings: Full-Frame Baseline vs SAHI Tiled Inference` (~300 palabras):** Presentar **`Table 6.2: Core Detection Benchmark on Sealed HERIDAL Test Split`** (`Precision`, `Recall`, `F1-score`, `mAP@50`, `mAP@50:95`) comparando `YOLOv11` *full-frame* frente a `YOLOv11 + SAHI` variando tamaño de parche y solapamiento. Acompañar con **`Figure 6.1`** (comparativa visual lado a lado sobre escenas reales de montaña donde el baseline omite víctimas de 20 px y `SAHI` las localiza) y desglose de sensibilidad por tamaño de caja / altitud / nivel de oclusión arbórea.
- **`6.3 Dual-Metric Analysis of the Chromatic Signature Filter` (~300 palabras):** Cumplir al 100% la condición 4 de Victor Deutsch. Presentar **`Figure 6.2: Dual Trade-off Curve of Victim Recall Sensitivity vs False Positive Rate`** comparando `HSV` frente a `CIE Lab` y barriendo el peso del filtro (y contrastando qué ocurriría si fuera un filtro binario duro tipo `Loc8` frente a tu bonificación ponderada). Si se ejecutó la prueba adicional con `CLIP/SigLIP`, añadir una tabla breve comparando su precisión en recortes diminutos y su sobrecoste en milisegundos frente a `HSV/Lab`.
- **`6.4 Edge Runtime Performance and Field / Simulated Video Validation` (~250 palabras):** Presentar **`Table 6.3: Latency, Throughput (FPS) and Memory Footprint across PyTorch FP32, FP16 and ONNX`**. Añadir los resultados de la prueba *end-to-end* sobre vídeo de dron (ya sea vuelo propio con voluntarios bajo `WP5` o metraje SAR de alta resolución de contingencia bajo `R1/R2`), verificando funcionamiento 100% sin red, tiempo total de procesado de una misión de búsqueda y precisión de exportación `GPX/GeoJSON`. Incluir análisis cualitativo de casos de fallo reales (sombras cerradas bajo pinos, rocas rojizas o montañeros parcialmente ocultos).
- **`6.5 Evaluation Against Research Questions and Hypothesis` (~200 palabras):** Responder una por una, con cifras exactas en la mano, a `RQ1`, `RQ2`, `RQ3` y `RQ4`, declarando en qué medida queda confirmada o matizada la hipótesis inicial y comentando cualquier dificultad técnica encontrada durante la recogida y análisis de datos.
- **`6.6 Discussion (Three-Way Synthesis)` (~300 palabras):** Poner a dialogar tus resultados con los estudios revisados en `Chapter 2` (benchmarks previos de `HERIDAL`, filosofía de `Loc8`, repositorios como `Accenture/AIR`) y con las limitaciones de tu propia metodología (por ejemplo, el coste temporal de trocear fotogramas 4K en tiempo real frente al procesado post-vuelo rápido de tarjeta SD en el puesto de mando, o el error geométrico GPS cuando la ladera tiene fuerte pendiente sin modelo digital de elevación DEM).

### Chapter 7: Conclusion and Future Work (~750 palabras)

La plantilla `U10838` lanza una advertencia muy directa sobre este capítulo: *"This chapter often runs out of steam, be warned!"*, y añade que es una de las primeras y últimas secciones que leen los evaluadores. Vale un **8% directo** de la nota. Prohibido introducir ideas o experimentos nuevos aquí.

Subapartados obligatorios:
- **`7.1 Synthesis of the Study` (~200 palabras):** Resumen autónomo y claro de todo el recorrido del trabajo y de sus hallazgos empíricos principales.
- **`7.2 Critical Audit Against the Original Research Proposal` (~250 palabras):** **Requisito obligatorio de la plantilla:** *"You must provide a critical evaluation of your IS which must include the details of what has, and has not, been achieved with reference to your RP."* Incluir **`Table 7.1: Audit of Proposed vs Achieved Objectives`**, revisando con total honestidad cada uno de los 7 objetivos del RP (`14/10/2026`). Si por ejemplo los vuelos exteriores propios se sustituyeron parcial o totalmente por vídeo público debido a meteorología o plazos éticos (`R1/R2`), explicarlo aquí con transparencia y remitiendo a `Appendix C` y `Appendix D`: en CCCU una limitación bien gestionada y justificada suma nota, mientras que ocultarla la resta.
- **`7.3 Reflections, Lessons Learnt and Recommendations for SAR Practice` (~150 palabras):** Qué se ha aprendido a nivel de ingeniería de visión aérea y gestión del proyecto (qué harías distinto si empezaras un proyecto similar mañana) y recomendaciones prácticas reales para agrupaciones de Protección Civil o rescate municipal que quieran desplegar `SAR-VISION` en campo.
- **`7.4 Outstanding Limitations and Directions for Future Work` (~150 palabras):** Tres o cuatro líneas futuras concretas y bien acotadas: integración de modelos digitales del terreno (`DEM / GeoTIFF` locales) para corregir la proyección GPS en laderas escarpadas, fusión opcional con flujos térmicos radiométricos cuando el dron disponga de ellos, seguimiento temporal multi-fotograma (`ByteTrack` sobre parches) para filtrar falsas alarmas fugaces y portabilidad a módulos embarcados como NVIDIA Jetson Orin Nano.

## 4. Referencias Harvard y reglas inquebrantables de los Apéndices A a E

### 4.1. References vs Bibliography (7% de la nota)

En CCCU se aplica **Harvard referencing** según *Cite Them Right (13th Edn)*:
- **`References`:** lista alfabética por apellido del primer autor de **únicamente las fuentes citadas explícitamente en el texto, tablas o pies de figura**. Apunta a entre **30 y 45 referencias de alta calidad** (artículos IEEE/ACM/CVPR/Springer/MDPI, el paper original de `HERIDAL`, el paper original de `SAHI`, normativas oficiales EASA/AESA y GDPR, documentación oficial de herramientas comparadas como `Loc8` y repositorios clave con año y fecha de acceso).
- **`Bibliography`:** la plantilla incluye un epígrafe `Bibliography` separado después de `References`. Solo se usa si quieres listar lecturas generales de consulta que influyeron en tu formación pero no citaste directamente en ningún párrafo; si todas tus fuentes están citadas en el texto (que es la práctica académica más limpia), puedes omitir `Bibliography` o indicar que todas las obras consultadas figuran citadas en `References`.
- **Atribución visual:** cualquier diagrama o imagen que no hayas generado tú desde cero (por ejemplo, un fotograma ilustrativo del dataset `HERIDAL`) debe llevar cita Harvard en su pie de figura (`Source: Adapted from Božić-Štulić et al. (2019)`), incluso si lo has modificado o anotado encima.

### 4.2. Los cinco Apéndices Fijos (`Appendices A to E`)

La página 5 de la plantilla `U10838` establece tres normas de obligado cumplimiento cuya infracción conlleva pérdida directa de puntos:
1. **Títulos y contenidos fijos:** Los apéndices `A`, `B`, `C`, `D` y `E` tienen título y propósito inamovibles independientemente del tema del TFG. Jamás metas código, tablas de resultados ni formularios éticos dentro de `A` a `E`; para eso se crean `Appendix F`, `Appendix G`, etc.
2. **Texto exacto si alguno queda vacío:** Si no hubiera cambios respecto a la propuesta original en `Appendix C` (o si no hubiera glosario en `Appendix A`), no se borra el apéndice: se mantiene su título y se escribe únicamente la frase exacta **`Deliberately Left Blank`**. (En nuestro caso rellenaremos `A`, `B`, `C`, `D` y `E` con contenido sólido).
3. **Paginación independiente obligatoria:** Cada apéndice debe numerarse por separado con su letra delante: `A1, A2...`, `B1...`, `C1, C2...`, `D1, D2, D3...`, `E1, E2...`, `F1, F2...`. La plantilla advierte literalmente: *"no other style of page numbering for appendices is acceptable"*.
   - **Cómo configurarlo en Microsoft Word en 2 minutos sin romper el documento:** Al final de `References`, inserta `Layout -> Breaks -> Section Breaks -> Next Page`. Haz doble clic en el pie de página de `Appendix A`, desmarca **`Link to Previous`** (*Vincular al anterior*), escribe la letra `A` justo delante del campo de número de página y entra en `Page Number -> Format Page Numbers -> Start at: 1` (quedando `A1`, `A2`...). Repite un salto de sección `Next Page` con `Link to Previous` desmarcado y reinicio en `1` al comienzo de `B`, `C`, `D`, `E`, `F` y `G`.

### Plantillas listas para usar en `Appendices A to E` (y `F`, `G`)

#### `Appendix A: Glossary` (Páginas `A1` a `A2`)
Solo términos técnicos y siglas ordenados alfabéticamente. Ningún otro contenido. Incluir entre 20 y 30 definiciones precisas de 1 a 2 líneas: `AESA`, `AGL`, `AIAS`, `CIE Lab`, `EASA`, `EXIF`, `FOV`, `FP16`, `FPR`, `FPS`, `GDPR`, `GeoJSON`, `GPX`, `GREIM`, `HERIDAL`, `HSV`, `IoU`, `mAP@50`, `mAP@50:95`, `NMS`, `NOTAM`, `ONNX`, `SAHI`, `SAR`, `UAS`, `VLOS`, `VRAM`, `WBS`.

#### `Appendix B: Marking Scheme` (Página `B1`)
No meter explicaciones propias. La plantilla permite especificar directamente el esquema por defecto con este texto limpio:

```text
Appendix B: Marking Scheme

In accordance with the U10838 Individual Study (IS 40) regulations and the approved Research Proposal signed off by the project supervisor, the Default Marking Scheme applies to this dissertation:

Part A: Development (15%)
- Developing a Work Plan: 5%
- Working Independently: 5%
- Using Initiative and/or Imagination in Developing the Scope of the Work: 5%

Part B: Report (85%)
- Introduction: 10%
- Literature Review: 20%
- Main Chapters: 35%
- Conclusions: 8%
- References: 7%
- Report Presentation, Organisation, and Style Quality: 5%
```

#### `Appendix C: Changes to the Research Proposal` (Página `C1`)
Solo cambios acordados con Victor Deutsch después de la aprobación del RP (`16/10/2026`). Si todo se ejecutó exactamente igual sin ninguna variación, escribir `Deliberately Left Blank`. Sin embargo, como el RP fue *Approved with Conditions* y se integraron ajustes metodológicos acordados con Victor (o si más adelante se activa la contingencia de vuelos o se añade el experimento comparativo con `CLIP`), conviene registrarlo en una tabla limpia como esta:

| Change ID | Date Agreed | Original RP Section | Agreed Modification | Rationale and Supervisor Sign-off |
| :---: | :---: | :--- | :--- | :--- |
| `CHG-01` | 26/10/2026 | Project Plan & Evaluation | Integration of strict untainted `train/val/test` splits, dual-metric chromatic evaluation (`Recall vs FPR`), explicit RAG risk matrix and AESA/Ethics gates. | Formal integration of the five conditional approval points issued by Victor Deutsch on 16/10/2026. |
| `CHG-02` | `[Fecha]` | `[WP3 / WP5 si aplica]` | `[Ej. Adición de experimento opcional CLIP o activación de contingencia R2 con vídeos públicos]` | `[Justificación técnica o meteorológica acordada en tutoría]` |

#### `Appendix D: Project Management` (Páginas `D1` a `D6`)
**Recuerda:** el **5% íntegro** de *Developing a Work Plan* se evalúa exclusivamente aquí. Ya tienes la mitad del trabajo hecho en `Baseline_Project_Plan_Appendix_D.md` (`v1.0`). Para llevarlo al 90%-100% en mayo, estructura `Appendix D` en dos bloques comparados:
1. **`D.1 to D.5 Baseline Project Plan (Version 1.0 - October 2026)`:** metodología híbrida con *Rolling Wave Planning*, tabla WBS de 400 horas (`WP1` a `WP6` con tareas $\le 20\text{h}$), diagrama Gantt original exportado en alta resolución (`Figure D.1`), análisis de camino crítico (*CPM*) y matriz original de riesgos RAG (`R1` a `R6`).
2. **`D.6 Actual Progress Review, Variance Analysis and Revised Plan (Version 2.0 - May 2027)`:** esto es lo que la mayoría de alumnos olvida y lo que exige la plantilla (*"details of actual progress against the project plan along with how any divergence from the project plan was dealt with"*). Incluir:
   - **`Figure D.2: Actual vs Baseline Gantt Comparison`** (mostrando barras planificadas frente a fechas reales de cierre de `M1` a `M6`).
   - **`Table D.3: Work Package Effort and Schedule Variance Log`**: horas planificadas vs horas reales consumidas en cada `WP`, días de adelanto o retraso, causa raíz (por ejemplo, ajuste de fechas para llegar con benchmark real al póster del `07/01/2027`, tiempos de entrenamiento en GPU o ventanas de vuelo) y acción correctiva aplicada usando el colchón de contingencia de 60h.
   - **`Table D.4: Risk Register Closure Audit`**: cuáles de los riesgos `R1` a `R6` llegaron a dispararse durante el curso y cómo funcionó su plan de mitigación en la realidad.

#### `Appendix E: Meetings with Supervisor` (Páginas `E1` a `E3`)
Solo actas de reuniones con Victor Deutsch. Mantén actualizado este registro el mismo día de cada tutoría o consulta relevante (presencial, Google Meet o revisión formal por correo). Usa esta estructura tabular para cada sesión desde septiembre/octubre de 2026 hasta finales de abril de 2027 (apunta a documentar entre 8 y 12 entradas reales a lo largo del año):

| Meeting # | Date & Time | Location / Mode | Purpose of Meeting | Summary of Discussion & Supervisor Feedback | Agreed Action Items & Completion Status |
| :---: | :---: | :--- | :--- | :--- | :--- |
| `M-01` | 30/09/2026 19:00 | Online (Meet) | Initial module briefing & topic scoping | Reviewed Level 6 research question requirements, SMART metrics and Proof-of-Concept scope. | Draft SAR-VISION Research Proposal v1/v2 (Completed 14/10/2026). |
| `M-02` | 16/10/2026 | Blackboard / Email | Research Proposal committee feedback | Proposal *Approved with Conditions*: add formal ethics/consent, AESA compliance, HERIDAL novelty positioning, untainted split + dual filter metric, and RAG risk plan. | Formulate Baseline Project Plan Appendix D v1.0 integrating all 5 conditions (Completed 26/10/2026). |
| `M-03` | `[Fecha Ene]` | `[Madrid / Meet]` | Ethics form submission & Poster review | `[Resumen real de feedback de Victor]` | `[Acciones cerradas]` |

#### Apéndices opcionales recomendados (`Appendix F` y `Appendix G`)
- **`Appendix F: Original Research Proposal and Blank Ethics / Regulatory Governance Pack` (`F1, F2...`):** Copia del *Research Proposal* original firmado el `14/10/2026`, copia del formulario ético aprobado y plantillas **en blanco** del `PIS`, `Consent Form` y lista de comprobación pre-vuelo AESA. *(Verificación de seguridad: cero nombres, teléfonos o firmas de voluntarios reales).*
- **`Appendix G: Extended Experimental Tables, Configuration Manifests and Operator User Guide` (`G1, G2...`):** Archivos YAML exactos de hiperparámetros para reproducibilidad, tablas extendidas por escena de `HERIDAL` y guía rápida de 2 páginas para instalar y usar el dashboard offline `SAR-VISION` en un portátil de rescate.

## 5. Calendario de escritura continua (contra el riesgo `R3`) y guía de estilo humano

El mayor riesgo de tu matriz RAG es **`R3` (puntuación 16/25, nivel ROJO)**: dejar la redacción para abril cuando todo el código esté terminado. Redactar 9.250 palabras técnicas en inglés con apéndices paginados en las dos últimas semanas hunde la calidad del análisis y dispara los errores de formato.

### 5.1. Plan de escritura sincronizada con el código (Enero a Mayo 2027)

| Ventana temporal | Hito técnico paralelo | Trabajo de escritura en `U10838` | Palabras acumuladas |
| :--- | :--- | :--- | :---: |
| **14 Ene a 31 Ene 2027** *(justo tras defender el póster)* | `WP3.3` y `WP3.4` (filtro cromático + `FP16/ONNX`) | Configurar el archivo Word definitivo `U10838` con saltos de sección `A1..G1` ya creados. Redactar **`Chapter 1 (Introduction)`** aprovechando el texto fresco del póster y dejar al día `Appendix B`, `Appendix C` y `Appendix E`. | **~950** |
| **01 Feb a 21 Feb 2027** | Cierre `WP3.5` (matrices benchmark core) e inicio `WP4` | Redactar **`Chapter 2 (Literature Review)`** completo con `Table 2.1` (`Loc8`, `DroneFinder`, GitHub, `HERIDAL`) y todas sus referencias Harvard ya insertadas. | **~3.050** |
| **22 Feb a 15 Mar 2027** | `WP4` (dashboard offline `Streamlit/Leaflet` + parser GPS) | Redactar **`Chapter 3 (Legal, Ethical & Professional)`** y **`Chapter 4 (Methodology & System Architecture)`** mientras las decisiones de diseño están recién tomadas. | **~5.650** |
| **16 Mar a 05 Abr 2027** | `WP5` (pruebas de campo con dron o suite pública de contingencia) | Redactar **`Chapter 5 (Implementation)`** con diagramas y capturas reales del dashboard. **Meta `R3` superada (>6.000 palabras listas antes de cerrar `WP5`).** | **~7.000** |
| **06 Abr a 20 Abr 2027** | Auditoría final de resultados y cierre de gráficas a 300 DPI | Redactar **`Chapter 6 (Results, Evaluation & Discussion)`** y **`Chapter 7 (Conclusion & RP Audit)`**. | **~9.250** |
| **21 Abr a 28 Abr 2027** | Congelación del repositorio GitHub y `README.md` final | Completar **`Appendix A`**, **`Appendix D (Version 2.0 progress & variances)`**, **`Appendix E`**, **`Appendix F/G`** y escribir el **`Abstract` (<300 palabras)**. Enviar borrador a Victor si acepta revisión previa. | **100% redactado** |
| **29 Abr a 04 May 2027** | Revisión final de calidad (colchón de seguridad) | Auditoría de citas cruzadas Harvard, actualización automática de `Contents / List of Figures / List of Tables`, revisión de voz humana y subida anticipada a Turnitin (al menos 24h antes del cierre). | **Listo para entrega** |
| **05 May 2027 (<14:00 UK)** | **Hito Oficial `M6`** | Confirmación de recibo digital de entrega en Blackboard / Turnitin. | **Entregado** |

### 5.2. Cómo escribir en inglés académico claro y humano (sin sonar a IA ni a traducción)

Los correctores de universidades británicas leen decenas de memorias seguidas y detectan al vuelo la prosa inflada típica de los modelos de lenguaje. Aplica estas reglas prácticas en cada capítulo que redactes:

1. **Verbos directos y frases con peso informativo:** Sustituye fórmulas huecas (*"plays a pivotal role in the evolving landscape of aerial robotics, underscoring the crucial interplay..."*) por hechos medibles (*"At search altitudes between 40 m and 100 m, a standing person spans 15 to 40 pixels in a 4K frame, so resizing the whole image to 640 x 640 removes most spatial features."*).
2. **Fuera estructuras artificiales de contraste y cierres teatrales:** Evita muletillas como *"This is not merely a detector, but a paradigm shift"* o frases sueltas dramáticas al final de sección (*"That changes everything."*). Termina cada apartado en el último dato técnico o en la implicación directa para el siguiente capítulo.
3. **Puntuación limpia sin abuso de rayas:** En inglés académico técnico funcionarán mucho mejor el punto, los dos puntos y el paréntesis corto para dar métricas `(mAP@50 = 0.84, 18.2 FPS)` que encadenar incisos con rayas largas en cada párrafo.
4. **Voz activa para tus decisiones, pasiva natural para procesos del sistema:** En CCCU Nivel 6 es totalmente válido y recomendable ser claro sobre tus decisiones metodológicas (*"This study adopts a soft confidence bonus because a hard colour threshold discards casualties wearing dark clothing"*) y usar descripciones directas para el pipeline (*"Each 4K frame is partitioned into overlapping 640 x 640 tiles prior to inference"*).
5. **Honestidad científica ante los fallos:** Nada suena más humano y más propio de un ingeniero *First Class* que explicar con precisión dónde falla tu propio sistema (*"Under dense pine canopy, recall dropped from X% to Y% because less than 30% of the human silhouette remained visible, and shadows shifted red clothing towards low-saturation Lab values"*). Los tribunales británicos premian el análisis crítico de los fallos por encima de fingir que el prototipo acierta siempre.

## 6. Checklist final de verificación pre-entrega (30 de abril a 4 de mayo de 2027)

Antes de pulsar *Submit* en Blackboard el `05/05/2027` antes de las `14:00 UK`, verifica uno por uno estos 16 puntos:

- [ ] La portada lleva `FAO Victor Deutsch`, título exacto, firma, fecha y los párrafos legales de la plantilla `U10838` sin recortes ni alteraciones.
- [ ] El documento **no contiene ningún dato personal real** de terceros (ni nombres, ni teléfonos, ni firmas de voluntarios, ni rostros identificables no autorizados).
- [ ] Figura al inicio la declaración obligatoria **GenAI AIAS Level 2** con las herramientas reales empleadas y su referencia según *Cite Them Right (13th Edn)* si procede.
- [ ] El `Abstract` ocupa su propia página, está a interlineado sencillo y tiene **300 palabras o menos** (comprobado con el contador de Word).
- [ ] `Acknowledgements`, `Contents`, `List of Figures` y `List of Tables` están cada uno en su página independiente y actualizados (`Update Entire Table` en Word).
- [ ] `Chapter 1` incluye el subapartado con el nombre literal **`Aims and Objectives`**.
- [ ] `Chapter 2` enlaza fuentes por bloques temáticos e incluye la tabla comparativa frente a `Loc8`, `DroneFinder`, repositorios open-source y literatura `HERIDAL`.
- [ ] `Chapter 3` cubre UK/EU GDPR, normativa aérea EASA/AESA A1/A3, proceso ético CCCU, responsabilidad *human-in-the-loop* y compatibilidad de licencia `AGPL-3.0`.
- [ ] `Chapter 4` justifica cada decisión estratégica con sus ventajas, desventajas y mitigación, y detalla la partición sellada de `HERIDAL` sin fuga de datos.
- [ ] `Chapter 6` presenta la curva dual **`Victim Recall vs False Positive Rate`** del módulo cromático y **no introduce ninguna cita bibliográfica nueva** en su apartado de *Discussion*.
- [ ] `Chapter 7` no introduce ideas nuevas e incluye la auditoría explícita de logros frente al *Research Proposal* original del `14/10/2026`.
- [ ] Todas las citas del texto coinciden 1 a 1 con la lista `References` en formato **Harvard**, y todas las figuras o tablas adaptadas citan su fuente en el pie.
- [ ] `Appendices A to E` conservan sus cinco títulos fijos exactos (`Glossary`, `Marking Scheme`, `Changes to the Research Proposal`, `Project Management`, `Meetings with Supervisor`), ninguno se ha usado para otro fin y cualquiera sin contenido diría únicamente `"Deliberately Left Blank"`.
- [ ] Cada apéndice tiene **numeración de página independiente** (`A1..An`, `B1`, `C1..Cn`, `D1..Dn`, `E1..En`, `F1..Fn`, `G1..Gn`).
- [ ] `Appendix D` contiene tanto el *Baseline Plan v1.0* como el análisis real de progreso, desviaciones, Gantt comparado y cierre de riesgos `v2.0`.
- [ ] El enlace al repositorio open-source en GitHub funciona, tiene `README.md` reproducible en inglés, tests pasando y cero archivos pesados de vídeo privado o datos personales.
