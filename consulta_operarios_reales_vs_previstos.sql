-- ========================================================================================
-- CONSULTA: Operarios Reales con Operarios Previstos
-- ========================================================================================
-- Muestra todas las columnas de operariosreales con la columna operarios_previstos
-- al lado de operarios_reales
--
-- LÓGICA:
-- - Si maquina_id es NULL → operarios_previstos es NULL
-- - Si maquina_id tiene valor → busca los operarios previstos por maquina_id y rol
--   para esa combinación de fecha, turno, máquina Y ROL
-- ========================================================================================

-- Horas de máquina vs horas-operario (20-26 octubre 2025)
SELECT 
    fecha,
    idMaquina,
    nombreMaquina,
    turno,
    
    -- Horas de máquina (valor único, no se suma)
    MAX(horas) as horas_maquina,
    
    -- Total de operarios que trabajaron en esa máquina
    SUM(operariosReales) as total_operarios,
    
    -- Horas-operario (suma de todos los operarios × sus horas)
    SUM(operariosReales * horas) as horas_operario
    
FROM 
    personal.operariosReales
    
WHERE 
    fecha BETWEEN '2025-10-20' AND '2025-10-26'
    
GROUP BY 
    fecha, 
    idMaquina, 
    nombreMaquina, 
    turno
    
ORDER BY 
    fecha DESC,
    CASE turno 
        WHEN 'Mañana' THEN 1
        WHEN 'Tarde' THEN 2
        WHEN 'Noche' THEN 3
    END,
    nombreMaquina;




















-- Máquinas con horas planificadas pero SIN registros reales (20-26 octubre 2025)
-- Solo: Impresión, Confección Zermatt, Laminación y Rebobinado
WITH calendario_trabajo AS (
    SELECT 
        ic.FECHA as fecha,
        ic.Turno as turno,
        m.id as maquina_id,
        m.nombre as maquina_nombre,
        -- Mapeo de horas planificadas (mismo que operariosprevistos)
        CASE 
            -- Máquinas REB
            WHEN CAST(m.id AS CHAR) = '111' THEN ic.`REB-Muller (111)`
            WHEN CAST(m.id AS CHAR) = '115' THEN ic.`REB-Kampf (115)`
            WHEN CAST(m.id AS CHAR) = '124' THEN ic.`REB-3 Comexi (124)`
            
            -- Máquinas IMP
            WHEN CAST(m.id AS CHAR) = 'I115' THEN ic.`IMP-Miraflex (I115)`
            WHEN CAST(m.id AS CHAR) = 'I116' THEN ic.`IMP-Novoflex (I116)`
            WHEN CAST(m.id AS CHAR) = 'I113' THEN ic.`IMP-Astraflex 10 (I113)`
            WHEN CAST(m.id AS CHAR) = 'I114' THEN ic.`IMP-Astraflex 8 (I114)`
            
            -- Máquinas LAM
            WHEN CAST(m.id AS CHAR) = '116' THEN ic.`LAM-Simplex (116)`
            WHEN CAST(m.id AS CHAR) = '117' THEN ic.`LAM-Combi (117)`
            WHEN CAST(m.id AS CHAR) = '121' THEN ic.`LAM-Bobst (121)`
            WHEN CAST(m.id AS CHAR) = '126' THEN ic.`LAM-4 SuperCombi 5000 (126)`
            
            -- Máquinas CZM
            WHEN CAST(m.id AS CHAR) = 'C205' THEN ic.`CZM-Maq.205 (C205)`
            WHEN CAST(m.id AS CHAR) = 'C210' THEN ic.`CZM-Maq.210 (C210)`
            WHEN CAST(m.id AS CHAR) = 'C215' THEN ic.`CZM-Maq.215 (C215)`
            WHEN CAST(m.id AS CHAR) = 'C218' THEN ic.`CZM-Maq.218 (C218)`
            WHEN CAST(m.id AS CHAR) = 'C220' THEN ic.`CZM-Maq.220 (C220)`
            
            ELSE 0
        END as horas_planificadas
    FROM 
        infraestructuracomun.infocalendario_formateado ic
    CROSS JOIN 
        infraestructuracomun.maquinas m
    WHERE 
        ic.FECHA BETWEEN '2025-10-20' AND '2025-10-26'
)
SELECT 
    ct.fecha,
    DAYNAME(ct.fecha) as dia_semana,
    ct.turno,
    ct.maquina_id,
    ct.maquina_nombre,
    ct.horas_planificadas,
    '❌ FALTA REGISTRO' as estado
