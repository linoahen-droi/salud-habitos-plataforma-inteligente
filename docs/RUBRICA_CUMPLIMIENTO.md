# Cumplimiento de las rúbricas enviadas por el profesor

## Rúbrica general (imágenes 1 y 2)

| Criterio | Nivel sobresaliente | Evidencia en el proyecto |
|---|---|---|
| 1. Comprensión del problema y análisis de requisitos | Comprensión profunda, análisis de requisitos, casos de borde | `docs/ANALISIS_Y_DISENO.md`: 9 requisitos funcionales y 9 casos de borde documentados. |
| 2. Diseño y selección de paradigma/lenguaje | Diseño coherente, justificación de paradigmas en lenguaje apropiado y resolución clara del problema | `docs/ANALISIS_Y_DISENO.md` sección 2: tabla POO / Funcional / Lógico / Estructuras con justificación. |
| 3. Implementación del código (correctitud y estilo) | Código correcto, eficiente, robusto, legible | `src/` con anotaciones de tipos, `dataclasses`, docstrings, nombres descriptivos y saneamiento centralizado. |
| 4. Aplicación de conceptos del curso | Integra paradigmas, estructuras y manejo de datos | `src/paradigmas/funcional.py`, `logico.py`, `pedidos.py`; Pandas y NumPy en `src/analisis/`. |
| 5. Pruebas y depuración | Pruebas exhaustivas que cubren casos de borde | 19 pruebas pytest en `tests/`; `AppTest` para Streamlit y ventana real para Tkinter. |
| 6. Documentación y presentación | Documentación completa, clara, profesional | README, `GUIA_CODIGO.md`, `INFORME_FINAL.md`, `GUIA_PARA_AMIGOS.md` y panel web con pestaña "¿Qué significa?". |

> El análisis incluye el planteamiento del problema, los requisitos y los casos de borde, no solo una lista de funcionalidades.

## Rúbrica específica de funciones (imagen 3)

| Criterio | Función esperada | Implementación | Prueba |
|---|---|---|---|
| Cálculo de total pagado | `calcularTotalPagado` multiplica cantidad por precio y suma | `src/paradigmas/pedidos.py` con `reduce` anidado | `test_funciones_rubrica_pedidos` |
| Firmado por producto | `firmarProducto` devuelve lista de productos que coinciden con el nombre | `filter` con `lower()` | `test_funciones_rubrica_pedidos` |
| Aplicación de descuento | `aplicarDescuento` aplica descuento cuando cantidad > 2 y devuelve `Pedido` | `dataclasses.replace` sobre cada producto | `test_funciones_rubrica_pedidos` |
| Obtención de nombres de clientes | `obtenerNombresCliente` devuelve lista de nombres | `map` sobre `pedido.cliente.nombre` | `test_funciones_rubrica_pedidos` |
| Claridad y estructura | Código legible, variables descriptivas, indentación | Docstrings y alias snake_case | Revisión en `docs/GUIA_CODIGO.md` |

## Imagen 4 — Estructura en Visual Studio Code

La carpeta quedó organizada en `.vscode`, `data`, `docs`, `output`, `src`, `tests` y los archivos raíz. Los archivos `.vscode/launch.json` y `.vscode/settings.json` permiten ejecutar y depurar con **F5** las cuatro formas de uso (consola, menú, Streamlit, Tkinter y pytest).

---

## Cómo defender la entrega

1. Abrir `docs/ANALISIS_Y_DISENO.md` y explicar problema → requisitos → casos de borde → paradigmas.
2. Abrir `docs/GUIA_CODIGO.md` y recorrer el código en el orden de las secciones.
3. Mostrar la pestaña **"¿Qué significa?"** del panel: contiene el glosario y las cuatro funciones de pedidos.
4. Ejecutar `python -m pytest -v tests` en vivo: 19 pruebas en verde.
5. Ejecutar `python main.py --auto` y mostrar los gráficos y reportes generados.
