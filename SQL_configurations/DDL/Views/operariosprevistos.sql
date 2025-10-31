-- Vista para calcular operarios previstos por fecha, máquina y turno
-- Relaciona infocalendario_formateado (infraestructuracomun) con operariosxturno (personal)
-- VERSIÓN ACTUALIZADA: Incluye información de roles (id_rol y nombre_rol)
-- Fecha actualización: Diciembre 2024

CREATE OR REPLACE VIEW personal.operariosprevistos AS
SELECT 
    ic.Semana,
    s.semana_id as semana_id,
    ic.FECHA as fecha,
    ic.Turno as turno,
    m.id as idMaquina,
    m.nombre as nombreMaquina,
    ot.id_rol as idRol,
    ot.nombre_rol as nombreRol,
    -- ✅ LECTURA DIRECTA de valores del calendario (0, 8, etc.)
    -- Basado en NEW_CONVERSION_MAQUINA_ID: lee exactamente el valor en la celda
    CASE 
        -- Máquinas REB - Lectura directa del valor (0 o 8)
        WHEN CAST(m.id AS CHAR) = '111' THEN ic.`REB-Muller (111)`
        WHEN CAST(m.id AS CHAR) = '115' THEN ic.`REB-Kampf (115)`
        WHEN CAST(m.id AS CHAR) = '124' THEN ic.`REB-3 Comexi (124)`
        
        -- Máquinas IMP - Lectura directa del valor (0 o 8)
        WHEN CAST(m.id AS CHAR) = 'I115' THEN ic.`IMP-Miraflex (I115)`
        WHEN CAST(m.id AS CHAR) = 'I116' THEN ic.`IMP-Novoflex (I116)`
        WHEN CAST(m.id AS CHAR) = 'I113' THEN ic.`IMP-Astraflex 10 (I113)`
        WHEN CAST(m.id AS CHAR) = 'I114' THEN ic.`IMP-Astraflex 8 (I114)`
        
        -- Máquinas LAM - Lectura directa del valor (0 o 8)
        WHEN CAST(m.id AS CHAR) = '116' THEN ic.`LAM-Simplex (116)`
        WHEN CAST(m.id AS CHAR) = '117' THEN ic.`LAM-Combi (117)`
        WHEN CAST(m.id AS CHAR) = '121' THEN ic.`LAM-Bobst (121)`
        WHEN CAST(m.id AS CHAR) = '126' THEN ic.`LAM-4 SuperCombi 5000 (126)`
        
        -- Máquinas CZF - Lectura directa del valor (0 o 8)
        WHEN CAST(m.id AS CHAR) = '118' THEN ic.`CZF-Baumer 1 (118)`
        WHEN CAST(m.id AS CHAR) = '119' THEN ic.`CZF-Totani 1 (119)`
        WHEN CAST(m.id AS CHAR) = '120' THEN ic.`CZF-Baumer 2 (120)`
        WHEN CAST(m.id AS CHAR) = '122' THEN ic.`CZF-Totani 2 (122)`
        WHEN CAST(m.id AS CHAR) = '123' THEN ic.`CZF-Baumer 3 (123)`
        WHEN CAST(m.id AS CHAR) = '125' THEN ic.`CZF-Totani 3 (125)`
        
        -- Máquinas CZM - Lectura directa del valor (0 o 8)
        WHEN CAST(m.id AS CHAR) = 'C205' THEN ic.`CZM-Maq.205 (C205)`
        WHEN CAST(m.id AS CHAR) = 'C210' THEN ic.`CZM-Maq.210 (C210)`
        WHEN CAST(m.id AS CHAR) = 'C215' THEN ic.`CZM-Maq.215 (C215)`
        WHEN CAST(m.id AS CHAR) = 'C218' THEN ic.`CZM-Maq.218 (C218)`
        WHEN CAST(m.id AS CHAR) = 'C220' THEN ic.`CZM-Maq.220 (C220)`
        
        -- Máquinas EXT - Lectura directa del valor (0 o 8)
        WHEN CAST(m.id AS CHAR) = '501' THEN ic.`EXT-Kirion (501)`
        WHEN CAST(m.id AS CHAR) = '504' THEN ic.`EXT-Varex 1 (504)`
        WHEN CAST(m.id AS CHAR) = '505' THEN ic.`EXT -Varex 2  (505)`
        WHEN CAST(m.id AS CHAR) = '507' THEN ic.`EXT-Varex 3 (507)`
        
        ELSE 0
    END as horasPlanificadas,
    -- ✅ NUEVO: Operarios = 0 cuando horas planificadas = 0
    CASE 
        WHEN (
            CASE 
                -- Mismo mapeo que horasPlanificadas para consistencia
                WHEN CAST(m.id AS CHAR) = '111' THEN ic.`REB-Muller (111)`
                WHEN CAST(m.id AS CHAR) = '115' THEN ic.`REB-Kampf (115)`
                WHEN CAST(m.id AS CHAR) = '124' THEN ic.`REB-3 Comexi (124)`
                WHEN CAST(m.id AS CHAR) = 'I115' THEN ic.`IMP-Miraflex (I115)`
                WHEN CAST(m.id AS CHAR) = 'I116' THEN ic.`IMP-Novoflex (I116)`
                WHEN CAST(m.id AS CHAR) = 'I113' THEN ic.`IMP-Astraflex 10 (I113)`
                WHEN CAST(m.id AS CHAR) = 'I114' THEN ic.`IMP-Astraflex 8 (I114)`
                WHEN CAST(m.id AS CHAR) = '116' THEN ic.`LAM-Simplex (116)`
                WHEN CAST(m.id AS CHAR) = '117' THEN ic.`LAM-Combi (117)`
                WHEN CAST(m.id AS CHAR) = '121' THEN ic.`LAM-Bobst (121)`
                WHEN CAST(m.id AS CHAR) = '126' THEN ic.`LAM-4 SuperCombi 5000 (126)`
                WHEN CAST(m.id AS CHAR) = '118' THEN ic.`CZF-Baumer 1 (118)`
                WHEN CAST(m.id AS CHAR) = '119' THEN ic.`CZF-Totani 1 (119)`
                WHEN CAST(m.id AS CHAR) = '120' THEN ic.`CZF-Baumer 2 (120)`
                WHEN CAST(m.id AS CHAR) = '122' THEN ic.`CZF-Totani 2 (122)`
                WHEN CAST(m.id AS CHAR) = '123' THEN ic.`CZF-Baumer 3 (123)`
                WHEN CAST(m.id AS CHAR) = '125' THEN ic.`CZF-Totani 3 (125)`
                WHEN CAST(m.id AS CHAR) = 'C205' THEN ic.`CZM-Maq.205 (C205)`
                WHEN CAST(m.id AS CHAR) = 'C210' THEN ic.`CZM-Maq.210 (C210)`
                WHEN CAST(m.id AS CHAR) = 'C215' THEN ic.`CZM-Maq.215 (C215)`
                WHEN CAST(m.id AS CHAR) = 'C218' THEN ic.`CZM-Maq.218 (C218)`
                WHEN CAST(m.id AS CHAR) = 'C220' THEN ic.`CZM-Maq.220 (C220)`
                WHEN CAST(m.id AS CHAR) = '501' THEN ic.`EXT-Kirion (501)`
                WHEN CAST(m.id AS CHAR) = '504' THEN ic.`EXT-Varex 1 (504)`
                WHEN CAST(m.id AS CHAR) = '505' THEN ic.`EXT -Varex 2  (505)`
                WHEN CAST(m.id AS CHAR) = '507' THEN ic.`EXT-Varex 3 (507)`
                ELSE 0
            END
        ) = 0 THEN 0
        ELSE COALESCE(ot.n_operarios, 0)  -- NULL cuando no hay registro en operariosxturno
    END as operariosPorTurno
