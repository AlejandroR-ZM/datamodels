import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os
import sys
from spellchecker import SpellChecker

load_dotenv()
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_NAME_MAQUINAS = os.getenv("DB_NAME_MAQUINAS")

def capitalizar_nombre(nombre):
    """
    Capitaliza cada palabra en un nombre y corrige errores ortográficos comunes.
    Enfocado específicamente en nombres y apellidos españoles.
    Ejemplo: 'jose manuel' -> 'Jose Manuel', 'mauel' -> 'Manuel'
    """
    if not nombre or pd.isna(nombre):
        return nombre
    
    # Convertir a string y limpiar espacios extra
    nombre_str = str(nombre).strip()
    if not nombre_str:
        return nombre_str
    
    # Diccionario de correcciones específicas para nombres/apellidos españoles
    correcciones_nombres = {
        'mauel': 'manuel',
        'migel': 'miguel',
        'francisko': 'francisco',
        'antono': 'antonio',
        'carles': 'carlos',
        'davd': 'david',
        'pedra': 'pedro',
        'luís': 'luis',
        'marai': 'maría',
        'cristna': 'cristina',
        'garsia': 'garcía',
        'rodrigez': 'rodríguez',
        'fernadez': 'fernández',
        'martines': 'martínez',
        'gonzales': 'gonzález',
        'sanches': 'sánchez',
        'peres': 'pérez',
        'gomes': 'gómez',
        'hernandes': 'hernández',
        'alvares': 'álvarez',
        'munos': 'muñoz',
        'gutierres': 'gutiérrez',
        'vasques': 'vázquez',
        'dominges': 'domínguez',
        'javier': 'javier',
        'ángel': 'ángel',
        'rafael': 'rafael',
        'jesús': 'jesús',
        'josé': 'josé',
        'jesé': 'josé',  # Corrección común
        'caviar': 'javier'  # Corrección común
    }
    
    # Dividir por espacios y procesar cada palabra
    palabras = nombre_str.split()
    palabras_procesadas = []
    
    for palabra in palabras:
        if palabra:  # Solo procesar palabras no vacías
            palabra_lower = palabra.lower()
            
            # Aplicar correcciones específicas si existe
            if palabra_lower in correcciones_nombres:
                palabra_corregida = correcciones_nombres[palabra_lower]
            else:
                # Si no hay corrección específica, mantener original
                palabra_corregida = palabra_lower
            
            # Capitalizar
            palabra_final = palabra_corregida[0].upper() + palabra_corregida[1:].lower() if len(palabra_corregida) > 1 else palabra_corregida.upper()
            palabras_procesadas.append(palabra_final)
    
    return ' '.join(palabras_procesadas)

def limpiar_tablas():
    """Limpia las tablas respetando las claves foráneas"""
    url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(
        url,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )
    
    with engine.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        conn.execute(text("DROP TABLE IF EXISTS operariosxturno"))
        conn.execute(text("DROP TABLE IF EXISTS empleadosproduccion"))
        conn.execute(text("DROP TABLE IF EXISTS empleadosapoyoproduccion"))
        conn.execute(text("DROP TABLE IF EXISTS rolesproduccion"))
        conn.execute(text("DROP TABLE IF EXISTS rolesapoyoproduccion"))
        conn.execute(text("DROP TABLE IF EXISTS gruposproduccion"))
        conn.execute(text("DROP TABLE IF EXISTS gruposapoyoproduccion"))
        conn.execute(text("DROP TABLE IF EXISTS responsablecontrolproduccion"))
        
        # Eliminar y recrear tablas actuales
        conn.execute(text("DROP TABLE IF EXISTS roles"))
        conn.execute(text("DROP TABLE IF EXISTS gruposasignacion"))
        conn.execute(text("DROP TABLE IF EXISTS grupostrabajo"))
        conn.execute(text("DROP TABLE IF EXISTS centros"))
        conn.execute(text("DROP TABLE IF EXISTS empleados"))
        
        # Reactivar verificación de claves foráneas
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        
        conn.commit()
    
    print("🧹 Tablas limpiadas correctamente (base de datos principal).")

