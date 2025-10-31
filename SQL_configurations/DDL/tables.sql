CREATE TABLE Centros (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100)
);

CREATE TABLE departamentos (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  nombre TEXT,
  idCentro TEXT,
  observaciones TEXT
);

CREATE TABLE empleados (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  nombre TEXT,
  apellido_1 TEXT,
  apellido_2 TEXT,
  dni TEXT,
  idDepartamento BIGINT,
  observaciones TEXT,
  fechaAlta DATETIME,
  baja BOOLEAN,
  FOREIGN KEY (idDepartamento) REFERENCES departamentos(id)
);

CREATE TABLE ResponsableControlProduccion (
  codigoSAP VARCHAR(50) PRIMARY KEY,
  nombre VARCHAR(100),
  idDepartamento BIGINT,
  FOREIGN KEY (idDepartamento) REFERENCES departamentos(id)
);

CREATE TABLE GruposProduccion (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100),
  idResponsableControlProduccion VARCHAR(50),
  FOREIGN KEY (idResponsableControlProduccion) REFERENCES ResponsableControlProduccion(codigoSAP)
);

CREATE TABLE GruposApoyoProduccion (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100),
  idDepartamento BIGINT,
  FOREIGN KEY (idDepartamento) REFERENCES departamentos(id)
);

-- ⚠️ TABLA MAQUINAS MOVIDA A BASE DE DATOS SEPARADA (DB_NAME_MAQUINAS)
-- CREATE TABLE Maquinas (
--   id VARCHAR(50) PRIMARY KEY,
--   nombre VARCHAR(100),
--   idGrupoProduccion INT,
--   FOREIGN KEY (idGrupoProduccion) REFERENCES GruposProduccion(id)
-- );
-- 
-- NOTA: La tabla Maquinas ahora se encuentra en la base de datos especificada 
-- por la variable de entorno DB_NAME_MAQUINAS y se carga mediante la función 
-- cargar_maquinas() en main.py


--Base de datos de Personal

CREATE TABLE empleadosProduccion (
  idEmpleado INT AUTO_INCREMENT PRIMARY KEY,
  idGrupoProduccion INT,
  Estado VARCHAR(50)
);

CREATE TABLE empleadosApoyoProduccion (
  idEmpleado INT AUTO_INCREMENT PRIMARY KEY,
  idGrupoApoyoProduccion INT,
  Estado VARCHAR(50)
);


-- Nueva tabla unificada de Grupos de Trabajo
CREATE TABLE grupostrabajo (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL,
  idDepartamento INT NULL,
  INDEX idx_departamento (idDepartamento)
);

-- Nueva tabla unificada de Roles
CREATE TABLE roles (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) UNIQUE,
  idGrupoTrabajo INT,
  FOREIGN KEY (idGrupoTrabajo) REFERENCES grupostrabajo(id)
);

CREATE TABLE OperariosXTurno (
  id INT AUTO_INCREMENT PRIMARY KEY,
  idMaquina VARCHAR(50),
  Horas VARCHAR(50),
  n_operarios INT
);

CREATE TABLE operariosReales (
  fecha DATE,
  idMaquina INT,
  turno ENUM('Mañana', 'Tarde', 'Noche'),
  nombreMaquina VARCHAR(100),
  horas INT,
  operariosReales INT,
  PRIMARY KEY (fecha, idMaquina, turno)
);