FROM 
    infraestructuracomun.infocalendario_formateado ic
LEFT JOIN 
    -- ✅ MODIFICADO: JOIN con tabla semana considerando criterio Lunes 7:00 AM y turnos
    -- Semana: Lunes 7:00 AM hasta Lunes siguiente 7:00 AM
    -- Turnos: Mañana (7:00-15:00), Tarde (15:00-23:00), Noche (23:00-7:00)
    -- El turno de noche cruza medianoche y pertenece a la semana donde INICIA
    cuadrodemando.semana s ON 
        CASE 
            -- Para turnos de Mañana y Tarde (7:00-23:00): pertenecen a la semana del mismo día
            WHEN ic.Turno IN ('Mañana', 'Tarde') THEN 
                DATE(ic.FECHA) >= DATE(s.inicio) AND DATE(ic.FECHA) < DATE(s.fin)
            
            -- Para turno de Noche (23:00-7:00): el turno se registra con la fecha donde INICIA
            WHEN ic.Turno = 'Noche' THEN 
                -- La fecha del registro debe estar dentro de la semana, pero EXCLUYENDO el día final
                -- porque el turno de noche del día final pertenece a la siguiente semana
                DATE(ic.FECHA) >= DATE(s.inicio) AND DATE(ic.FECHA) < DATE(s.fin)
            ELSE 
                -- Fallback para otros turnos no especificados
                DATE(ic.FECHA) >= DATE(s.inicio) AND DATE(ic.FECHA) < DATE(s.fin)
        END
