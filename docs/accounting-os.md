# Accounting OS

## Arquitectura de un despacho contable operado con inteligencia artificial

## 1. Visión general

El **Accounting OS** es un modelo operativo para construir un despacho contable apoyado por inteligencia artificial. La contadora principal actúa como **Contadora en Jefe, Controller Externa o Fractional CFO**, mientras un conjunto de agentes especializados ejecuta, revisa y documenta el trabajo operativo.

El objetivo no es reemplazar el criterio profesional de la contadora, sino multiplicar su capacidad mediante una firma digital con:

- División clara de funciones.
- Procesos documentados.
- Agentes especializados.
- Evidencia y trazabilidad.
- Revisión independiente.
- Permisos y niveles de autonomía.
- Aprobación humana para decisiones sensibles.

La regla fundamental del sistema es:

> Los agentes procesan el trabajo rutinario; la contadora decide sobre lo material, ambiguo o riesgoso.

---

## 2. Estructura organizacional

```text
                    CONTADORA EN JEFE
            Criterio, supervisión y responsabilidad
                            │
                    AGENTE ORQUESTADOR
            Distribuye, controla y consolida trabajo
                            │
       ┌────────────┬────────────┬────────────┬────────────┐
       │            │            │            │            │
   Agente SAT    Agente      Agente de    Agente de    Agente
   y fiscal      contable    nómina        tesorería    financiero
       │            │            │            │            │
       └────────────┴────────────┴────────────┴────────────┘
                            │
                 CONTROL DE CALIDAD Y RIESGO
                            │
                     ENTREGA AL CLIENTE
```

---

## 3. Contadora en Jefe

La Contadora en Jefe funciona como socia directora del despacho. Su responsabilidad no es realizar personalmente cada conciliación, cálculo o reporte, sino dirigir el criterio profesional y controlar las decisiones importantes.

### Responsabilidades

- Definir el criterio contable y fiscal.
- Comprender el modelo de negocio de cada cliente.
- Aprobar estrategias y decisiones sensibles.
- Supervisar excepciones, discrepancias y riesgos.
- Mantener la relación estratégica con el cliente.
- Firmar o autorizar entregables.
- Asumir la responsabilidad profesional.
- Entrenar y corregir el comportamiento de los agentes.
- Definir los límites de autonomía del sistema.

### Posibles formas de presentar el servicio

- Contadora en Jefe.
- Controller Externa.
- Directora Financiera Fraccional.
- Fractional CFO.
- Socia Contable.

La inteligencia artificial realiza el trabajo preparatorio; la contadora aporta criterio, contexto, responsabilidad y confianza.

---

## 4. Agente Orquestador

El Agente Orquestador funciona como jefe de operaciones del despacho. No sustituye a los agentes especialistas ni toma decisiones profesionales por cuenta propia. Su función es coordinar el sistema completo.

### Responsabilidades

- Recibir solicitudes, mensajes y documentos.
- Identificar cliente, empresa, periodo y prioridad.
- Verificar que existan los insumos necesarios.
- Dividir una solicitud en tareas concretas.
- Asignar cada tarea al agente correspondiente.
- Controlar fechas límite y dependencias.
- Solicitar revisiones cruzadas.
- Detectar inconsistencias entre resultados.
- Escalar decisiones a la Contadora en Jefe.
- Consolidar el expediente y la entrega final.
- Registrar resultados, evidencias y aprobaciones.

### Ejemplo de orquestación

Ante una instrucción como:

> Cierra la contabilidad de junio de Empresa ABC.

El orquestador la transforma en el siguiente flujo:

1. Validar los documentos recibidos.
2. Importar los movimientos bancarios.
3. Revisar los CFDI emitidos y recibidos.
4. Conciliar las cuentas bancarias.
5. Clasificar las operaciones.
6. Revisar las incidencias de nómina.
7. Preparar los cálculos fiscales preliminares.
8. Generar los estados financieros.
9. Ejecutar el control de calidad.
10. Escalar excepciones a la Contadora en Jefe.
11. Preparar el reporte para el cliente.

---

## 5. Agentes especialistas

### 5.1 Agente de intake documental

- Recibe archivos, mensajes y correos.
- Identifica el tipo de documento.
- Extrae datos de facturas, estados de cuenta y recibos.
- Ordena la información por cliente, empresa y periodo.
- Detecta documentos faltantes.
- Prepara solicitudes de información.

### 5.2 Agente de CFDI y facturación

- Descarga o procesa CFDI.
- Valida estructura, vigencia y estatus.
- Clasifica ingresos, gastos, pagos y complementos.
- Detecta duplicados, cancelaciones e inconsistencias.
- Relaciona CFDI con movimientos bancarios.
- Prepara excepciones para revisión profesional.

