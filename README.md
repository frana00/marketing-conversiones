# Del clic al cliente · Marketing digital

[![Calidad de datos](https://github.com/frana00/marketing-conversiones/actions/workflows/calidad.yml/badge.svg?branch=main)](https://github.com/frana00/marketing-conversiones/actions/workflows/calidad.yml) · [Arquitectura y diccionario](docs/guia.md) · [Pruebas](tests/)

**¿Qué campaña conviene potenciar si la meta es conseguir clientes?** En este caso de limpieza a domicilio, prospección consigue el clic en WhatsApp más barato. Sin embargo, adquirir un cliente por esa vía cuesta **$45.000**, el triple que en búsqueda.

**[Explorar el dashboard](https://frana00.github.io/marketing-conversiones/)** · [Python y pandas](analizar.py) · [Consultas SQL](embudo.sql) · [Resultados por campaña](campanas.csv)

[![Panel de marketing digital con datos simulados de abril a junio de 2026. Se invirtieron 1.200.000 pesos y se obtuvieron 62 clientes nuevos.](panel.png)](https://frana00.github.io/marketing-conversiones/)

> Simulación en pesos chilenos, abril a junio de 2026. Todos los registros son ficticios. Los volúmenes se diseñaron para ilustrar cómo la elección del indicador cambia una decisión de presupuesto.

## Qué cambia cuando se mide la venta

La inversión de $1.200.000 generó 3.950 clics en anuncios. El sitio registró 906 clics en WhatsApp, pero 116 fueron repeticiones dentro de la misma sesión. De las **790 sesiones** que abrieron WhatsApp, **360** tuvieron una conversación registrada en el CRM y **62** terminaron en una primera venta.

| Campaña | Inversión | Sesiones con clic en WhatsApp | Conversaciones | Clientes | Costo por cliente | ROAS |
|---|---:|---:|---:|---:|---:|---:|
| Prospección | $450.000 | 450 | 140 | 10 | $45.000 | 1,18× |
| Búsqueda | $600.000 | 240 | 157 | 40 | $15.000 | 4,36× |
| Remarketing | $150.000 | 100 | 63 | 12 | $12.500 | 5,15× |

**La primera pérdida que investigaría está entre el clic y la conversación.** En prospección, solo el 31,1 % de las sesiones con clic en WhatsApp llegó a una conversación. En búsqueda fue el 65,4 %. Revisaría si el anuncio y la página comunican el mismo servicio, cobertura y precio. También comprobaría si hay mensajes que el CRM no logra asociar a una sesión.

**Página de destino.** Con $600.000 y 1.975 clics publicitarios por página, la página general obtuvo 423 sesiones con clic en WhatsApp y 22 clientes. La de cotización obtuvo menos sesiones con clic (367) y más clientes (40). Para evaluar el efecto de la página propondría repartir el tráfico al azar dentro de cada campaña y medir primeras ventas por sesión durante la misma ventana de atribución.

## Qué probaría con el presupuesto

En el panel, alterna entre **Clic WhatsApp** y **Cliente**. Luego mueve el simulador al **10 %**. Transferir $45.000 de prospección a búsqueda equivale a perder una venta y ganar tres si se mantienen los costos medios. Con ese supuesto se pasa de 62 a 64 clientes con el mismo gasto.

Trataría el resultado como una hipótesis. Mantendría remarketing estable al inicio porque trabaja con una audiencia ya interesada y su volumen puede ser limitado. Antes de ampliar la prueba mediría el costo de cada cliente adicional y su margen. El ROAS de 3,26× mide ingresos atribuidos sobre inversión publicitaria. Para determinar rentabilidad faltan los costos del servicio.

## Datos y atribución

| Archivo | Unidad | Uso |
|---|---|---|
| [pauta.csv](pauta.csv) | Mes, campaña y página | Gasto, impresiones y clics publicitarios |
| [eventos.csv](eventos.csv) | Evento web | Permite identificar clics repetidos por sesión |
| [crm.csv](crm.csv) | Conversación | Días desde el clic hasta el contacto y la primera venta, importe en CLP |
| [embudo.csv](embudo.csv) | Mes, campaña y página | Resultado del cruce y fuente del panel |

Cada clic publicitario representa una sesión. Se usa un identificador sintético común a web y CRM. Una sesión puede generar varios eventos, una conversación y hasta una primera venta. Se consideran cohortes del mes del clic, con seguimiento completo desde el día 0 hasta el día 7 inclusive. Un día de venta vacío indica que no hubo compra en esa ventana. No se modelan visitas entre dispositivos, clientes recurrentes ni atribución multicanal.

SQL agrupa los eventos por sesión antes de unirlos al CRM. Después suma los resultados al nivel de la pauta para que una conversación adicional no duplique el gasto. El panel recalcula cada indicador a partir de los totales filtrados.

- **CTR** = clics publicitarios / impresiones.
- **CPC** = gasto / clics publicitarios.
- **CPA** = gasto / clientes nuevos.
- **ROAS** = ingresos atribuidos / gasto.

## Reproducir

Con Python 3.10 o superior, desde la raíz del proyecto:

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 simular.py
python3 analizar.py
python3 -m unittest
```

El generador usa una semilla fija y supuestos explícitos por segmento. El análisis compara los totales de entrada y salida, comprueba la secuencia de conversión y valida claves y ventanas. Abre index.html para explorar el resultado sin servidor. El panel está hecho con JavaScript, HTML y CSS y funciona con los segmentos simulados, todos con ventas positivas.
