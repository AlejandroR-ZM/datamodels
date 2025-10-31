-- Trigger para la tabla empleadosProduccion (base de datos Personal)
-- Verifica que idGrupoProduccion exista en infraestructuracomun.grupoproduccion

CREATE TRIGGER tr_empleadosProduccion_insert
BEFORE INSERT 
ON empleadosProduccion
FOR EACH ROW
BEGIN
    DECLARE grupo_exists INT DEFAULT 0;
    
    -- Verificar si el idGrupoProduccion existe en la tabla grupoproduccion 
    -- de la base de datos infraestructuracomun
    SELECT COUNT(*) INTO grupo_exists 
    FROM infraestructuracomun.grupoproduccion 
    WHERE id = NEW.idGrupoProduccion;
    
    -- Si no existe el grupo, cancelar la inserción
    IF grupo_exists = 0 THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Error: El idGrupoProduccion no existe en la tabla grupoproduccion de infraestructuracomun';
    END IF;
END;