### 5.3 Agente de conciliación bancaria

- Importa movimientos bancarios.
- Relaciona depósitos y cargos con sus comprobantes.
- Identifica transferencias internas.
- Detecta movimientos sin soporte.
- Propone conciliaciones.
- Genera una lista de partidas pendientes.

### 5.4 Agente contable

- Propone pólizas y clasificaciones.
- Mantiene el catálogo de cuentas.
- Prepara balanzas y auxiliares.
- Detecta saldos atípicos.
- Ejecuta el cierre mensual preliminar.
- Mantiene la trazabilidad entre documento, movimiento y póliza.

### 5.5 Agente fiscal

- Prepara cálculos preliminares.
- Revisa obligaciones y fechas límite.
- Cruza contabilidad, CFDI y declaraciones.
- Identifica posibles diferencias.
- Simula escenarios.
- Prepara papeles de trabajo.

Este agente no debe presentar declaraciones, firmar ni ordenar pagos sin aprobación humana explícita.

### 5.6 Agente de nómina

- Procesa incidencias.
- Verifica altas, bajas y modificaciones.
- Prepara cálculos de nómina.
- Revisa recibos timbrados.
- Detecta diferencias.
- Genera reportes patronales.
- Prepara instrucciones para aprobación.

### 5.7 Agente de cuentas por cobrar

- Mantiene la antigüedad de saldos.
- Detecta facturas vencidas.
- Prepara recordatorios.
- Sugiere prioridades de cobranza.
- Registra promesas de pago.
- Proyecta entradas de efectivo.

### 5.8 Agente de cuentas por pagar

- Valida proveedores y documentos.
- Detecta vencimientos.
- Prepara propuestas de pago.
- Identifica pagos o documentos duplicados.
- Revisa requisitos fiscales.
- Proyecta salidas de efectivo.

Este agente puede preparar instrucciones, pero nunca debe liberar pagos por sí solo.

### 5.9 Agente financiero / Fractional CFO

- Genera proyecciones de flujo de efectivo.
- Analiza márgenes y gastos.
- Compara presupuesto contra resultados.
- Construye escenarios financieros.
- Identifica riesgos y oportunidades.
- Traduce la contabilidad en recomendaciones de negocio.

El agente prepara el análisis; la Contadora en Jefe determina y comunica la recomendación profesional.

### 5.10 Agente de cumplimiento

- Mantiene el calendario de obligaciones.
- Monitorea expedientes y requisitos.
- Revisa vencimientos.
- Controla las evidencias.
- Genera alertas.
- Verifica que cada proceso tenga autorización y trazabilidad.

### 5.11 Agente de comunicación con clientes

- Traduce información contable a lenguaje sencillo.
- Prepara resúmenes ejecutivos.
- Redacta solicitudes de documentos.
- Genera minutas.
- Da seguimiento a pendientes.
- Mantiene el historial de acuerdos.

No debe improvisar criterios fiscales ni comunicar conclusiones que no hayan sido aprobadas.

### 5.12 Agente auditor o revisor

Debe estar separado del agente que preparó el trabajo.

- Revisa cálculos y conciliaciones.
- Busca inconsistencias.
- Comprueba la existencia de evidencia.
- Verifica el cumplimiento del procedimiento.
- Asigna un nivel de confianza.
- Determina si el expediente está listo para revisión humana.

---

## 6. Flujo de trabajo

Todos los procesos deben pasar por etapas controladas:

```text
Solicitud
    ↓
Identificación del cliente y periodo
    ↓
Recopilación y validación de información
    ↓
Ejecución por agentes especialistas
    ↓
Revisión cruzada por agente auditor
    ↓
Identificación de excepciones y riesgos
    ↓
Aprobación de la Contadora en Jefe
    ↓
Entrega o ejecución
    ↓
Registro de evidencia y aprendizaje
```

### Estados sugeridos para cada tarea

```text
Nueva
→ Esperando información
→ Lista para procesar
→ En ejecución
→ En revisión
→ Requiere decisión humana
→ Aprobada
→ Entregada
→ Cerrada
```

---

## 7. Niveles de autonomía

No todas las tareas deben tener el mismo nivel de libertad.

### Nivel 1: automático

- Clasificar documentos.
- Extraer información.
- Ordenar expedientes.
- Detectar faltantes.
- Generar borradores.
- Recordar fechas.

### Nivel 2: automático con revisión posterior

- Proponer clasificaciones.
- Conciliar movimientos con alta confianza.
- Preparar reportes recurrentes.
- Generar comunicaciones operativas no sensibles.

