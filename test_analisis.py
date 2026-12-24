import unittest
from analizar import analizar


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
