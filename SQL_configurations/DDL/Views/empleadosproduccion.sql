CREATE OR REPLACE VIEW personal.empleadosproduccion AS
SELECT 
  e.id,
  e.idDepartamento,
  e.nombre,
  e.apellido_1,
  e.apellido_2,
  e.dni,
  e.baja,
  gp.id AS idGrupoProduccion,
  gp.nombre AS nombreGrupoProduccion
FROM infraestructuracomun.empleados e
LEFT JOIN (
    SELECT 
      rcp1.idDepartamento,
      rcp1.codigoSAP
    FROM personal.responsablecontrolproduccion rcp1
    JOIN (
        SELECT idDepartamento, MIN(codigoSAP) AS codigoSAP_min
        FROM personal.responsablecontrolproduccion
        GROUP BY idDepartamento
    ) rcp2 ON rcp1.idDepartamento = rcp2.idDepartamento AND rcp1.codigoSAP = rcp2.codigoSAP_min
) rcp ON e.idDepartamento = rcp.idDepartamento
LEFT JOIN personal.gruposproduccion gp ON rcp.codigoSAP = gp.idResponsableControlProduccion
WHERE e.idDepartamento IN (16, 1, 2, 31, 23);
