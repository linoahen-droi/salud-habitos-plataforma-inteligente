# Dataset: hábitos de salud

`data/habitos_salud.csv` se genera automáticamente con `semilla=42` y 120 registros si no existe.

## Columnas

| Columna | Descripción |
|---|---|
| `id_persona` | Identificador único |
| `nombre`, `sexo`, `ocupacion` | Datos demográficos |
| `edad`, `altura`, `peso` | Datos antropométricos (altura en m) |
| `horas_sueno` | Horas de sueño diarias |
| `comidas_saludables` | Comidas saludables por día |
| `minutos_actividad` | Minutos de actividad física diarios |
| `litros_agua` | Litros de agua diarios |
| `horas_descanso` | Horas de descanso |
| `nivel_estres` | Estrés de 1 a 5 |
| `horas_pantalla` | Horas de pantalla |
| `tabaco`, `alcohol` | Consumo (True/False) |
| `dias_registrados`, `fecha` | Periodo observado |

El cargador sanea nulos, negativos y columnas faltantes, y registra cada ajuste en `ReporteCarga`.