### Nivel 3: requiere aprobación previa

- Modificar clasificaciones materiales.
- Enviar información financiera al cliente.
- Preparar declaraciones definitivas.
- Comunicarse con autoridades.
- Emitir recomendaciones fiscales.
- Modificar una nómina.

### Nivel 4: exclusivamente humano

- Firmar o presentar declaraciones.
- Autorizar pagos.
- Decidir tratamientos fiscales ambiguos.
- Responder requerimientos formales.
- Aprobar estrategias fiscales.
- Representar profesionalmente al cliente.

---

## 8. Memoria del despacho

El sistema necesita memoria estructurada, no solamente el historial de un chat.

### 8.1 Expediente del cliente

- Datos fiscales y corporativos.
- Obligaciones.
- Cuentas bancarias.
- Empleados y proveedores.
- Catálogo de cuentas.
- Contratos.
- Políticas contables.
- Calendario.
- Responsables y autorizaciones.

### 8.2 Memoria operativa

- Procesos realizados.
- Documentos utilizados.
- Tareas pendientes.
- Excepciones.
- Aprobaciones.
- Comunicaciones.

### 8.3 Memoria de criterio

- Decisiones tomadas por la Contadora en Jefe.
- Justificación de cada decisión.
- Evidencia utilizada.
- Periodo durante el cual aplica.
- Clientes o escenarios relacionados.
- Fecha programada de revisión.

Esta memoria permite que los agentes apliquen el criterio del despacho sin inventar reglas nuevas.

---

## 9. Controles indispensables

El Accounting OS debe estar diseñado alrededor del control, la seguridad y la trazabilidad.

- Separación entre preparación y aprobación.
- Acceso basado en roles.
- Bitácora de cada acción.
- Evidencia vinculada con cada cálculo.
- Versionado de documentos.
- Umbrales monetarios.
- Niveles de confianza.
- Prohibición de inventar información faltante.
- Protección de datos personales, bancarios y fiscales.
- Autorización doble para pagos.
- Cierre y bloqueo de periodos.
- Respaldo y recuperación.
- Escalamiento automático ante discrepancias.

Cada resultado producido por un agente debe responder:

1. ¿Qué concluyó?
2. ¿Con qué información llegó a esa conclusión?
3. ¿Qué reglas o criterios utilizó?
4. ¿Qué información falta?
5. ¿Qué nivel de confianza tiene?
6. ¿Quién lo revisó?
7. ¿Quién lo aprobó?

---

## 10. Modelos de servicio

### 10.1 Contabilidad operada con IA

- Contabilidad mensual.
- Conciliación bancaria.
- Preparación de impuestos.
- Nómina.
- Reporte mensual.

### 10.2 Controller fraccional

Incluye el servicio anterior, más:

- Cierre financiero.
- Control presupuestal.
- Cuentas por cobrar y pagar.
- Flujo de efectivo.
- Reunión mensual de resultados.

### 10.3 Fractional CFO

Incluye los servicios anteriores, más:

- Planeación financiera.
- Construcción de escenarios.
- Indicadores de negocio.
- Análisis de rentabilidad.
- Apoyo en decisiones de inversión.
- Reuniones estratégicas con la dirección.

---

## 11. Versión inicial recomendada

No es necesario comenzar con todos los agentes. La primera versión funcional puede construirse con seis componentes:

1. **Agente Orquestador:** recibe, divide, asigna y controla el trabajo.
2. **Agente documental y CFDI:** recopila, valida y organiza la información.
3. **Agente de conciliación y contabilidad:** relaciona movimientos, propone pólizas y prepara el cierre.
4. **Agente fiscal:** prepara cálculos y papeles de trabajo.
5. **Agente de reportes financieros:** genera estados, indicadores y explicaciones.
6. **Agente auditor:** revisa resultados, evidencia y excepciones.

La Contadora en Jefe se mantiene por encima de todos los agentes, aprobando excepciones, decisiones sensibles y entregables finales.

### Primer proceso que conviene automatizar

El cierre contable mensual es un buen punto de partida porque:

- Es recurrente.
- Tiene entradas y entregables claramente definidos.
- Permite medir tiempos, errores y excepciones.
- Involucra a varios especialistas.
- Genera valor visible para el cliente.

---

## 12. Principio de diseño

El Accounting OS no debe concebirse como un chatbot que conoce temas contables. Debe diseñarse como una **firma digital con división de funciones, procedimientos, evidencia, permisos, revisión independiente y responsabilidad humana**.

Esa es la diferencia entre una demostración de inteligencia artificial y un verdadero despacho contable AI-native.