FROM 
    calendario_trabajo ct
LEFT JOIN 
    personal.operariosreales ore ON 
        ct.fecha = ore.fecha 
        AND ct.turno = ore.turno 
        AND CAST(ct.maquina_id AS CHAR) = CAST(ore.maquina_id AS CHAR)
WHERE 
    ct.horas_planificadas > 0  -- Solo donde se planificó trabajar
    AND ore.fecha IS NULL       -- Pero NO hay registro real
    AND (
        -- Filtrar por IDs en lugar de nombres
        -- REB: 111, 115, 124
        CAST(ct.maquina_id AS CHAR) IN ('111', '115', '124')
        -- IMP: I113, I114, I115, I116
        OR CAST(ct.maquina_id AS CHAR) IN ('I113', 'I114', 'I115', 'I116')
        -- LAM: 116, 117, 121, 126
        OR CAST(ct.maquina_id AS CHAR) IN ('116', '117', '121', '126')
        -- CZM: C205, C210, C215, C218, C220
        OR CAST(ct.maquina_id AS CHAR) IN ('C205', 'C210', 'C215', 'C218', 'C220')
    )
ORDER BY 
    ct.fecha,
    CASE ct.turno 
        WHEN 'Mañana' THEN 1
        WHEN 'Tarde' THEN 2
        WHEN 'Noche' THEN 3
    END,
    ct.maquina_nombre;
-- ========================================================================================
-- EXPLICACIÓN DE LA CONSULTA:
-- ========================================================================================
--
-- 1. LEFT JOIN: Incluye TODOS los registros de operariosreales
--
-- 2. JOIN por 4 campos:
--    - fecha = fecha
--    - turno = turno  
--    - maquina_id = idMaquina (con CAST)
--    - operario_rol = nombreRol  ← CLAVE: Match exacto por rol
--
-- 3. Condición en JOIN: ore.maquina_id IS NOT NULL
--    - Si maquina_id es NULL, no busca en operariosprevistos
--
-- 4. CASE en SELECT: 
--    - Si maquina_id es NULL → operarios_previstos = NULL
--    - Si maquina_id tiene valor → trae op.operariosPorTurno para ese rol específico
--
-- 5. No necesita GROUP BY porque el match es 1:1 por (fecha, turno, máquina, rol)
--
-- ========================================================================================
-- EJEMPLO DE RESULTADO:
-- ========================================================================================
--
-- | id | fecha      | turno   | maquina_id | maquina_nombre | operario_rol   | horas_reales | operarios_reales | operarios_previstos | estado_maquina | observaciones |
-- |----|------------|---------|------------|----------------|----------------|--------------|------------------|---------------------|----------------|---------------|
-- | 1  | 2025-09-15 | Mañana  | 118        | Baumer 1       | Maquinista B&B | 8            | 1                | 1                   | Funcionando    | Todo OK       |
-- | 2  | 2025-09-15 | Mañana  | 118        | Baumer 1       | Ayudante B&B   | 8            | 1                | 1                   | Funcionando    | Todo OK       |
-- | 3  | 2025-09-15 | Mañana  | 115        | Kampf          | Rebobinador    | 8            | 1                | 1                   | Funcionando    | Sin novedad   |
-- | 4  | 2025-09-15 | Tarde   | NULL       | Producción Gral| Supervisor     | 8            | 1                | NULL                | N/A            | Supervisión   |
--
-- NOTA: 
-- - Registros 1 y 2: Baumer 1 tiene 2 roles diferentes, cada uno con su previsto
-- - Registro 4: maquina_id es NULL, por eso operarios_previstos también es NULL
--
-- ========================================================================================
-- FILTROS ADICIONALES ÚTILES:
-- ========================================================================================
--
-- -- Ver solo una fecha específica:
-- WHERE ore.fecha = '2025-09-15'
--
-- -- Ver solo un turno específico:
-- WHERE ore.turno = 'Mañana'
--
-- -- Ver solo registros con máquina asignada:
-- WHERE ore.maquina_id IS NOT NULL
--
-- -- Ver solo registros sin máquina asignada:
-- WHERE ore.maquina_id IS NULL
--
-- ========================================================================================

