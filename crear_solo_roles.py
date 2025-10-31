import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os
import sys

load_dotenv()
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

def cargar_grupos_asignacion():
    """Carga grupos de asignación desde CSV/GruposAsignacion.csv"""
    # ✅ Verificación de variables .env
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME]
    if not all(required_vars):
        print("❌ ERROR: Faltan variables de entorno en el archivo .env")
        sys.exit(1)

    # 📁 Ruta del CSV local
    CSV_PATH = './CSV/GruposAsignacion.csv'

    # 🧼 Leer CSV con manejo especial para nombres que contienen comas
    try:
        df = pd.read_csv(CSV_PATH, sep='\t', header=0, names=['nombre'], engine='python')
    except:
        # Si falla, leer línea por línea
        with open(CSV_PATH, 'r', encoding='utf-8') as file:
            lines = file.readlines()
        
        # Crear DataFrame manualmente
        nombres = []
        for i, line in enumerate(lines):
            if i == 0:  # Saltar encabezado
                continue
            nombres.append(line.strip())
        
        df = pd.DataFrame({'nombre': nombres})
    
    df.columns = df.columns.str.strip()

    # 🧹 Filtrar filas con valores vacíos en nombre
    print(f"📊 Registros originales: {len(df)}")
    df = df.dropna(subset=['nombre'])
    df = df[df['nombre'].str.strip() != '']
    print(f"📊 Registros después de filtrar nombres vacíos: {len(df)}")

    # 🧪 Mostrar columnas para verificación
    print("Columnas detectadas en Grupos Asignación:", df.columns.tolist())

    # 🔌 Crear motor de conexión
    url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(
        url,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # 🚀 Subir datos a la base de datos
    with engine.connect() as conn:
        # Desactivar verificación de claves foráneas temporalmente
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # 🧹 Limpiar tabla si existe
        print("🧹 Limpiando tabla gruposasignacion si existe...")
        conn.execute(text("DROP TABLE IF EXISTS gruposasignacion"))
        
        # 🏗️ Crear tabla gruposasignacion
        print("📋 Creando tabla gruposasignacion...")
        conn.execute(text("""
            CREATE TABLE gruposasignacion (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                INDEX idx_nombre (nombre)
            )
        """))
        
        # Insertar datos
        df.to_sql(
            name='gruposasignacion',
            con=conn,
            if_exists='append',
            index=False
        )
        
        # Reactivar verificación de claves foráneas
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        
        conn.commit()
        
        # 📈 Verificar cantidad de registros insertados
        result = conn.execute(text("SELECT COUNT(*) FROM gruposasignacion"))
        count = result.fetchone()[0]
        
        print(f"✅ {count} grupos de asignación cargados correctamente en la base de datos.")

def cargar_roles():
    """Carga roles desde CSV/Roles.csv"""
    # ✅ Verificación de variables .env
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME]
    if not all(required_vars):
        print("❌ ERROR: Faltan variables de entorno en el archivo .env")
        sys.exit(1)

    # 📁 Ruta del CSV local
    CSV_PATH = './CSV/Roles.csv'

    # 🧼 Leer CSV con encabezados (nombre, idGrupoAsignacion)
    df = pd.read_csv(CSV_PATH, header=0)
    df.columns = df.columns.str.strip()

    # 🧹 Filtrar solo valores nulos (mantener registros FALTA)
    print(f"📊 Registros originales: {len(df)}")
    df = df[df['nombre'].notna()]
    print(f"📊 Registros después de filtrar valores nulos: {len(df)}")
    print("📝 Manteniendo roles duplicados y registros 'Falta' (un rol puede estar en múltiples grupos)")

    # 🧪 Mostrar columnas para verificación
    print("Columnas detectadas en Roles:", df.columns.tolist())

    # 🔌 Crear motor de conexión
    url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(
        url,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # 🚀 Subir datos a la base de datos
    with engine.connect() as conn:
        # Desactivar verificación de claves foráneas temporalmente
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # 🧹 Limpiar tabla si existe
        print("🧹 Limpiando tabla roles si existe...")
        conn.execute(text("DROP TABLE IF EXISTS roles"))
        
        # 🏗️ Crear tabla roles
        print("📋 Creando tabla roles...")
        conn.execute(text("""
            CREATE TABLE roles (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100),
                idGrupoAsignacion INT,
                nombreGrupoAsignacion VARCHAR(100),
                INDEX idx_nombre (nombre),
                INDEX idx_grupo_asignacion (idGrupoAsignacion),
                INDEX idx_nombre_grupo_asignacion (nombreGrupoAsignacion)
            )
        """))
        
        # Insertar datos con nombre del grupo de asignación
        print("📤 Insertando roles con nombres de grupos de asignación...")
        for index, row in df.iterrows():
            conn.execute(text("""
                INSERT INTO roles (nombre, idGrupoAsignacion, nombreGrupoAsignacion)
                SELECT :nombre, :idGrupoAsignacion, ga.nombre
                FROM gruposasignacion ga
                WHERE ga.id = :idGrupoAsignacion
            """), {
                'nombre': row['nombre'],
                'idGrupoAsignacion': row['idGrupoAsignacion']
            })
        
        # Reactivar verificación de claves foráneas
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        
        conn.commit()
        
        # 📈 Verificar cantidad de registros insertados
        result = conn.execute(text("SELECT COUNT(*) FROM roles"))
        count = result.fetchone()[0]
        
        print(f"✅ {count} roles cargados correctamente con nombres de grupos de asignación.")

if __name__ == "__main__":
    try:
        print("🚀 Iniciando proceso de creación de tablas de roles...")
        
        print("\n🔄 Paso 1: Cargando grupos de asignación...")
        cargar_grupos_asignacion()
        
        print("\n🔄 Paso 2: Cargando roles...")
        cargar_roles()
        
        print("\n🎉 ¡Proceso completado exitosamente!")
        print("✅ Tablas creadas:")
        print("   - gruposasignacion")
        print("   - roles")
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