CROSS JOIN 
    -- ✅ ACTUALIZADO: Maquinas ahora está en infraestructuracomun
    -- Migrada desde personal.maquinas a infraestructuracomun.maquinas
    infraestructuracomun.maquinas m
LEFT JOIN 
    -- ✅ CORREGIDO: LEFT JOIN para incluir TODAS las máquinas (incluso con 0 horas)
    -- Máquinas sin operarios asignados tendrán id_rol=NULL, nombre_rol=NULL, n_operarios=NULL
    -- Esto permite mostrar registros con 0 horas planificadas
    personal.operariosxturno ot ON m.id = ot.idMaquina
WHERE 
    -- ✅ MODIFICADO: Filtro por rango de semana_id desde semana 79 hasta 5 semanas después de la actual
    s.semana_id BETWEEN 79 AND (
        SELECT s2.semana_id + 5 
        FROM cuadrodemando.semana s2 
        WHERE CURDATE() BETWEEN s2.inicio AND s2.fin
    )
ORDER BY 
    ic.FECHA, 
    CASE ic.Turno 
        WHEN 'Mañana' THEN 1
        WHEN 'Tarde' THEN 2
        WHEN 'Noche' THEN 3
        ELSE 4
    END,
    m.nombre,
    ot.id_rol;

-- ========================================================================================
-- CAMBIOS REALIZADOS EN ESTA ACTUALIZACIÓN:
-- ========================================================================================
-- ✅ Agregadas columnas: semana_id, idRol, nombreRol
-- ✅ Mejorada documentación y comentarios  
-- ✅ ACTUALIZADA referencia de tabla: personal.maquinas → infraestructuracomun.maquinas
-- ✅ Estructura de BD actualizada según nueva organización
-- ✅ Vista ubicada en esquema personal: personal.operariosprevistos
-- ✅ MODIFICADO: Filtro de rendimiento - Desde semana_id 79 hasta 5 semanas después de la actual
-- ✅ ORDENAMIENTO: Por fecha, turno (Mañana→Tarde→Noche), máquina y rol
-- 🔧 CORREGIDO: Uso de CAST(m.id AS CHAR) para compatibilidad de tipos en mapeo de horas
-- ✅ ACTUALIZADO: Mapeo basado en NEW_CONVERSION_MAQUINA_ID del enumerador.py
-- 🔥 SIMPLIFICADO: Lectura directa de valores del calendario (0, 8) sin COALESCE
-- ✅ INCLUYE REGISTROS CON 0 HORAS: operariosPorTurno = 0 cuando horasPlanificadas = 0
-- 🔧 CORREGIDO: LEFT JOIN con operariosxturno para incluir máquinas sin asignaciones
--
-- NUEVAS COLUMNAS DISPONIBLES:
-- - semana_id: ID de la semana desde cuadrodemando.semana (FK)
-- - idRol: ID numérico del rol (FK a tabla roles)
-- - nombreRol: Nombre descriptivo del rol (ej: "Laminador", "Maquinista B&B")
--
-- EJEMPLO DE USO - Ver roles por máquina:
-- SELECT fecha, nombreMaquina, nombreRol, operariosPorTurno, horasPlanificadas
-- FROM personal.operariosprevistos 
-- WHERE fecha = '2024-12-01'
-- ORDER BY nombreMaquina, nombreRol;
--
-- EJEMPLO - Filtrar por semana específica:
-- SELECT semana_id, fecha, nombreMaquina, nombreRol, operariosPorTurno
-- FROM personal.operariosprevistos 
-- WHERE semana_id = 50  -- Semana 50 del año
-- ORDER BY fecha, nombreMaquina, nombreRol;
--
-- EJEMPLO - Máquinas con múltiples roles (como Baumer 1):
-- SELECT nombreMaquina, nombreRol, operariosPorTurno
-- FROM personal.operariosprevistos 
-- WHERE nombreMaquina LIKE '%Baumer 1%'
-- ORDER BY nombreRol;
--
-- CONSULTA PARA ANÁLISIS DE ROLES:
-- SELECT nombreRol, COUNT(*) as asignaciones, SUM(operariosPorTurno) as totalOperarios
-- FROM personal.operariosprevistos 
-- GROUP BY nombreRol
-- ORDER BY totalOperarios DESC;
--
-- ANÁLISIS POR SEMANAS:
-- SELECT semana_id, nombreRol, SUM(operariosPorTurno) as operariosPorSemana
-- FROM personal.operariosprevistos 
-- WHERE semana_id BETWEEN 48 AND 52  -- Últimas 5 semanas del año
-- GROUP BY semana_id, nombreRol
-- ORDER BY semana_id, operariosPorSemana DESC;
--
-- EJEMPLO - Ver todas las asignaciones de una máquina específica:
-- SELECT semana_id, fecha, turno, nombreMaquina, nombreRol, operariosPorTurno
-- FROM personal.operariosprevistos 
-- WHERE idMaquina = '118'  -- Baumer 1 tiene múltiples roles
-- ORDER BY fecha, turno, nombreRol;
--
-- RESULTADO ESPERADO para máquina 118 (Baumer 1):
-- | semana_id | fecha      | turno   | nombreMaquina | nombreRol      | operariosPorTurno |
-- |-----------|------------|---------|---------------|----------------|-------------------|
-- | 49        | 2024-12-01 | Mañana  | Baumer 1      | Maquinista B&B | 1                 |
-- | 49        | 2024-12-01 | Mañana  | Baumer 1      | Ayudante B&B   | 1                 |
--
-- NOTAS DE IMPLEMENTACIÓN:
-- ⚠️  Requiere que la tabla operariosxturno tenga las nuevas columnas (id_rol, nombre_rol)
-- ⚠️  Requiere tabla cuadrodemando.semana con columnas: semana_id, inicio, fin
-- ✅ Tabla maquinas ahora correctamente ubicada en infraestructuracomun
-- ✅ semana_id obtenido mediante búsqueda por rango de fechas (BETWEEN inicio AND fin)
-- 🚀 RENDIMIENTO: Vista limitada a ventana de ±5 semanas desde fecha actual
-- 
-- ESTRUCTURA DE BASES DE DATOS ACTUAL:
-- - infraestructuracomun.maquinas: Catálogo de máquinas
-- - infraestructuracomun.infocalendario_formateado: Calendario de planificación
-- - cuadrodemando.semana: Catálogo de semanas con rangos de fechas (semana_id, inicio, fin)
-- - personal.operariosxturno: Requisitos de operarios por máquina/turno/rol
-- - personal.roles: Catálogo de roles laborales
--
-- MAPEO DE MÁQUINAS (basado en enumerador.py - NEW_CONVERSION_MAQUINA_ID):
-- El CASE statement mapea:
--   - m.id (valor en infraestructuracomun.maquinas): '118', '116', 'I115', etc.
--   - Columnas calendario: 'CZF-Baumer 1 (118)', 'LAM-Simplex (116)', 'IMP-Miraflex (I115)', etc.
-- Ejemplos del mapeo:
--   - m.id='118' → ic.`CZF-Baumer 1 (118)`
--   - m.id='116' → ic.`LAM-Simplex (116)`
--   - m.id='I115' → ic.`IMP-Miraflex (I115)`
--
-- LÓGICA DE ASIGNACIÓN DE SEMANA_ID:
-- Una semana se define desde Lunes 7:00 AM hasta el Lunes siguiente 7:00 AM
-- Turnos: Mañana (7:00-15:00), Tarde (15:00-23:00), Noche (23:00-7:00)
-- 
-- Para cada registro (ic.FECHA + ic.Turno), se evalúa:
-- - Turnos Mañana/Tarde: pertenecen a la semana del mismo día de la fecha
-- - Turno Noche: el que cruza medianoche pertenece a la semana donde INICIA
--   * Ej: Noche del 15/09 23:00 → Semana del 15/09
--   * Ej: Madrugada del 16/09 03:00 → Semana del 15/09 (día anterior)
-- Luego se toma el s.semana_id del registro coincidente en cuadrodemando.semana
--
-- FILTRO DE RENDIMIENTO:
-- Se incluyen semanas desde semana_id 79 hasta 5 semanas después de la actual
-- Ejemplo si la semana actual es 85:
-- - Semana mínima: 79
-- - Semana máxima: 90 (85 + 5)
-- - Rango total: depende de la semana actual, mínimo desde semana 79
--
-- EJEMPLO DE ESTRUCTURA cuadrodemando.semana:
-- | semana_id | inicio           | fin              |
-- |-----------|------------------|------------------|
-- | 88        | 2025-09-01 07:00 | 2025-09-08 07:00 |
-- | 89        | 2025-09-08 07:00 | 2025-09-15 07:00 |
-- | 90        | 2025-09-15 07:00 | 2025-09-22 07:00 |  -- Semana 38 de 2025
-- | 91        | 2025-09-22 07:00 | 2025-09-29 07:00 |
-- 
-- NOTA: Los rangos van desde Lunes 7:00 AM hasta el Lunes siguiente 7:00 AM
-- 
-- EJEMPLOS DE ASIGNACIÓN CON TURNOS:
-- 
-- Semana 89: 08/09 7:00 al 15/09 7:00
-- | Registro          | Turno   | Horario Real              | Asignado a Semana |
-- |-------------------|---------|---------------------------|-------------------|
-- | 2025-09-08 Mañana | Mañana  | 08/09 07:00-15:00         | 89               |
-- | 2025-09-14 Noche  | Noche   | 14/09 23:00 - 15/09 07:00 | 89 (ÚLTIMO)      |
-- | 2025-09-15 Mañana | Mañana  | 15/09 07:00-15:00         | 90 (NUEVO)       |
-- | 2025-09-15 Noche  | Noche   | 15/09 23:00 - 16/09 07:00 | 90               |
-- 
-- Semana 90: 15/09 7:00 al 22/09 7:00
-- | Registro          | Turno   | Horario Real              | Asignado a Semana |
-- |-------------------|---------|---------------------------|-------------------|
-- | 2025-09-15 Mañana | Mañana  | 15/09 07:00-15:00         | 90               |
-- | 2025-09-21 Noche  | Noche   | 21/09 23:00 - 22/09 07:00 | 90 (ÚLTIMO)      |
-- | 2025-09-22 Mañana | Mañana  | 22/09 07:00-15:00         | 91 (NUEVO)       |
-- | 2025-09-22 Noche  | Noche   | 22/09 23:00 - 23/09 07:00 | 91               |
--
-- EJEMPLO DE JOIN CON TABLA SEMANA:
-- SELECT op.semana_id, op.fecha, s.inicio, s.fin, op.nombreMaquina, op.nombreRol
-- FROM personal.operariosprevistos op
-- JOIN cuadrodemando.semana s ON op.fecha BETWEEN s.inicio AND s.fin
-- WHERE s.semana_id BETWEEN 48 AND 52;
-- ========================================================================================
