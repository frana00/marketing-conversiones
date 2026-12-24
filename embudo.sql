-- Una sesión puede generar varios clics en WhatsApp.
-- Primero reducimos los eventos a una fila por sesión.
CREATE VIEW sesiones AS
SELECT sesion, mes, campana, pagina, COUNT(*) AS eventos
FROM web WHERE evento = 'clic_whatsapp'
GROUP BY sesion, mes, campana, pagina;

-- Atribución por sesión de origen. Día 0 = día del clic.
CREATE VIEW resultados AS
SELECT s.mes, s.campana, s.pagina, SUM(s.eventos) AS eventos,
       COUNT(*) AS whatsapp, COUNT(c.sesion) AS conversaciones,
       COUNT(c.dia_venta) AS clientes,
       SUM(CASE WHEN c.dia_venta IS NOT NULL THEN c.importe ELSE 0 END) AS ingresos
FROM sesiones s LEFT JOIN crm c ON s.sesion=c.sesion AND c.dia_contacto BETWEEN 0 AND 7
GROUP BY s.mes, s.campana, s.pagina;

-- Unir la inversión después de agregar para evitar multiplicar el gasto.
CREATE VIEW embudo AS
SELECT p.*, COALESCE(r.eventos,0) AS eventos, COALESCE(r.whatsapp,0) AS whatsapp,
       COALESCE(r.conversaciones,0) AS conversaciones, COALESCE(r.clientes,0) AS clientes,
       COALESCE(r.ingresos,0) AS ingresos
FROM pauta p LEFT JOIN resultados r USING(mes,campana,pagina);

CREATE VIEW comparacion AS
SELECT campana, SUM(gasto) AS gasto, SUM(whatsapp) AS whatsapp,
       SUM(conversaciones) AS conversaciones, SUM(clientes) AS clientes,
       ROUND(1.0*SUM(gasto)/NULLIF(SUM(whatsapp),0)) AS costo_whatsapp,
       ROUND(1.0*SUM(gasto)/NULLIF(SUM(clientes),0)) AS cpa,
       ROUND(1.0*SUM(ingresos)/NULLIF(SUM(gasto),0),2) AS roas
FROM embudo GROUP BY campana ORDER BY cpa;
