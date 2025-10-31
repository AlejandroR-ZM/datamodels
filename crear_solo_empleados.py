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
DB_NAME_MAQUINAS = os.getenv("DB_NAME_MAQUINAS")

def capitalizar_nombre(nombre):
    """
    Capitaliza cada palabra en un nombre y corrige errores ortograficos comunes.
    Enfocado especificamente en nombres y apellidos espanoles.
    Ejemplo: 'jose manuel' -> 'Jose Manuel', 'mauel' -> 'Manuel'
    """
    if not nombre or pd.isna(nombre):
        return nombre
    
    # Convertir a string y limpiar espacios extra
    nombre_str = str(nombre).strip()
    if not nombre_str:
        return nombre_str
    
    # Diccionario de correcciones especificas para nombres/apellidos espanoles
    correcciones_nombres = {
        'mauel': 'manuel',
        'migel': 'miguel',
        'francisko': 'francisco',
        'antono': 'antonio',
        'carles': 'carlos',
        'davd': 'david',
        'pedra': 'pedro',
        'luis': 'luis',
        'marai': 'maria',
        'cristna': 'cristina',
        'garsia': 'garcia',
        'rodrigez': 'rodriguez',
        'fernadez': 'fernandez',
        'martines': 'martinez',
        'gonzales': 'gonzalez',
        'sanches': 'sanchez',
        'peres': 'perez',
        'gomes': 'gomez',
        'hernandes': 'hernandez',
        'alvares': 'alvarez',
        'munos': 'munoz',
        'gutierres': 'gutierrez',
        'vasques': 'vazquez',
        'dominges': 'dominguez',
        'javier': 'javier',
        'angel': 'angel',
        'rafael': 'rafael',
        'jesus': 'jesus',
        'jose': 'jose',
        'jese': 'jose',
        'caviar': 'javier'
    }
    
    # Dividir por espacios y procesar cada palabra
    palabras = nombre_str.split()
    palabras_procesadas = []
    
    for palabra in palabras:
        if palabra:  # Solo procesar palabras no vacias
            palabra_lower = palabra.lower()
            
            # Aplicar correcciones especificas si existe
            if palabra_lower in correcciones_nombres:
                palabra_corregida = correcciones_nombres[palabra_lower]
            else:
                # Si no hay correccion especifica, mantener original
                palabra_corregida = palabra_lower
            
            # Capitalizar
            palabra_final = palabra_corregida[0].upper() + palabra_corregida[1:].lower() if len(palabra_corregida) > 1 else palabra_corregida.upper()
            palabras_procesadas.append(palabra_final)
    
    return ' '.join(palabras_procesadas)