def limpiar_tabla_maquinas():
    """Limpia la tabla de máquinas en su base de datos específica"""
    url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME_MAQUINAS}"
    engine = create_engine(
        url,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )
    
    with engine.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        conn.execute(text("TRUNCATE TABLE maquinas"))
        
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        
        conn.commit()
    
    print(f"🧹 Tabla de máquinas limpiada correctamente en: {DB_NAME_MAQUINAS}")

def cargar_centros():
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME]
    if not all(required_vars):
        print("❌ ERROR: Faltan variables de entorno en el archivo .env")
        sys.exit(1)

    CSV_PATH = './CSV/Centros.csv'

    df = pd.read_csv(CSV_PATH, sep=',', quotechar='"', skipinitialspace=True)
    df.columns = df.columns.str.strip()

    # 🧪 Mostrar columnas para verificación
    print("Columnas detectadas en Centros:", df.columns.tolist())

    # 🔌 Crear motor de conexión con SSL deshabilitado = False (requerido por Azure)
    url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(
        url,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # 🚀 Subir datos a la base de datos con claves foráneas desactivadas
    with engine.connect() as conn:
        # Desactivar verificación de claves foráneas temporalmente
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # 🏗️ Crear tabla centros si no existe
        print("📋 Creando tabla centros si no existe...")
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS centros (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100)
            )
        """))
        
        # Insertar datos
        df.to_sql(
            name='centros',  # Nombre de tu tabla
            con=conn,
            if_exists='append',  # Agregar datos
            index=False
        )
        
        # Reactivar verificación de claves foráneas
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        
        conn.commit()

    print("✅ Datos de Centros cargados correctamente en la base de datos.")

def cargar_grupos_trabajo():
    # ✅ Verificación de variables .env
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME]
    if not all(required_vars):
        print("❌ ERROR: Faltan variables de entorno en el archivo .env")
        sys.exit(1)

    # 📁 Ruta del CSV local
    CSV_PATH = './CSV/GruposTrabajo.csv'

    # 🧼 Leer CSV y limpiar encabezados (manejo de comas en los campos)
    df = pd.read_csv(CSV_PATH, sep=',', quotechar='"', skipinitialspace=True)
    df.columns = df.columns.str.strip()

    # 🧹 Filtrar filas con valores vacíos solo en nombre (permitir idDepartamento NULL)
    print(f"📊 Registros originales: {len(df)}")
    df = df.dropna(subset=['nombre'])  # Solo filtrar por nombre
    df = df[df['nombre'].str.strip() != '']  # Eliminar nombres vacíos
    print(f"📊 Registros después de filtrar nombres vacíos: {len(df)}")

    # 🧪 Mostrar columnas para verificación
    print("Columnas detectadas en Grupos Trabajo:", df.columns.tolist())

    # 🔌 Crear motor de conexión con SSL deshabilitado = False (requerido por Azure)
    url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(
        url,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # 🚀 Subir datos a la base de datos con claves foráneas desactivadas
    with engine.connect() as conn:
        # Desactivar verificación de claves foráneas temporalmente
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # 🏗️ Crear tabla grupostrabajo si no existe
        print("📋 Creando tabla grupostrabajo si no existe...")
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS grupostrabajo (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                idDepartamento INT NULL,
                INDEX idx_departamento (idDepartamento)
            )
        """))
        
        # Insertar datos (sin incluir columna id ya que es autoincrement)
        df.to_sql(
            name='grupostrabajo',  # Nombre de tu tabla
            con=conn,
            if_exists='append',  # Agregar datos
            index=False
        )
        
        # Reactivar verificación de claves foráneas
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        
        conn.commit()

    print("✅ Datos de Grupos Trabajo cargados correctamente en la base de datos.")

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
    # Leer como una sola columna para evitar problemas con comas en los nombres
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
    df = df.dropna(subset=['nombre'])  # Solo filtrar por nombre
    df = df[df['nombre'].str.strip() != '']  # Eliminar nombres vacíos
    print(f"📊 Registros después de filtrar nombres vacíos: {len(df)}")

    # 🧪 Mostrar columnas para verificación
    print("Columnas detectadas en Grupos Asignación:", df.columns.tolist())

    # 🔌 Crear motor de conexión con SSL deshabilitado = False (requerido por Azure)
    url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(
        url,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # 🚀 Subir datos a la base de datos con claves foráneas desactivadas
    with engine.connect() as conn:
        # Desactivar verificación de claves foráneas temporalmente
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # 🏗️ Crear tabla gruposasignacion si no existe
        print("📋 Creando tabla gruposasignacion si no existe...")
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS gruposasignacion (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                INDEX idx_nombre (nombre)
            )
        """))
        
        # Insertar datos (sin incluir columna id ya que es autoincrement)
        df.to_sql(
            name='gruposasignacion',  # Nombre de tu tabla
            con=conn,
            if_exists='append',  # Agregar datos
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

    # 🔌 Crear motor de conexión con SSL deshabilitado = False (requerido por Azure)
    url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(
        url,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # 🚀 Subir datos a la base de datos con claves foráneas desactivadas
    with engine.connect() as conn:
        # Desactivar verificación de claves foráneas temporalmente
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # 🏗️ Crear tabla roles si no existe
        print("📋 Creando tabla roles si no existe...")
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS roles (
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

def cargar_maquinas():
    # ✅ Verificación de variables .env
    # ⚠️ NOTA: La tabla maquinas ahora está en infraestructuracomun, no en DB_NAME_MAQUINAS
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME_MAQUINAS]
    if not all(required_vars):
        print("❌ ERROR: Faltan variables de entorno en el archivo .env")
        sys.exit(1)

    # 📁 Ruta del CSV local
    CSV_PATH = './CSV/Maquinas.csv'

    # 🧼 Leer CSV y limpiar encabezados
    df = pd.read_csv(CSV_PATH)
    df.columns = df.columns.str.strip()

    # 🔄 Renombrar columna para que coincida con la estructura de la tabla
    df = df.rename(columns={'idGrupo': 'grupoId'})

    # 🧪 Mostrar columnas para verificación
    print("Columnas detectadas en Máquinas:", df.columns.tolist())

    # 🔌 Crear motor de conexión con SSL deshabilitado = False (requerido por Azure)
    # 🗂️ Conectando a la base de datos de máquinas (ahora en infraestructuracomun)
    url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME_MAQUINAS}"
    engine = create_engine(
        url,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # 🚀 Subir datos a la base de datos con claves foráneas desactivadas
    with engine.connect() as conn:
        # Desactivar verificación de claves foráneas temporalmente
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # Insertar datos
        df.to_sql(
            name='maquinas',  # Nombre de tu tabla
            con=conn,
            if_exists='append',  # Agregar datos
            index=False
        )
        
        # Reactivar verificación de claves foráneas
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        
        conn.commit()

    print(f"✅ Datos de Máquinas cargados correctamente en la base de datos: {DB_NAME_MAQUINAS}")
    print("📋 NOTA: Esta tabla ahora se considera parte de infraestructuracomun según la nueva organización")

def cargar_operarios_x_turno():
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
    # Si la columna id_rol tiene valores vacíos, convertirlos a NULL
    if 'id_rol' in df.columns:
        df['id_rol'] = df['id_rol'].replace('', None)
        df['id_rol'] = pd.to_numeric(df['id_rol'], errors='coerce')
    
    # Si la columna n_operarios tiene valores vacíos, usar valor por defecto 1
    if 'n_operarios' in df.columns:
        df['n_operarios'] = df['n_operarios'].replace('', 1)
        df['n_operarios'] = pd.to_numeric(df['n_operarios'], errors='coerce').fillna(1).astype(int)
    
    # 🔄 Renombrar columnas para que coincidan con la estructura de la tabla
    df = df.rename(columns={
        'horas': 'Horas',
        'n_operarios': 'n_operarios'
    })

    # 🧪 Mostrar columnas para verificación
    print("Columnas detectadas en Operarios X Turno:", df.columns.tolist())
    print(f"📊 Registros originales: {len(df)}")
    
    # 📊 Mostrar estadísticas de la nueva columna id_rol
    if 'id_rol' in df.columns:
        valores_nulos = df['id_rol'].isnull().sum()
        valores_validos = df['id_rol'].notna().sum()
        print(f"📈 Columna id_rol: {valores_validos} valores válidos, {valores_nulos} valores NULL")
        
        # Mostrar roles únicos encontrados
        roles_unicos = df['id_rol'].dropna().unique()
        print(f"🎯 Roles únicos encontrados: {sorted(roles_unicos)}")
    
    # Filtrar registros con datos mínimos requeridos (permitir idMaquina NULL)
    df_original_len = len(df)
    # No filtrar por idMaquina ya que ahora puede ser NULL
    # Solo mantener registros que al menos tengan n_operarios válido
    df = df[df['n_operarios'].notna()]
    if len(df) < df_original_len:
        print(f"⚠️  Se filtraron {df_original_len - len(df)} registros sin n_operarios válido")

    # 🔌 Crear motor de conexión con SSL deshabilitado = False (requerido por Azure)
    url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(
        url,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # 🚀 Subir datos a la base de datos con claves foráneas desactivadas
    with engine.connect() as conn:
        # Desactivar verificación de claves foráneas temporalmente
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # 🏗️ Crear tabla operariosxturno si no existe
        print("📋 Creando tabla operariosxturno si no existe...")
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS operariosxturno (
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
        
        # Insertar datos con las nuevas columnas (nombre_rol y grupos de asignación)
        df.to_sql(
            name='operariosxturno',  # Nombre de tu tabla
            con=conn,
            if_exists='append',  # Agregar datos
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

def cargar_empleados():
    """Carga empleados desde DB_NAME_MAQUINAS a la base de datos principal con campos id_grupo_asignacion y grupo_asignacion"""
    # ✅ Verificación de variables .env
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME, DB_NAME_MAQUINAS]
    if not all(required_vars):
        print("❌ ERROR: Faltan variables de entorno en el archivo .env")
        sys.exit(1)

    print("🔄 Cargando empleados desde base de datos de máquinas...")

    # 🔌 Crear motor de conexión a la base de datos de máquinas (origen)
    url_maquinas = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME_MAQUINAS}"
    engine_maquinas = create_engine(
        url_maquinas,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # 🔌 Crear motor de conexión a la base de datos principal (destino)
    url_principal = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine_principal = create_engine(
        url_principal,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # 📊 Leer datos de la tabla empleados en DB_NAME_MAQUINAS
    with engine_maquinas.connect() as conn_origen:
        # Consultar empleados con los campos requeridos (solo empleados activos)
        # Procesaremos la capitalización en Python para mejor control
        query = text("""
            SELECT 
                id,
                TRIM(nombre) AS nombre,
                TRIM(apellido_1) AS apellido_1,
                TRIM(apellido_2) AS apellido_2,
                idDepartamento as id_departamento,
                baja
            FROM empleados
            WHERE baja = 0
        """)
        
        result = conn_origen.execute(query)
        empleados_data = result.fetchall()
        column_names = result.keys()
        
        print(f"📊 Encontrados {len(empleados_data)} empleados en {DB_NAME_MAQUINAS}")

    # 🏗️ Crear tabla empleados en base de datos principal y cargar datos
    with engine_principal.connect() as conn_destino:
        # Desactivar verificación de claves foráneas temporalmente
        conn_destino.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # 🏗️ Crear tabla empleados si no existe
        print("📋 Creando tabla empleados si no existe...")
        conn_destino.execute(text("""
            CREATE TABLE IF NOT EXISTS empleados (
                id BIGINT PRIMARY KEY,
                nombre VARCHAR(100),
                apellido_1 VARCHAR(100),
                apellido_2 VARCHAR(100),
                id_departamento BIGINT,
                baja BOOLEAN,
                id_grupo_asignacion INT NULL,
                grupo_asignacion VARCHAR(100) NULL,
                rol VARCHAR(100) NULL,
                id_rol INT NULL,
                estado VARCHAR(100) NULL,
                mostrable INT NULL,
                INDEX idx_departamento (id_departamento),
                INDEX idx_id_grupo_asignacion (id_grupo_asignacion),
                INDEX idx_grupo_asignacion (grupo_asignacion),
                INDEX idx_rol (rol),
                INDEX idx_id_rol (id_rol),
                INDEX idx_estado (estado),
                INDEX idx_mostrable (mostrable),
                FOREIGN KEY (id_rol) REFERENCES roles(id)
            )
        """))
        
        # 📊 Insertar solo campos básicos, los demás se quedan en NULL
        print("📤 Insertando empleados en tabla (solo campos básicos)...")
        insert_query = text("""
            INSERT INTO empleados (id, nombre, apellido_1, apellido_2, id_departamento, baja)
            VALUES (:id, :nombre, :apellido_1, :apellido_2, :id_departamento, :baja)
        """)
        
        # Convertir datos a lista de diccionarios aplicando capitalización
        empleados_dict_list = []
        for row in empleados_data:
            empleado_dict = {}
            for i, column_name in enumerate(column_names):
                if column_name in ['nombre', 'apellido_1', 'apellido_2']:
                    # Aplicar capitalización correcta a nombres y apellidos
                    empleado_dict[column_name] = capitalizar_nombre(row[i])
                else:
                    empleado_dict[column_name] = row[i]
            empleados_dict_list.append(empleado_dict)
        
        # Ejecutar inserción en lotes
        conn_destino.execute(insert_query, empleados_dict_list)
        
        # Reactivar verificación de claves foráneas
        conn_destino.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        
        conn_destino.commit()
        
        # 📈 Verificar cantidad de registros insertados
        result = conn_destino.execute(text("SELECT COUNT(*) FROM empleados"))
        count = result.fetchone()[0]
        
        print(f"✅ {count} empleados cargados correctamente con campos básicos. Campos id_grupo_asignacion, grupo_asignacion, rol, id_rol y estado quedan en NULL.")

def actualizar_empleados_con_lista():
    """Actualiza empleados con datos desde 'Lista de empleados.csv'"""
    # ✅ Verificación de variables .env
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME]
    if not all(required_vars):
        print("❌ ERROR: Faltan variables de entorno en el archivo .env")
        sys.exit(1)

    # 📁 Ruta del CSV de lista de empleados
    CSV_PATH = './Lista de empleados.csv'

    print("🔄 Actualizando empleados desde 'Lista de empleados.csv'...")

    # 🧼 Leer CSV
    df = pd.read_csv(CSV_PATH)
    df.columns = df.columns.str.strip()

    # 🧹 Filtrar registros válidos
    df = df[df['id'].notna()]
    df = df[pd.to_numeric(df['id'], errors='coerce').notna()]  # Solo IDs numéricos válidos
    
    print(f"📊 Registros originales: {len(df)}")

    # 🎯 Manejar duplicados: si un empleado aparece varias veces, dejarlo sin rol
    duplicados_count = {}
    for index, row in df.iterrows():
        id_empleado = int(row['id'])
        duplicados_count[id_empleado] = duplicados_count.get(id_empleado, 0) + 1
    
    ids_duplicados = {id_emp for id_emp, count in duplicados_count.items() if count > 1}
    print(f"⚠️  {len(ids_duplicados)} empleados aparecen duplicados")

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

    # 🚀 Actualizar empleados
    actualizados = 0
    no_encontrados = 0
    ids_procesados = set()
    
    with engine.connect() as conn:
        for index, row in df.iterrows():
            id_empleado = int(row['id'])
            
            # Si ya procesamos este empleado, saltar
            if id_empleado in ids_procesados:
                continue
            
            ids_procesados.add(id_empleado)
            
            # Leer datos del CSV
            estado_original = str(row['estado']).strip() if pd.notna(row['estado']) else None
            id_rol_csv = int(row['id_rol']) if pd.notna(row['id_rol']) and str(row['id_rol']).strip() != '' else None
            id_grupo_asignacion_csv = int(row['id_grupo_asignacion']) if pd.notna(row['id_grupo_asignacion']) and str(row['id_grupo_asignacion']).strip() != '' else None
            
            # 📋 REGLAS DE NEGOCIO:
            
            # 1. Si estado = "OTRO DPTO" → cambiar a "PENDIENTE"
            if estado_original == 'OTRO DPTO':
                estado = 'PENDIENTE'
            else:
                estado = estado_original
            
            # 2. Si el empleado aparece duplicado → sin rol, con grupo asignación y estado PENDIENTE
            if id_empleado in ids_duplicados:
                id_rol = None
                rol = None
                id_grupo_asignacion = id_grupo_asignacion_csv
                # Obtener nombre del grupo
                grupo_asignacion = None
                if id_grupo_asignacion:
                    result_grupo = conn.execute(text("""
                        SELECT nombre FROM gruposasignacion 
                        WHERE id = :id_grupo
                        LIMIT 1
                    """), {'id_grupo': id_grupo_asignacion})
                    grupo_row = result_grupo.fetchone()
                    if grupo_row:
                        grupo_asignacion = grupo_row[0]
                estado = 'PENDIENTE'
            else:
                # 3. Empleado NO duplicado: usar id_rol del CSV
                id_rol = id_rol_csv
                rol = None
                id_grupo_asignacion = id_grupo_asignacion_csv
                grupo_asignacion = None
                
                # Obtener información del rol si existe
                if id_rol:
                    result_rol = conn.execute(text("""
                        SELECT r.nombre, r.idGrupoAsignacion, r.nombreGrupoAsignacion
                        FROM roles r
                        WHERE r.id = :id_rol
                        LIMIT 1
                    """), {'id_rol': id_rol})
                    
                    rol_row = result_rol.fetchone()
                    if rol_row:
                        rol = rol_row[0]
                        # Si el CSV no tiene grupo, usar el del rol
                        if not id_grupo_asignacion:
                            id_grupo_asignacion = rol_row[1]
                            grupo_asignacion = rol_row[2]
                        else:
                            # Si CSV tiene grupo, obtener su nombre
                            result_grupo = conn.execute(text("""
                                SELECT nombre FROM gruposasignacion 
                                WHERE id = :id_grupo
                                LIMIT 1
                            """), {'id_grupo': id_grupo_asignacion})
                            grupo_row = result_grupo.fetchone()
                            if grupo_row:
                                grupo_asignacion = grupo_row[0]
                elif id_grupo_asignacion:
                    # Sin rol pero con grupo: obtener nombre del grupo
                    result_grupo = conn.execute(text("""
                        SELECT nombre FROM gruposasignacion 
                        WHERE id = :id_grupo
                        LIMIT 1
                    """), {'id_grupo': id_grupo_asignacion})
                    grupo_row = result_grupo.fetchone()
                    if grupo_row:
                        grupo_asignacion = grupo_row[0]
            
            # Verificar si el empleado existe
            result = conn.execute(text("SELECT COUNT(*) FROM empleados WHERE id = :id"), 
                                {'id': id_empleado})
            existe = result.fetchone()[0] > 0
            
            if existe:
                # 4. Actualizar empleado con mostrable = 1 (todos en la lista son mostrables)
                conn.execute(text("""
                    UPDATE empleados 
                    SET estado = :estado,
                        id_rol = :id_rol,
                        rol = :rol,
                        id_grupo_asignacion = :id_grupo_asignacion,
                        grupo_asignacion = :grupo_asignacion,
                        mostrable = 1
                    WHERE id = :id
                """), {
                    'id': id_empleado,
                    'estado': estado,
                    'id_rol': id_rol,
                    'rol': rol,
                    'id_grupo_asignacion': id_grupo_asignacion,
                    'grupo_asignacion': grupo_asignacion
                })
                actualizados += 1
            else:
                no_encontrados += 1
        
        conn.commit()

    print(f"✅ Actualización completada:")
    print(f"   📈 Empleados actualizados: {actualizados}")
    print(f"   🎯 Roles, grupos de asignación y estados asignados desde CSV")
    print(f"   ⚠️  {len(ids_duplicados)} empleados duplicados procesados (sin rol, estado PENDIENTE)")
    print(f"   ✅ Todos marcados como mostrable = 1")
    print(f"   ❓ Empleados no encontrados en BD: {no_encontrados}")

def actualizar_empleados_con_asignaciones():
    """Actualiza empleados con datos de grupo, rol y estado desde EmpleadosAsignaciones.csv"""
    # ✅ Verificación de variables .env
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME]
    if not all(required_vars):
        print("❌ ERROR: Faltan variables de entorno en el archivo .env")
        sys.exit(1)

    # 📁 Ruta del CSV de asignaciones
    CSV_PATH = './EmpleadosAsignaciones.csv'

    print("🔄 Actualizando empleados con asignaciones de grupos, roles y estados...")

    # 🧼 Leer CSV de asignaciones
    df = pd.read_csv(CSV_PATH)
    df.columns = df.columns.str.strip()

    # 🧹 Filtrar registros con IdEmpleado válido y limpiar última fila si es encabezado
    df = df[df['IdEmpleado'].notna()]
    df = df[df['IdEmpleado'] != 'IdEmpleado']  # Eliminar encabezados duplicados
    df = df[pd.to_numeric(df['IdEmpleado'], errors='coerce').notna()]  # Solo IDs numéricos válidos

    print(f"📊 Registros de asignaciones a procesar: {len(df)}")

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

    # 🚀 Actualizar empleados con las asignaciones
    actualizados = 0
    no_encontrados = 0
    
    with engine.connect() as conn:
        for index, row in df.iterrows():
            id_empleado = row['IdEmpleado']
            id_grupo_trabajo = row['IdGrupoTrabajo'] if pd.notna(row['IdGrupoTrabajo']) else None
            estado = row['Estado'] if pd.notna(row['Estado']) else None
            
            # 🎨 Formatear rol: primera letra de cada palabra mayúscula, resto minúsculas
            rol_original = row['Rol'] if pd.notna(row['Rol']) and str(row['Rol']).strip() != '' else None
            rol = None
            id_rol = None
            
            if rol_original:
                # Aplicar formato de capitalización usando la función auxiliar
                rol = capitalizar_nombre(rol_original.strip())
                
                # 🔍 Buscar id_rol en la tabla roles
                result_rol = conn.execute(text("""
                    SELECT id FROM roles 
                    WHERE LOWER(nombre) = LOWER(:nombre_rol)
                    LIMIT 1
                """), {'nombre_rol': rol_original.strip()})
                
                rol_row = result_rol.fetchone()
                if rol_row:
                    id_rol = rol_row[0]
            
            # Verificar si el empleado existe
            result = conn.execute(text("SELECT COUNT(*) FROM empleados WHERE id = :id"), 
                                {'id': id_empleado})
            existe = result.fetchone()[0] > 0
            
            if existe:
                # Actualizar empleado con rol formateado e id_rol
                conn.execute(text("""
                    UPDATE empleados 
                    SET grupo_de_trabajo = :grupo_de_trabajo,
                        rol = :rol,
                        id_rol = :id_rol,
                        estado = :estado
                    WHERE id = :id
                """), {
                    'id': id_empleado,
                    'grupo_de_trabajo': id_grupo_trabajo,
                    'rol': rol,
                    'id_rol': id_rol,
                    'estado': estado
                })
                actualizados += 1
            else:
                no_encontrados += 1
        
        conn.commit()

    print(f"✅ Actualización completada:")
    print(f"   📈 Empleados actualizados: {actualizados}")
    print(f"   🎯 Roles formateados (primera mayúscula) e IDs de rol asignados")
    print(f"   ❓ Empleados no encontrados en BD: {no_encontrados}")

if __name__ == "__main__":
    try:
        print("🔄 Iniciando proceso de limpieza...")
        # Limpiar tablas primero
        limpiar_tablas()
        print("✅ Limpieza de base de datos principal completada")
        
        limpiar_tabla_maquinas()
        print("✅ Limpieza de base de datos de máquinas completada")
        
        # Cargar datos en orden de dependencias
        print("🔄 Cargando centros...")
        cargar_centros()
        
        print("🔄 Cargando grupos trabajo...")
        cargar_grupos_trabajo()
        
        print("🔄 Cargando grupos asignación...")
        cargar_grupos_asignacion()
        
        print("🔄 Cargando empleados...")
        cargar_empleados()
        
        print("🔄 Cargando roles...")
        cargar_roles()
        
        print("🔄 Actualizando empleados con Lista de empleados...")
        actualizar_empleados_con_lista()
        
        print("🔄 Cargando máquinas...")
        cargar_maquinas()
        
        print("🔄 Cargando operarios por turno...")
        cargar_operarios_x_turno()
        
        print("🎉 ¡Proceso completado exitosamente!")
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()