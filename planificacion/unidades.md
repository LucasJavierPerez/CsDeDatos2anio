# Unidades — Ciencia de Datos (borrador)

Estado: **borrador para revisar** (2026-11-30). Los tiempos son orientativos: se ajustan al ritmo del grupo.
No se recorta ningún contenido de la ficha. Reordena las unidades de
[`ficha-materia.md`](ficha-materia.md) sobre el cronograma de [`articulacion.md`](articulacion.md).

Cada unidad tiene tres capas:

- **Contenido**: lo del programa oficial.
- **Harness**: qué parte del agente se construye o se usa (Antigravity + Gemini Pro).
- **Proyecto del alumno**: qué avanza en su propio dominio.

## Vista general

| Sem | Unidad | Dominio de los ejemplos | Harness | Hito del alumno |
|---|---|---|---|---|
| 1–4 | U1 · Datos, información y organizaciones | Tambo | El agente como asistente para investigar el dominio; verificar lo que afirma | Elige dominio |
| 5–7 | U2 · Marco legal y datos | Agro | Límites: qué datos no se suben ni se tocan | **Valida dataset y licencia (sem 7)** |
| 8–12 | U3 · BI y KPIs | Industria | Contexto: glosario del dominio y diccionario de datos | KPIs de su dominio |
| 13–16 | U4 · Tableros para decidir | Tambo | El agente arma el tablero desde una especificación; el alumno lo revisa | **Tablero 1º cuatrimestre** |
| 17–23 | U5 · Ciclo de vida del proyecto | Agro | Especificación + evaluaciones (criterios de éxito → chequeos) | Documento de relevamiento y alcance |
| 24–25 | U6 · Impacto estratégico | Los tres | El agente investiga casos regionales; se contrastan fuentes | Caso de impacto en su dominio |
| 26–29 | U7 · Analítica predictiva | Industria | El agente propone un modelo; Estadística da con qué verificarlo | Pregunta predictiva de su dominio |
| 30–32 | U8 · Regulación de IA y cierre | — | Revisión del harness completo: ¿qué riesgo tiene lo que armé? | **Presentación al "cliente"** |

## Detalle

### U1 · Datos, información y organizaciones (sem 1–4)
- Dato, información, conocimiento. Problemáticas actuales: volumen, calidad, silos.
- Procesos y estructura de las organizaciones: dónde se generan y consumen los datos.
- **Conocimiento del dominio**: cómo entrar a un negocio que no se conoce (vocabulario, procesos, preguntas).
- Ejemplo: un tambo como organización (ordeñe, control lechero, reproducción, venta a usina).

### U2 · Marco legal y datos (sem 5–7)
- Ejercicio legal de la profesión. Responsabilidades en el ciberespacio.
- Ley 25.326 de Protección de Datos Personales; referencia al GDPR. Anonimización y seudonimización.
- Propiedad intelectual (Ley 11.723), copyright, licencias de software y de datasets.
- Va temprano a propósito: son los límites del agente antes de darle datos.
- Ejemplo: ¿de quién son los datos que genera la maquinaria agrícola?

### U3 · BI y KPIs (sem 8–12)
- Modelos tradicionales de gestión de la información: OLTP, reportes, ERP/CRM.
- BI descriptivo y diagnóstico ("¿qué pasó?", "¿por qué?"). Capacidad analítica para la gestión.
- Para qué le sirven al negocio el data warehouse, los data marts y OLAP (la parte técnica es de Procesamiento de Datos).
- *En desuso*: cubos OLAP tradicionales (MOLAP, SSAS); alcanza con entender el concepto.
- KPIs: diseño, métricas de vanidad, sobrecarga.
- Ejemplo: OEE en una planta industrial.

### U4 · Tableros para decidir (sem 13–16)
- Tableros operativos, tácticos y estratégicos: ventajas y desventajas.
- Visualización y transformación de la información para decidir; la representación visual como ahorro de tiempo.
- Herramienta sin código (Looker Studio / Sheets): pandas se está aprendiendo en Procesamiento de Datos.
- Ejemplo: tablero diario del tambo (litros, calidad, alertas).

### U5 · Ciclo de vida del proyecto (sem 17–23)
- CRISP-DM, TDSP, OSEMN.
- Relevamiento de datos y requerimientos: entrevistas, user stories.
- Alcance, negociación y acuerdos; criterios de éxito medibles.
- Roles: científico de datos, analista, ingeniero de datos, ML engineer.

### U6 · Impacto estratégico (sem 24–25)
- La ciencia de datos como factor de autonomía tecnológica, desarrollo económico y competitividad.
- Casos regionales de tambo, agro e industria, y de otros sectores de Argentina y Latinoamérica (fintech, salud, retail).

### U7 · Analítica predictiva (sem 26–29)
- Diferencias entre BI y análisis predictivo; analítica prescriptiva.
- La ciencia de datos como herramienta predictiva para optimizar el negocio.
- Casos: mantenimiento predictivo, predicción de demanda o de rinde, churn, scoring crediticio, recomendación.
- Enfoque de negocio, no matemático: la mecánica del modelo es de Estadística y de 3º año.

### U8 · Regulación de IA y cierre (sem 30–32)
- EU AI Act y clasificación por riesgo; proyectos y recomendaciones en Argentina.
- Transparencia y explicabilidad.
- Presentación final del proyecto a un "cliente".

## IA generativa en el trabajo con datos (actualización, transversal)

No es una unidad aparte: aparece en todas a través del harness. Contenidos que se cubren:

- LLMs como asistentes para explorar datos, escribir SQL y código.
- Límites: alucinaciones, privacidad de lo que se sube, verificación de resultados.

## Cobertura del programa oficial

Todos los contenidos mínimos quedan cubiertos (U1: problemáticas y organizaciones; U2: legal,
privacidad, propiedad intelectual, licencias; U3: modelos tradicionales, capacidad analítica;
U4: tableros y visualización; U5: relevamiento, negociación, alcance; U6: autonomía tecnológica;
U7: predictivo vs. BI). Las actualizaciones (IA generativa, regulación de IA) también están: ver abajo.

## Coordinación con Estadística

- U7 (sem 26–29) se apoya en la regresión descriptiva que Estadística da en las semanas 9–11.
  La inferencia sobre coeficientes llega en Estadística al final del año.
