import unittest
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd
from analizar import analizar, RUTA


class Control(unittest.TestCase):
    def setUp(self):
        self.datos, self.resumen = analizar()

    def test_totales(self):
        self.assertEqual(len(self.datos),18)
        self.assertEqual(self.datos[['gasto','clics','eventos','whatsapp','conversaciones','clientes','ingresos']].sum().tolist(),
                         [1200000,3950,906,790,360,62,3916000])

    def test_objetivos(self):
        df = self.resumen.set_index('campana')
        self.assertEqual(df.cpa.idxmin(),'Remarketing')
        self.assertEqual(df.costo_whatsapp.idxmin(),'Prospección')
        self.assertEqual(df.loc['Búsqueda','cpa'],15000)
        self.assertEqual(df.loc['Prospección','cpa'],45000)

    def test_paginas(self):
        paginas = self.datos.groupby('pagina').sum(numeric_only=True)
        self.assertEqual(paginas.clientes.to_dict(),{'General':22,'Cotización':40})
        self.assertTrue((paginas.gasto==600000).all())
        self.assertTrue((self.datos.clientes>0).all())

    def test_archivos_publicados(self):
        for nombre, esperado in [('embudo',self.datos), ('campanas',self.resumen)]:
            pd.testing.assert_frame_equal(pd.read_csv(RUTA / f'{nombre}.csv'), esperado)
        js = (RUTA/'datos.js').read_text().removeprefix('const datos = ').strip().rstrip(';')
        self.assertEqual(json.loads(js), self.datos.to_dict('records'))

    def test_clic_repetido_no_duplica_ventas(self):
        with TemporaryDirectory() as carpeta:
            ruta = Path(carpeta)
            for nombre in ['eventos.csv','pauta.csv','crm.csv']:
                (ruta/nombre).write_bytes((RUTA/nombre).read_bytes())
            with (ruta/'eventos.csv').open('a') as f:
                f.write((RUTA/'eventos.csv').read_text().splitlines()[1]+'\n')
            datos,resumen = analizar(ruta)
            self.assertEqual(datos.eventos.sum(), 907)
            pd.testing.assert_frame_equal(resumen, self.resumen)

    def test_rechaza_datos_invalidos(self):
        for archivo, campo, valor, mensaje in [
            ('pauta','gasto',-1,'negativos'),
            ('pauta','clics',1,'Secuencia'),
            ('crm','sesion','desconocida','sin sesión'),
            ('crm','dia_venta',8,'Venta fuera'),
            ('crm','dia_contacto',-1,'Contacto fuera'),
            ('crm','importe',0,'Importe incompatible')
        ]:
            with self.subTest(campo=campo), TemporaryDirectory() as carpeta:
                ruta = Path(carpeta)
                for nombre in ['eventos.csv','pauta.csv','crm.csv']:
                    (ruta/nombre).write_bytes((RUTA/nombre).read_bytes())
                destino = ruta/f'{archivo}.csv'
                df = pd.read_csv(destino)
                df.loc[0,campo] = valor
                df.to_csv(destino,index=False)
                with self.assertRaisesRegex(ValueError, mensaje):
                    analizar(ruta)
