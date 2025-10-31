CREATE OR REPLACE VIEW empleadosapoyoproduccion AS
SELECT e.id, g.id AS idGrupo, g.nombre
FROM infraestructuracomun.empleados e
JOIN personal.gruposapoyoproduccion g ON e.idDepartamento = g.idDepartamento
WHERE e.idDepartamento IN (19, 12, 25, 4, 18, 5, 3, 24);

