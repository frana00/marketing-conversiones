"""Genera los archivos del panel a partir de los tres CSV simulados."""
import sqlite3
from pathlib import Path
import pandas as pd

RUTA = Path(__file__).parent
GRUPO = ['mes','campana','pagina']


def analizar(ruta=RUTA):
    pauta, web, crm = [pd.read_csv(ruta / f'{nombre}.csv') for nombre in ('pauta','eventos','crm')]
    if (pauta.isna().any().any() or web.isna().any().any()
            or crm.drop(columns='dia_venta').isna().any().any()):
        raise ValueError('Falta un dato obligatorio')
    if (pauta[['gasto','impresiones','clics']] < 0).any().any():
        raise ValueError('Pauta con valores negativos')
    if not crm.dia_contacto.between(0,7).all():
        raise ValueError('Contacto fuera de la ventana')
    ventas = crm.dia_venta.notna()
    if crm.loc[ventas,'importe'].le(0).any() or crm.loc[~ventas,'importe'].ne(0).any():
        raise ValueError('Importe incompatible con el estado de venta')
    if pauta.duplicated(GRUPO).any() or crm.sesion.duplicated().any():
        raise ValueError('Se duplicó una clave de pauta o del CRM')
    if web.drop_duplicates(['sesion']+GRUPO).sesion.duplicated().any():
        raise ValueError('Sesión con varias fuentes')
    if not crm.sesion.isin(web.sesion).all():
        raise ValueError('Conversaciones sin sesión de origen')
    if not (crm.dia_venta.isna() | crm.dia_venta.between(crm.dia_contacto,7)).all():
        raise ValueError('Venta fuera de la ventana simulada')
    with sqlite3.connect(':memory:') as db:
        for nombre, tabla in [('pauta',pauta),('web',web),('crm',crm)]:
            tabla.to_sql(nombre,db,index=False)
        db.executescript((RUTA/'embudo.sql').read_text())
        datos = pd.read_sql('SELECT * FROM embudo',db)
        resumen = pd.read_sql('SELECT * FROM comparacion',db)
    etapas = datos[['impresiones','clics','whatsapp','conversaciones','clientes']]
    if etapas.diff(axis=1).gt(0).any().any() or etapas.lt(0).any().any():
        raise ValueError('Secuencia de conversión inconsistente')
    origen = [pauta.gasto.sum(),len(web),web.sesion.nunique(),len(crm),crm.dia_venta.count(),crm.importe.sum()]
    salida = datos[['gasto','eventos','whatsapp','conversaciones','clientes','ingresos']].sum().tolist()
    if salida != origen:
        raise ValueError('Los totales no coinciden con el origen')
    return datos,resumen


if __name__ == '__main__':
    datos,resumen = analizar()
    datos.to_csv(RUTA/'embudo.csv',index=False)
    resumen.to_csv(RUTA/'campanas.csv',index=False)
    (RUTA/'datos.js').write_text('const datos = '+datos.to_json(orient='records',force_ascii=False,indent=2)+';\n')
    print(resumen.to_string(index=False))
    print(datos.groupby('pagina').sum(numeric_only=True).to_string())
