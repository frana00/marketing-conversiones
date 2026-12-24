# Del clic al cliente · Cómo se atribuye una venta

[Inicio](../README.md) · [SQL](../embudo.sql) · [Pruebas](../tests/test_analisis.py)

## Flujo de datos

```mermaid
flowchart LR
    A[eventos.csv] --> B[Una fila por sesión]
    B --> C[Conversión por sesión]
    D[crm.csv] --> C
    C --> E[Mes, campaña y página]
    F[pauta.csv] --> G[Embudo en SQLite]
    E --> G
    G --> H[Validación en pandas]
    H --> I[CSV y datos.js]
    I --> J[Panel y simulador]
```

Unir la pauta directamente a los eventos multiplicaría el gasto. Primero se identifican las sesiones únicas, después se incorporan las conversaciones y al final se une el resultado agregado con el gasto de cada segmento.

## Diccionario

| Archivo | Campos | Definición |
|---|---|---|
| pauta.csv | mes, campana, pagina | Clave conjunta. Mes del clic en formato AAAA-MM, estrategia publicitaria y página de destino. |
| pauta.csv | gasto, impresiones, clics | Inversión entera en CLP, veces que aparece el anuncio y clics publicitarios. |
| eventos.csv | sesion, mes, campana, pagina, evento | Identificador artificial, segmento de origen y evento clic_whatsapp. Se admite repetición dentro de la sesión. |
| crm.csv | sesion, dia_contacto, dia_venta, importe | Una conversación por sesión como máximo. Días desde el clic, entre 0 y 7 inclusive. Sin venta, dia_venta queda vacío e importe vale cero. |
| embudo.csv | eventos, whatsapp, conversaciones | Clics en el botón, sesiones únicas con clic y conversaciones que llegaron al CRM. |
| embudo.csv | clientes, ingresos | Sesiones con primera venta e ingresos atribuidos en CLP. |
| campanas.csv | costo_whatsapp, cpa, roas | Gasto dividido por sesiones con clic, gasto dividido por clientes e ingresos divididos por gasto. Los costos están en CLP y el retorno es un múltiplo. |

## Verificación

Con Python 3.11, instala `python3 -m pip install -r requirements.txt` y ejecuta `python3 -m unittest discover -s tests -v` en la raíz.

Las pruebas comparan las consultas con los dos CSV de salida y datos.js. Insertan un clic repetido en una copia temporal y exigen que solo aumente el contador de eventos. También comprueban que se rechacen gastos negativos, etapas imposibles, referencias inexistentes, importes incoherentes y fechas fuera de ventana.

GitHub Actions vuelve a ejecutar el generador con semilla fija y el análisis. Si hay diferencias, revisa los cambios de supuestos en simular.py y el alcance de las uniones antes de regenerar archivos. No hay conexión a plataformas publicitarias ni a un CRM real.

## Simulador

Para una transferencia T desde prospección hacia búsqueda, el cambio estimado de clientes es T / CPA de búsqueda menos T / CPA de prospección. Se recalculan ambos costos con el segmento filtrado. Una cifra decimal representa una expectativa. Se supone que el costo medio permanece constante y que todas las combinaciones tienen ventas.
