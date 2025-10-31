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
DB_NAME_MAQUINAS = os.getenv("DB_NAME_MAQUINAS")

def cargar_maquinas():
    """Carga máquinas desde CSV/Maquinas.csv a la base de datos de infraestructura"""
    # Verificacion de variables .env
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME_MAQUINAS]
    if not all(required_vars):
        print("ERROR: Faltan variables de entorno en el archivo .env")
        print("   Se requiere: DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME_MAQUINAS")
        sys.exit(1)

    # Ruta del CSV local
    CSV_PATH = './CSV/Maquinas.csv'

    print(f"Cargando maquinas desde {CSV_PATH}...")

    # Leer CSV y limpiar encabezados
    df = pd.read_csv(CSV_PATH)
    df.columns = df.columns.str.strip()

    # Renombrar columnas para que coincidan con la estructura de la tabla
    if 'idGrupo' in df.columns:
        df = df.rename(columns={'idGrupo': 'grupoId'})
    if 'idGrupoProduccion' in df.columns:
        df = df.rename(columns={'idGrupoProduccion': 'grupoId'})
    
    # Asegurar que solo tenemos las columnas necesarias en el orden correcto
    columnas_esperadas = ['id', 'nombre', 'grupoId', 'grupo_asignacion_id']
    df = df[columnas_esperadas]

    # Mostrar columnas para verificacion
    print("Columnas detectadas en Maquinas:", df.columns.tolist())
    print(f"Registros originales: {len(df)}")

    # Crear motor de conexion a la base de datos de maquinas/infraestructura
    url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME_MAQUINAS}"
    engine = create_engine(
        url,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # Subir datos a la base de datos
    with engine.connect() as conn:
        # Desactivar verificacion de claves foraneas temporalmente
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # Limpiar tabla si existe
        print(f"Limpiando tabla maquinas en {DB_NAME_MAQUINAS}...")
        conn.execute(text("DROP TABLE IF EXISTS maquinas"))
        
        # Crear tabla maquinas
        print("Creando tabla maquinas...")
        conn.execute(text("""
            CREATE TABLE maquinas (
                id VARCHAR(50) PRIMARY KEY,
                nombre VARCHAR(100),
                grupoId INT,
                grupo_asignacion_id INT,
                INDEX idx_nombre (nombre),
                INDEX idx_grupo (grupoId),
                INDEX idx_grupo_asignacion (grupo_asignacion_id)
            )
        """))
        
        # Insertar datos
        print("Insertando datos de maquinas...")
        df.to_sql(
            name='maquinas',
            con=conn,
            if_exists='append',
            index=False
        )
        
        # Reactivar verificacion de claves foraneas
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        
        conn.commit()

    # Verificar cantidad de registros insertados
    with engine.connect() as conn_verify:
        result = conn_verify.execute(text("SELECT COUNT(*) FROM maquinas"))
        count = result.fetchone()[0]
        
        print(f"{count} maquinas cargadas correctamente en {DB_NAME_MAQUINAS}")
        
        # Mostrar algunos ejemplos
        result_ejemplos = conn_verify.execute(text("""
            SELECT id, nombre, grupoId, grupo_asignacion_id 
            FROM maquinas 
            LIMIT 10
        """))
        ejemplos = result_ejemplos.fetchall()
        
        if ejemplos:
            print("\nEjemplos de maquinas cargadas:")
            for ej in ejemplos:
                print(f"   ID: {ej[0]:<8} | Nombre: {ej[1]:<30} | Grupo: {ej[2]} | Grupo Asignación: {ej[3]}")

if __name__ == "__main__":
    try:
        print("Iniciando proceso de creacion de tabla de maquinas...")
        print(f"Base de datos destino: {os.getenv('DB_NAME_MAQUINAS')}")
        print("   (Configurado en variable DB_NAME_MAQUINAS del .env)\n")
        
        cargar_maquinas()
        
        print("\nProceso completado exitosamente!")
        print("Tabla creada: maquinas")
        print(f"Ubicacion: {os.getenv('DB_NAME_MAQUINAS')}.maquinas")
        print("\nNOTA: Esta tabla se considera parte de infraestructuracomun")
        
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        import traceback
        traceback.print_exc()