def limpiar_tabla_empleados():
    """Limpia la tabla empleados en la base de datos principal"""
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
        conn.execute(text("DROP TABLE IF EXISTS empleados"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        conn.commit()
    
    print("Tabla 'empleados' limpiada correctamente.")

def cargar_empleados_script():
    """Carga empleados desde DB_NAME_MAQUINAS a la base de datos principal con campos id_grupo_asignacion y grupo_asignacion"""
    # Verificacion de variables .env
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME, DB_NAME_MAQUINAS]
    if not all(required_vars):
        print("ERROR: Faltan variables de entorno en el archivo .env")
        print("   Se requiere: DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME, DB_NAME_MAQUINAS")
        sys.exit(1)

    print("Cargando empleados desde base de datos de maquinas...")

    # Crear motor de conexion a la base de datos de maquinas (origen)
    url_maquinas = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME_MAQUINAS}"
    engine_maquinas = create_engine(
        url_maquinas,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # Crear motor de conexion a la base de datos principal (destino)
    url_principal = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine_principal = create_engine(
        url_principal,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # Leer datos de la tabla empleados en DB_NAME_MAQUINAS
    with engine_maquinas.connect() as conn_origen:
        # Consultar empleados con los campos requeridos (solo empleados activos)
        # Procesaremos la capitalizacion en Python para mejor control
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
        
        print(f"Encontrados {len(empleados_data)} empleados en {DB_NAME_MAQUINAS}")

    # Crear tabla empleados en base de datos principal y cargar datos
    with engine_principal.connect() as conn_destino:
        # Desactivar verificacion de claves foraneas temporalmente
        conn_destino.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        
        # Crear tabla empleados si no existe
        print("Creando tabla empleados si no existe...")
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
        
        # Insertar solo campos basicos, los demas se quedan en NULL
        print("Insertando empleados en tabla (solo campos basicos)...")
        insert_query = text("""
            INSERT INTO empleados (id, nombre, apellido_1, apellido_2, id_departamento, baja)
            VALUES (:id, :nombre, :apellido_1, :apellido_2, :id_departamento, :baja)
        """)
        
        # Convertir datos a lista de diccionarios aplicando capitalizacion
        empleados_dict_list = []
        for row in empleados_data:
            empleado_dict = {}
            for i, column_name in enumerate(column_names):
                if column_name in ['nombre', 'apellido_1', 'apellido_2']:
                    # Aplicar capitalizacion correcta a nombres y apellidos
                    empleado_dict[column_name] = capitalizar_nombre(row[i])
                else:
                    empleado_dict[column_name] = row[i]
            empleados_dict_list.append(empleado_dict)
        
        # Ejecutar insercion en lotes
        conn_destino.execute(insert_query, empleados_dict_list)
        
        # Reactivar verificacion de claves foraneas
        conn_destino.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        
        conn_destino.commit()
        
        # Verificar cantidad de registros insertados
        result = conn_destino.execute(text("SELECT COUNT(*) FROM empleados"))
        count = result.fetchone()[0]
        
        print(f"{count} empleados cargados correctamente con campos basicos.")
        print("Campos id_grupo_asignacion, grupo_asignacion, rol, id_rol, estado y mostrable quedan en NULL.")

def actualizar_empleados_con_lista_script():
    """Actualiza empleados con datos desde 'Lista de empleados.csv'"""
    # Verificacion de variables .env
    required_vars = [DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME]
    if not all(required_vars):
        print("ERROR: Faltan variables de entorno en el archivo .env")
        sys.exit(1)

    # Ruta del CSV de lista de empleados
    CSV_PATH = './Lista de empleados.csv'

    print("Actualizando empleados desde 'Lista de empleados.csv'...")

    # Leer CSV
    df = pd.read_csv(CSV_PATH)
    df.columns = df.columns.str.strip()

    # Filtrar registros validos
    df = df[df['id'].notna()]
    df = df[pd.to_numeric(df['id'], errors='coerce').notna()]  # Solo IDs numericos validos
    
    print(f"Registros originales: {len(df)}")

    # Manejar duplicados: si un empleado aparece varias veces, dejarlo sin rol
    duplicados_count = {}
    for index, row in df.iterrows():
        id_empleado = int(row['id'])
        duplicados_count[id_empleado] = duplicados_count.get(id_empleado, 0) + 1
    
    ids_duplicados = {id_emp for id_emp, count in duplicados_count.items() if count > 1}
    print(f"{len(ids_duplicados)} empleados aparecen duplicados")

    # Crear motor de conexion
    url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(
        url,
        connect_args={
            "ssl": {
                "ssl_disabled": False
            }
        }
    )

    # Actualizar empleados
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
            
            # REGLAS DE NEGOCIO:
            
            # 1. Si estado = "OTRO DPTO" -> cambiar a "PENDIENTE"
            if estado_original == 'OTRO DPTO':
                estado = 'PENDIENTE'
            else:
                estado = estado_original
            
            # 2. Si el empleado aparece duplicado -> sin rol, con grupo asignacion y estado PENDIENTE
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
                
                # Obtener informacion del rol si existe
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

    print(f"Actualizacion completada:")
    print(f"   Empleados actualizados: {actualizados}")
    print(f"   Roles, grupos de asignacion y estados asignados desde CSV")
    print(f"   {len(ids_duplicados)} empleados duplicados procesados (sin rol, estado PENDIENTE)")
    print(f"   Todos marcados como mostrable = 1")
    print(f"   Empleados no encontrados en BD: {no_encontrados}")

if __name__ == "__main__":
    try:
        print("Iniciando proceso de creacion de tabla empleados...")
        print("NOTA: Este script requiere que las tablas 'roles' y 'gruposasignacion' ya existan")
        print("      Si no existen, ejecuta primero: python crear_solo_roles.py")
        print(f"Base de datos origen: {os.getenv('DB_NAME_MAQUINAS')}")
        print(f"Base de datos destino: {os.getenv('DB_NAME')}\n")
        
        limpiar_tabla_empleados()
        cargar_empleados_script()
        actualizar_empleados_con_lista_script()
        
        print("\nProceso completado exitosamente!")
        print("Tabla creada: empleados")
        print(f"Ubicacion: {os.getenv('DB_NAME')}.empleados")
        
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        import traceback
        traceback.print_exc()

