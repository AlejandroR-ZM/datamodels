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

def cargar_operarios_x_turno():
    """Carga operarios por turno desde CSV/OperariosXTurno.csv"""
    # ✅ Verificación de variables .env
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME]
    if not all(required_vars):
        print("❌ ERROR: Faltan variables de entorno en el archivo .env")
        sys.exit(1)

    # 📁 Ruta del CSV local
    CSV_PATH = './CSV/OperariosXTurno.csv'

    # 🧼 Leer CSV y limpiar encabezados
    df = pd.read_csv(CSV_PATH)
    df.columns = df.columns.str.strip()

    # 🔄 Limpiar datos y manejar valores faltantes
    if 'id_rol' in df.columns:
        df['id_rol'] = df['id_rol'].replace('', None)
        df['id_rol'] = pd.to_numeric(df['id_rol'], errors='coerce')
    
    if 'n_operarios' in df.columns:
        df['n_operarios'] = df['n_operarios'].replace('', 1)
        df['n_operarios'] = pd.to_numeric(df['n_operarios'], errors='coerce').fillna(1).astype(int)
    
    # 🔄 Renombrar columnas si es necesario
    df = df.rename(columns={
        'horas': 'Horas',
        'n_operarios': 'n_operarios'
    })

    # 🧪 Mostrar columnas para verificación
    print("Columnas detectadas en Operarios X Turno:", df.columns.tolist())
    print(f"📊 Registros originales: {len(df)}")
    
    # 📊 Mostrar estadísticas de la columna id_rol
    if 'id_rol' in df.columns:
        valores_nulos = df['id_rol'].isnull().sum()
        valores_validos = df['id_rol'].notna().sum()
        print(f"📈 Columna id_rol: {valores_validos} valores válidos, {valores_nulos} valores NULL")
        
        roles_unicos = df['id_rol'].dropna().unique()
        print(f"🎯 Roles únicos encontrados: {sorted(roles_unicos)}")
    
    # Filtrar registros con datos mínimos requeridos (permitir idMaquina NULL)
    df_original_len = len(df)
    df = df[df['n_operarios'].notna()]
    if len(df) < df_original_len:
        print(f"⚠️  Se filtraron {df_original_len - len(df)} registros sin n_operarios válido")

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
        print("🧹 Limpiando tabla operariosxturno si existe...")
        conn.execute(text("DROP TABLE IF EXISTS operariosxturno"))
        
        # 🏗️ Crear tabla operariosxturno
        print("📋 Creando tabla operariosxturno...")
        conn.execute(text("""
            CREATE TABLE operariosxturno (
                id INT AUTO_INCREMENT PRIMARY KEY,
                idMaquina VARCHAR(50) NULL,
                Horas VARCHAR(50),
                id_rol INT NULL,
                nombre_rol VARCHAR(100) NULL,
                idGrupoAsignacion INT NULL,
                nombreGrupoAsignacion VARCHAR(100) NULL,
                n_operarios INT,
                INDEX idx_id_maquina (idMaquina),
                INDEX idx_id_rol (id_rol),
                INDEX idx_nombre_rol (nombre_rol),
                INDEX idx_grupo_asignacion (idGrupoAsignacion),
                INDEX idx_nombre_grupo_asignacion (nombreGrupoAsignacion),
                FOREIGN KEY (id_rol) REFERENCES roles(id)
            )
        """))
        
        # 🔍 Agregar columnas basadas en id_rol (nombre_rol y grupo asignación)
        print("🔍 Buscando información de roles y grupos de asignación...")
        
        # Crear columnas inicialmente con NULL
        df['nombre_rol'] = None
        df['idGrupoAsignacion'] = None
        df['nombreGrupoAsignacion'] = None
        
        # Para cada registro con id_rol válido, buscar información completa del rol
        for index, row in df.iterrows():
            if pd.notna(row['id_rol']):
                # Buscar información completa del rol y su grupo de asignación
                result_rol = conn.execute(text("""
                    SELECT r.nombre, r.idGrupoAsignacion, r.nombreGrupoAsignacion
                    FROM roles r
                    WHERE r.id = :id_rol
                    LIMIT 1
                """), {'id_rol': int(row['id_rol'])})
                
                rol_row = result_rol.fetchone()
                if rol_row:
                    df.at[index, 'nombre_rol'] = rol_row[0]
                    df.at[index, 'idGrupoAsignacion'] = rol_row[1]
                    df.at[index, 'nombreGrupoAsignacion'] = rol_row[2]
                    print(f"   📝 ID {int(row['id_rol'])} → '{rol_row[0]}' (Grupo: {rol_row[1]} - {rol_row[2]})")
                else:
                    print(f"   ⚠️  ID {int(row['id_rol'])} no encontrado en tabla roles")
        
        # Mostrar estadísticas de información asignada
        nombres_asignados = df['nombre_rol'].notna().sum()
        grupos_asignados = df['idGrupoAsignacion'].notna().sum()
        print(f"✅ {nombres_asignados} nombres de rol asignados correctamente")
        print(f"✅ {grupos_asignados} grupos de asignación asignados correctamente")
        
        # Insertar datos con las nuevas columnas
        df.to_sql(
            name='operariosxturno',
            con=conn,
            if_exists='append',
            index=False
        )
        
        # Reactivar verificación de claves foráneas
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        
        conn.commit()

    # 📈 Verificar cantidad de registros insertados
    with engine.connect() as conn_verify:
        result = conn_verify.execute(text("SELECT COUNT(*) FROM operariosxturno"))
        count = result.fetchone()[0]
        
        # Verificar registros con información completa
        result_roles = conn_verify.execute(text("SELECT COUNT(*) FROM operariosxturno WHERE id_rol IS NOT NULL"))
        count_with_roles = result_roles.fetchone()[0]
        
        result_nombres = conn_verify.execute(text("SELECT COUNT(*) FROM operariosxturno WHERE nombre_rol IS NOT NULL"))
        count_with_nombres = result_nombres.fetchone()[0]
        
        result_grupos = conn_verify.execute(text("SELECT COUNT(*) FROM operariosxturno WHERE idGrupoAsignacion IS NOT NULL"))
        count_with_grupos = result_grupos.fetchone()[0]
        
        print(f"✅ {count} registros de Operarios X Turno cargados correctamente.")
        print(f"📊 {count_with_roles} registros tienen id_rol asignado, {count - count_with_roles} tienen id_rol NULL.")
        print(f"🏷️  {count_with_nombres} registros tienen nombre_rol asignado.")
        print(f"🏢 {count_with_grupos} registros tienen grupo de asignación asignado.")
        
        # Mostrar algunos ejemplos de información completa asignada
        result_ejemplos = conn_verify.execute(text("""
            SELECT idMaquina, id_rol, nombre_rol, idGrupoAsignacion, nombreGrupoAsignacion, n_operarios 
            FROM operariosxturno 
            WHERE nombre_rol IS NOT NULL AND idGrupoAsignacion IS NOT NULL
            LIMIT 5
        """))
        ejemplos = result_ejemplos.fetchall()
        
        if ejemplos:
            print("📋 Ejemplos de información completa asignada:")
            for ej in ejemplos:
                print(f"   🔧 Máquina {ej[0]} → Rol ID {ej[1]} ({ej[2]}) → Grupo {ej[3]} ({ej[4]}) - {ej[5]} operarios")

if __name__ == "__main__":
    try:
        print("🚀 Iniciando proceso de creación de tabla operariosxturno...")
        
        print("\n⚠️  NOTA: Este script requiere que la tabla 'roles' ya exista en la base de datos")
        print("   Si no existe, ejecuta primero: python crear_solo_roles.py\n")
        
        print("🔄 Cargando operarios por turno...")
        cargar_operarios_x_turno()
        
        print("\n🎉 ¡Proceso completado exitosamente!")
        print("✅ Tabla creada: operariosxturno")
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

