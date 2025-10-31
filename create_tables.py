import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os
import sys

# 🔐 Cargar variables del archivo .env
load_dotenv()
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

def crear_tablas():
    """Crea todas las tablas en la base de datos principal, excepto Maquinas"""
    
    # ✅ Verificación de variables .env
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME]
    if not all(required_vars):
        print("❌ ERROR: Faltan variables de entorno en el archivo .env")
        sys.exit(1)

    # 🔌 Crear motor de conexión con SSL deshabilitado = False (requerido por Azure)
    url = f"mysql+mysqlconnector://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(
        url,
        connect_args={
            "autocommit": True,
            "use_ssl": True
        }
    )

    # 📋 Definiciones de tablas (extraídas de tables.sql, excluyendo Maquinas)
    tabla_definitions = [
        """
        CREATE TABLE IF NOT EXISTS Centros (
          id INT AUTO_INCREMENT PRIMARY KEY,
          nombre VARCHAR(100)
        )
        """,
        
        """
        CREATE TABLE IF NOT EXISTS departamentos (
          id BIGINT AUTO_INCREMENT PRIMARY KEY,
          nombre TEXT,
          idCentro TEXT,
          observaciones TEXT
        )
        """,
        ,
        
        """
        CREATE TABLE IF NOT EXISTS ResponsableControlProduccion (
          codigoSAP VARCHAR(50) PRIMARY KEY,
          nombre VARCHAR(100),
          idDepartamento BIGINT,
          FOREIGN KEY (idDepartamento) REFERENCES departamentos(id)
        )
        """,
        
        """
        CREATE TABLE IF NOT EXISTS GruposProduccion (
          id INT AUTO_INCREMENT PRIMARY KEY,
          nombre VARCHAR(100),
          idResponsableControlProduccion VARCHAR(50),
          FOREIGN KEY (idResponsableControlProduccion) REFERENCES ResponsableControlProduccion(codigoSAP)
        )
        """,
        
        """
        CREATE TABLE IF NOT EXISTS GruposApoyoProduccion (
          id INT AUTO_INCREMENT PRIMARY KEY,
          nombre VARCHAR(100),
          idDepartamento BIGINT,
          FOREIGN KEY (idDepartamento) REFERENCES departamentos(id)
        )
        """,
        
        """
        CREATE TABLE IF NOT EXISTS empleadosProduccion (
          idEmpleado INT AUTO_INCREMENT PRIMARY KEY,
          idGrupoProduccion INT,
          Estado VARCHAR(50)
        )
        """,
        
        """
        CREATE TABLE IF NOT EXISTS RolesApoyoProduccion (
          id INT AUTO_INCREMENT PRIMARY KEY,
          nombre VARCHAR(100) UNIQUE,
          idGrupoApoyoProduccion INT
        )
        """,
        
        """
        CREATE TABLE IF NOT EXISTS OperariosXTurno (
          id INT AUTO_INCREMENT PRIMARY KEY,
          idMaquina VARCHAR(50),
          Horas VARCHAR(50),
          n_operarios INT
        )
        """,
        
        """
        CREATE TABLE IF NOT EXISTS operariosReales (
          id INT AUTO_INCREMENT PRIMARY KEY,
          fecha DATE,
          nombreMaquina VARCHAR(100),
          idMaquina INT,
          turno ENUM('Mañana', 'Tarde', 'Noche'),
          rol_operario VARCHAR(100),
          horas INT,
          operariosReales INT,
          status VARCHAR(100),
          observaciones TEXT
        )
        """
    ]

    # 🏗️ Crear tablas una por una
    with engine.connect() as conn:
        transaction = conn.begin()
        
        try:
            # Desactivar verificación de claves foráneas temporalmente
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
            
            tabla_nombres = [
                "Centros", "departamentos", "empleados", "ResponsableControlProduccion",
                "GruposProduccion", "GruposApoyoProduccion", "empleadosProduccion", 
                "empleadosApoyoProduccion", "RolesProduccion", "RolesApoyoProduccion",
                "OperariosXTurno", "operariosReales"
            ]
            
            for i, tabla_sql in enumerate(tabla_definitions):
                print(f"🔨 Creando tabla: {tabla_nombres[i]}...")
                conn.execute(text(tabla_sql))
                print(f"✅ Tabla {tabla_nombres[i]} creada correctamente.")
            
            # Reactivar verificación de claves foráneas
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
            
            transaction.commit()
            print("\n🎉 ¡Todas las tablas han sido creadas exitosamente!")
            print(f"📊 Base de datos: {DB_NAME}")
            print("⚠️  NOTA: La tabla Maquinas NO fue creada (está en base de datos separada)")
            
        except Exception as e:
            transaction.rollback()
            print(f"❌ ERROR al crear las tablas: {str(e)}")
            sys.exit(1)

def mostrar_tablas_creadas():
    """Muestra la lista de tablas creadas en la base de datos"""
    
    url = f"mysql+mysqlconnector://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(
        url,
        connect_args={
            "autocommit": True,
            "use_ssl": True
        }
    )
    
    with engine.connect() as conn:
        try:
            resultado = conn.execute(text("SHOW TABLES"))
            tablas = [row[0] for row in resultado]
            
            print(f"\n📋 Tablas en la base de datos '{DB_NAME}':")
            for i, tabla in enumerate(tablas, 1):
                print(f"   {i}. {tabla}")
                
        except Exception as e:
            print(f"❌ ERROR al mostrar tablas: {str(e)}")

if __name__ == "__main__":
    print("🚀 Iniciando creación de tablas...")
    print(f"🗄️  Base de datos destino: {DB_NAME}")
    print("=" * 50)
    
    crear_tablas()
    mostrar_tablas_creadas()
    
    print("\n" + "=" * 50)
    print("✅ Script completado exitosamente.")
