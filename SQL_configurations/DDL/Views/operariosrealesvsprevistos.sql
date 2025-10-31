-- Vista para comparar operarios reales vs previstos
-- Combina la tabla operariosReales con la vista operariosprevistos
-- Muestra diferencias y métricas de cumplimiento de planificación

CREATE VIEW operariosrealesvsprevistos AS
SELECT 
    -- Información temporal
    COALESCE(op.fecha, ore.fecha) as fecha,
    COALESCE(op.Semana, CONCAT(RIGHT(YEAR(ore.fecha), 2), '-W', LPAD(WEEK(ore.fecha, 1), 2, '0'))) as semana,
    COALESCE(op.turno, ore.turno) as turno,
    
    -- Información de máquina
    COALESCE(op.idMaquina, ore.idMaquina) as idMaquina,
    COALESCE(op.nombreMaquina, ore.nombreMaquina) as nombreMaquina,
    
    -- Datos previstos
    op.horasPlanificadas as horasPrevistas,
    CASE 
        WHEN op.horasPlanificadas > 0 AND op.operariosPorTurno > 0 
        THEN op.operariosPorTurno 
        ELSE 0 
    END as operariosPrevistos,
    
    -- Datos reales
    ore.horas as horasReales,
    ore.operariosReales,
    
    -- Diferencias
    CASE 
        WHEN op.horasPlanificadas > 0 AND op.operariosPorTurno > 0 
        THEN ore.operariosReales - op.operariosPorTurno
        ELSE NULL 
    END as diferenciaOperarios,
    
    CASE 
        WHEN op.horasPlanificadas IS NOT NULL AND ore.horas IS NOT NULL
        THEN ore.horas - op.horasPlanificadas
        ELSE NULL 
    END as diferenciaHoras

FROM 
    operariosprevistos op
LEFT JOIN 
    operariosReales ore ON (
        op.fecha = ore.fecha 
        AND op.idMaquina = ore.idMaquina 
        AND op.turno = ore.turno
    )
WHERE 
    op.horasPlanificadas > 0

UNION

SELECT 
    -- Información temporal
    ore.fecha,
    CONCAT(RIGHT(YEAR(ore.fecha), 2), '-W', LPAD(WEEK(ore.fecha, 1), 2, '0')) as semana,
    ore.turno,
    
    -- Información de máquina
    ore.idMaquina,
    ore.nombreMaquina,
    
    -- Datos previstos (NULL para registros sin planificación)
    NULL as horasPrevistas,
    0 as operariosPrevistos,
    
    -- Datos reales
    ore.horas as horasReales,
    ore.operariosReales,
    
    -- Diferencias (NULL para registros sin planificación)
    NULL as diferenciaOperarios,
    NULL as diferenciaHoras

FROM 
    operariosReales ore
LEFT JOIN 
    operariosprevistos op ON (
        ore.fecha = op.fecha 
        AND ore.idMaquina = op.idMaquina 
        AND ore.turno = op.turno
    )
WHERE 
    op.fecha IS NULL

ORDER BY 
    fecha DESC,
    turno,
    nombreMaquina;
