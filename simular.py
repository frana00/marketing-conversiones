"""Escenario didáctico. Todas las observaciones son artificiales."""
import csv
from pathlib import Path
from random import Random

RUTA = Path(__file__).parent
# Sesiones con clic en WhatsApp, conversaciones y primeras ventas.
SUPUESTOS = {
    'Prospección': [(71,18,1),(59,23,2),(78,20,1),(66,25,2),(94,23,1),(82,31,3)],
    'Búsqueda': [(37,20,4),(34,26,7),(43,24,5),(39,29,8),(47,26,6),(40,32,10)],
    'Remarketing': [(15,8,1),(14,10,2),(16,9,1),(15,12,3),(22,11,2),(18,13,3)]
}


def simular():
    rng = Random(51)
    with (RUTA/'eventos.csv').open('w',newline='') as web, (RUTA/'crm.csv').open('w',newline='') as crm:
        eventos, contactos = csv.writer(web), csv.writer(crm)
        eventos.writerow(['sesion','mes','campana','pagina','evento'])
        contactos.writerow(['sesion','dia_contacto','dia_venta','importe'])
        for codigo,(nombre,grupos) in enumerate(SUPUESTOS.items()):
            for i,(clics,chats,ventas) in enumerate(grupos):
                mes = f'2026-0{4+i//2}'
                pagina = ['General','Cotización'][i%2]
                for n in range(clics):
                    clave = f'S{codigo}{i}{n:03}'
                    for _ in range(1 + int(rng.random() < .16)):
                        eventos.writerow([clave,mes,nombre,pagina,'clic_whatsapp'])
                    if n < chats:
                        dia = rng.randint(0,2)
                        cierre = rng.randint(dia,7) if n < ventas else None
                        monto = rng.choice([35000,49000,65000,85000]) if cierre is not None else 0
                        contactos.writerow([clave,dia,cierre,monto])


if __name__ == '__main__':
    simular()
