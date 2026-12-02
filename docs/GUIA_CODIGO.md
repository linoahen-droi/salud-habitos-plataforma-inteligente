# Guía de explicación del código

Este documento explica **qué hace cada parte del sistema y por qué**. Está escrito para que el docente pueda seguir el razonamiento sin abrir cada archivo.

---

## 1. Estructura general

```
main.py                 → consola (modo automático y menú)
app_streamlit.py        → plataforma web con login, panel y asistente
app_tkinter.py          → aplicación de escritorio
src/modelos/            → entidades POO del dominio
src/paradigmas/         → funcional, lógico y estructuras de datos (pedidos)
src/analisis/           → Pandas, NumPy, recomendador y asistente
src/datos/              → carga y saneamiento del CSV
src/auth/               → login y registro con PBKDF2
src/visualizacion/      → gráficos y reportes
tests/                  → 19 pruebas automatizadas
```

---

## 2. Modelo de dominio (`src/modelos/persona.py`)

**¿Qué hace?** Define los objetos del problema. `Persona` guarda datos antropométricos y un `RegistroDiario` con los 7 hábitos. `__post_init__` acota valores inválidos (por ejemplo, una altura negativa se convierte en 0.5 m), garantizando que ningún cálculo posterior reciba datos corruptos.

**Propiedades importantes**
- `imc`: `peso / altura²`. Es una propiedad calculada, no un campo almacenado: siempre refleja cambios de peso o altura.
- `categoria_imc`: clasifica con umbrales de la OMS usando `if/elif/else`.
- `porcentaje_meta(clave)`: compara el valor del hábito con su meta. Para **estrés** y **pantallas** invierte la lógica (menos es mejor).
- `puntaje_habitos()`: promedio **ponderado** de los 7 porcentajes. El peso de cada hábito está en `METAS_HABITO` (el sueño pesa 1.3 porque es crítico).

**PortafolioPersonas** es un contenedor POO: `agregar()`, `personas` (copia de la lista), `total()` y `buscar_por_id()`.

---

## 3. Carga y saneamiento (`src/datos/cargador.py`)

`generar_dataset_ejemplo()` usa `numpy.random.default_rng(42)` para crear datos reproducibles. Incluye perfiles saludables cada 9 registros y casos de borde en los índices 7 y 15.

`cargar_csv_salud()` realiza cuatro pasos:
1. Verifica que el archivo exista y no esté vacío.
2. Complete columnas ausentes con valores seguros.
3. Convierte a numérico con `pd.to_numeric(errors="coerce")`, cuenta nulos, rellena y recorta negativos con `clip(lower=0)`.
4. Construye un `PortafolioPersonas` a partir de cada fila, devolviendo también un `ReporteCarga`.

> El mismo DataFrame y el mismo portafolio alimentan todas las interfaces: la lógica financiera **no se duplica**.

---

## 4. Paradigma funcional (`src/paradigmas/funcional.py`)

Los predicados son `lambda` reutilizables: `sueno_insuficiente`, `actividad_baja`, `hidratacion_baja`, `estres_alto`, `pantallas_altas`.

- `filtrar_personas()` usa `filter`.
- `transformar_personas()` usa `map`.
- `calcular_resumen_reduce()` convierte cada persona en una tupla con `map` y acumula con `functools.reduce`.
- `componer()` encadena funciones con `reduce`.
- `extraer_top_habitos()` combina `filter` + `sorted` + `map`.

**¿Por qué funciones puras?** No modifican las `Persona` originales: siempre devuelven listas nuevas. Esto facilita las pruebas y evita efectos colaterales en el panel.

---

## 5. Paradigma lógico (`src/paradigmas/logico.py`)

`extraer_hechos()` convierte una persona en un objeto inmutable `HechosSalud`. `ReglaLogica` guarda tres funciones: `condicion` (booleana), `generar_mensaje` y `impacto_puntos`.

`MotorInferenciaSalud.diagnosticar()` recorre las reglas y crea una `Recomendacion` para cada condición verdadera (**encadenamiento hacia adelante**). Si ninguna se cumple, emite `R00`. Las reglas van de `R01` (sueño) a `R09` (equilibrio).

---

## 6. Estructuras de datos: rúbrica de pedidos (`src/paradigmas/pedidos.py`)

Cumple la tercera imagen de la rúbrica:

| Función de la rúbrica | Qué hace | Implementación |
|---|---|---|
| `calcularTotalPagado` | Suma `precio × cantidad` de todos los pedidos | `reduce` anidado sobre `Pedido.productos` |
| `firmarProducto` | Devuelve los productos cuyo nombre coincide | `filter` con comparación en minúsculas |
| `aplicarDescuento` | Aplica descuento si `cantidad > 2` y devuelve un **nuevo** `Pedido` | `dataclasses.replace` |
| `obtenerNombresCliente` | Devuelve los nombres de los clientes | `map` sobre `pedido.cliente.nombre` |

Se mantienen los nombres camelCase de la rúbrica y se añaden alias snake_case. `Producto.subtotal` es una propiedad calculada. Las clases son `frozen=True`: inmutables.

---

## 7. Analítica (`src/analisis/`)

- **`procesador_pd.py`**: `enriquecer_dataframe()` crea columnas derivadas con `apply(lambda ...)` y operaciones vectorizadas; `resumen_por_ocupacion()` usa `groupby`.
- **`estadisticas_np.py`**: `calcular_metricas_salud()` usa `np.mean`, `np.median`, `np.percentile` y `np.corrcoef` con protección contra desviación nula. `proyectar_mejora()` usa `np.arange`.
- **`recomendador.py`**: `calcular_riesgo()` pondera 8 factores acotados; `detectar_anomalias()` usa IQR con respaldo de desviación estándar; `generar_plan()` ordena acciones por impacto.
- **`asistente.py`**: `responder()` clasifica la pregunta por palabras clave y construye la respuesta con los datos reales del panel; la voz se reproduce en el navegador con `SpeechSynthesisUtterance`.

---

## 8. Interfaces

- **Streamlit**: `main()` decide entre `_pantalla_login()` y `_panel()` según `st.session_state["usuario_sesion"]`. El panel tiene 8 pestañas y usa gráficos Altair interactivos.
- **Tkinter**: `AplicacionTk` construye un `Notebook` con resumen, tablas (`Treeview`) y simulador.
- **Consola**: `main.py --auto` ejecuta todo el pipeline; sin argumentos muestra un menú `while True`.

---

## 9. Pruebas

Cada módulo tiene pruebas que validan el cálculo correcto y los casos de borde. Las interfaces se prueban con `AppTest` de Streamlit y creando la ventana Tkinter sin `mainloop`.
