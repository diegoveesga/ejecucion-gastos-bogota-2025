# Ejecución del Presupuesto Anual de Bogotá, cierre 2025

Herramienta visual interactiva que analiza la ejecución de gastos del Presupuesto Anual de Bogotá al cierre de la vigencia 2025, con énfasis en los cuatro tipos de gasto, las reservas presupuestales y la consolidación de la inversión por sector y entidad.

Para instrucciones paso a paso en Windows y Mac, abra el archivo **INSTRUCTIVO_DE_EJECUCION.pdf**.

## Contenido del proyecto

```
herramienta/
├── INSTRUCTIVO_DE_EJECUCION.pdf          instrucciones paso a paso para Windows y Mac
├── Nota_Tecnica_Ejecucion_Bogota_2025.pdf nota técnica de una página con los tres hallazgos
├── Codigo_Fuente_Completo.txt            todo el código del proyecto en un solo archivo de texto
├── Ejecucion_Gastos_Bogota_2025.html     sitio final con los datos, el archivo que se abre (se genera)
├── index.html                            redirección al sitio, requerida por GitHub Pages
├── datos/
│   ├── Base_Ejecucion_Bogota_2025.xlsx   base original de la SDH, sin modificar
│   ├── base_limpia.csv                   base depurada con indicadores (se genera)
│   └── resumen_validacion.txt            controles de calidad y totales (se genera)
├── scripts/
│   └── procesar_datos.py                 código de procesamiento en Python
├── sitio/
│   └── plantilla.html                    código del sitio (HTML, CSS y JavaScript)
├── requirements.txt
└── README.md
```

## Ver el sitio sin instalar nada

Abra `Ejecucion_Gastos_Bogota_2025.html` con doble clic.

## Regenerar el sitio desde los datos

Requiere Python 3.10 o superior. Ejecute los comandos desde la carpeta `herramienta`.

En Mac (Terminal)

```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/procesar_datos.py
open Ejecucion_Gastos_Bogota_2025.html
```

En Windows (símbolo del sistema)

```
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts\procesar_datos.py
start Ejecucion_Gastos_Bogota_2025.html
```

El script verifica que los totales cuadren con el Excel original y genera `Ejecucion_Gastos_Bogota_2025.html`.

## Publicar en GitHub Pages

1. Cree un repositorio público y suba todo el contenido de esta carpeta.
2. En Settings, Pages, elija Deploy from a branch, rama `main` y carpeta `/ (root)`.
3. El sitio queda disponible en `usuario.github.io/nombre-del-repositorio`.

## Indicadores

| Indicador | Cálculo | Lectura |
|---|---|---|
| Ejecución por compromisos | Compromisos / Disponible | Qué tanto del presupuesto quedó amparado con registro presupuestal |
| Giro sobre el disponible | Giros / Disponible | Ejecución efectiva de caja |
| Consolidación | Giros / Compromisos | Qué parte de lo comprometido se convirtió en pago |
| Reserva presupuestal | Compromisos − Giros | Lo que pasa a pagarse en la vigencia siguiente |
| Sin comprometer | Disponible − Compromisos | Saldo que fenece por el principio de anualidad |
| Modificaciones netas | Disponible − Inicial | Ajustes al presupuesto durante el año |

## Decisiones de procesamiento

- Los porcentajes se recalculan desde los valores y no se usan las columnas de porcentaje del archivo, una de las cuales viene como texto.
- Se corrige "Administración Centrral" por "Administración Central".
- Diez registros con todos los valores en cero se conservan en la base limpia y se excluyen de las gráficas.
- Los nombres de entidades y sectores se normalizan a formato de nombre propio.

## Limitaciones

- La base incluye solo 2025 en pesos corrientes, por lo que no hay comparaciones en términos reales ni series históricas.
- No incluye ingresos, así que no es posible calcular los indicadores de la Ley 617 de 2000 ni los de capacidad de pago de la Ley 358 de 1997.
- Las transferencias pueden ser recursos que ejecuta otra entidad o fondo. Al sumarlas con el gasto de quien las recibe puede haber doble contabilización.

## Marco normativo de referencia

Estatuto Orgánico del Presupuesto Distrital (Decreto 714 de 1996) y su reglamentación (Decreto 777 de 2019), Decreto Ley 1421 de 1993, Decreto 111 de 1996, Ley 819 de 2003 y Ley 617 de 2000.

## Declaración de uso de inteligencia artificial

En la elaboración de esta herramienta se utilizó inteligencia artificial generativa (Claude, de Anthropic) como apoyo en la construcción técnica del sitio (código de procesamiento, diseño y visualizaciones), en la organización de los contenidos y en la redacción de los textos.

Las ideas, el análisis, el criterio para desglosar las cifras y la normativa aplicada fueron aportados por el aspirante, incluidos el enfoque de lo general a lo particular, la selección de los ejes de análisis (tipos de gasto, reservas presupuestales y consolidación de la inversión), la selección de los hallazgos, la validación de la consistencia de los datos y la identificación e interpretación de las normas presupuestales pertinentes. Todas las cifras se calculan de forma reproducible con el código incluido, y el aspirante revisó los resultados y asume la responsabilidad por su contenido.
