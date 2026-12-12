import streamlit as st
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import ThreadedConnectionPool
from contextlib import contextmanager
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo
from decimal import Decimal
from html import escape
import re
import hashlib
import hmac
import secrets

# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

st.set_page_config(
    page_title="Peluquería",
    page_icon="💈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================
# DISEÑO NEGRO Y DORADO
# ============================================================

st.markdown("""
<style>
:root {--cream:#f4f4f5;--muted:#aeb5bf;--champagne-light:#e2c48e;--line:#39414c;}
.stApp {background:#141619;color:var(--cream);font-family:system-ui,sans-serif;}
header[data-testid="stHeader"] {background:#141619;}
.block-container {max-width:1100px;padding:2rem 1.5rem 2rem;}
h1,h2,h3,h4 {color:var(--champagne-light)!important;font-family:system-ui,sans-serif;}
.stButton button, .stFormSubmitButton button {background:#303b49;color:white!important;border:1px solid #536173;border-radius:12px;min-height:56px;font-size:17px;font-weight:650;width:100%;white-space:normal;}
.stButton button:hover,.stFormSubmitButton button:hover {filter:brightness(1.2);border-color:#e2c48e;color:white!important;}
.stButton button p,.stFormSubmitButton button p {font-size:inherit;color:inherit;}
.stButton button[kind="primary"],.stFormSubmitButton button {background:#24634a;}
.st-key-menu_publico button,.st-key-menu_admin button {min-height:108px;font-size:20px;}
.st-key-menu_publico [class*="st-key-nav_Reservar"] button,.st-key-menu_admin .st-key-admin_caja button {background:#24634a;}
.st-key-menu_publico [class*="st-key-nav_Servicios"] button,.st-key-menu_admin .st-key-admin_citas button {background:#294c70;}
.st-key-menu_publico .st-key-nav_Inicio button,.st-key-menu_admin .st-key-admin_servicios button {background:#73582d;}
.st-key-menu_admin .st-key-admin_productos button {background:#654574;}
.st-key-menu_admin .st-key-admin_salir button {background:#783939;}
.st-key-menu_publico [data-testid="stHorizontalBlock"],.st-key-menu_admin [data-testid="stHorizontalBlock"] {display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px!important;}
.st-key-menu_publico [data-testid="stColumn"],.st-key-menu_admin [data-testid="stColumn"] {width:100%!important;min-width:0!important;}
[data-testid="stMetric"],.info-card,[data-testid="stForm"] {background:#222831;border:1px solid #39414c;border-radius:12px;padding:18px;}
[data-testid="stMetricValue"] {color:#e2c48e;}
[data-testid="stMetricLabel"] {color:#e5e7eb;}
[data-baseweb="input"],[data-baseweb="select"],[data-baseweb="textarea"] {min-height:48px;}
[data-testid="stWidgetLabel"] p {font-size:16px;}
.section-title {margin:16px 0;text-align:center;}.section-title p,.small-text {color:#aeb5bf;}
.gold-line {height:2px;width:48px;background:#e2c48e;margin:12px auto;}
.footer {text-align:center;color:#aeb5bf;margin-top:24px;padding:16px;border-top:1px solid #39414c;}
.service-grid {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;}.service-grid .info-card {text-align:center;overflow-wrap:anywhere;}
@media(max-width:768px){.block-container{padding:1rem .75rem 2rem;}.st-key-menu_publico button,.st-key-menu_admin button{min-height:92px;font-size:16px;}.info-card{padding:12px;} .service-grid h3{font-size:16px;} [data-testid="stMetricValue"]{font-size:1.4rem;}}

.st-key-agenda_visual [data-testid="stHorizontalBlock"] {display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px!important;}
.st-key-agenda_visual [data-testid="stColumn"] {width:100%!important;min-width:0!important;}
.st-key-agenda_visual button {min-height:78px;font-size:16px;padding:8px;}
.st-key-agenda_visual [class*="st-key-agenda_libre_"] button {background:#246747;}
.st-key-agenda_visual [class*="st-key-agenda_reservada_"] button {background:#963c3c;}
.st-key-agenda_visual [class*="st-key-agenda_pendiente_"] button {background:#8a6015;}
.st-key-agenda_visual [class*="st-key-agenda_cobrada_"] button {background:#235c92;}
.st-key-agenda_visual button[kind="primary"] {outline:3px solid #e2c48e;outline-offset:-3px;}
@media(max-width:600px){.st-key-agenda_visual button{font-size:13px;min-height:72px;}}

.st-key-reserva_servicios [data-testid="stHorizontalBlock"], .st-key-reserva_dias [data-testid="stHorizontalBlock"], .st-key-reserva_horas [data-testid="stHorizontalBlock"] {display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px!important;}
.st-key-reserva_servicios_admin [data-testid="stHorizontalBlock"], .st-key-reserva_servicios [data-testid="stHorizontalBlock"] {display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));}
.st-key-reserva_servicios [data-testid="stColumn"],.st-key-reserva_dias [data-testid="stColumn"],.st-key-reserva_horas [data-testid="stColumn"] {width:100%!important;min-width:0!important;}
.st-key-reserva_servicios_admin button,.st-key-reserva_servicios button {min-height:110px;background:#303b49;}
.st-key-reserva_horas button {background:#246747;min-height:54px;}
.st-key-reserva_horas [class*="st-key-r_ocupada_"] button {background:#963c3c;opacity:.8;}
.st-key-reserva_horas [class*="st-key-r_pasada_"] button {background:#41454b;opacity:.65;}
.st-key-reserva_horas button[kind="primary"],.st-key-reserva_dias button[kind="primary"] {background:#c7ad7b;color:#171713!important;}
@media(max-width:600px){.st-key-reserva_servicios button,.st-key-reserva_dias button,.st-key-reserva_horas button{font-size:14px;padding:6px;}}

/* Contraste de formularios en el tema oscuro, también con tema claro de Streamlit. */
.stApp [data-testid="stWidgetLabel"], .stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stWidgetLabel"] span, .stApp [data-testid="stCheckbox"] label,
.stApp [data-testid="stCheckbox"] label p {color:#f4f4f5!important;font-size:16px!important;font-weight:600;}
.stApp [data-testid="stTextInput"] [data-baseweb="input"] {background:#303b49!important;border-color:#687687!important;}
.stApp [data-testid="stTextInput"] input {background:#303b49!important;color:#ffffff!important;caret-color:#ffffff;font-size:16px!important;}
.stApp [data-testid="stTextInput"] input::placeholder {color:#c6ced8!important;opacity:1;}
[class*="st-key-empleados_"] button {min-height:100px;font-size:19px;}
[class*="st-key-empleados_"] [data-testid="stHorizontalBlock"] {display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;}
[class*="st-key-empleados_"] [data-testid="stColumn"] {width:100%!important;min-width:0!important;}
</style>
""", unsafe_allow_html=True)


# ============================================================
# CONEXIÓN A SUPABASE
# ============================================================

@st.cache_resource(show_spinner=False)
def pool_db():
    return ThreadedConnectionPool(
        1, 10,
        host=st.secrets["DB_HOST"],
        port=st.secrets.get("DB_PORT", 5432),
        database=st.secrets["DB_NAME"],
        user=st.secrets["DB_USER"],
        password=st.secrets["DB_PASSWORD"],
        sslmode="require",
        connect_timeout=15
    )


@contextmanager
def conectar_db():
    pool = pool_db()
    conexion = pool.getconn()
    descartar = False
    try:
        if conexion.closed:
            pool.putconn(conexion, close=True)
            conexion = pool.getconn()
        yield conexion
    except (psycopg2.OperationalError, psycopg2.InterfaceError):
        descartar = True
        raise
    finally:
        pool.putconn(conexion, close=descartar or bool(conexion.closed))


def consultar(sql, parametros=None):
    with conectar_db() as conexion:
        with conexion.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql, parametros or ())
            resultado = cursor.fetchall()
            return [dict(fila) for fila in resultado]



def ejecutar(sql, parametros=None):
    with conectar_db() as conexion:
        try:
            with conexion.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(sql, parametros or ())
                resultado = None
                if cursor.description:
                    resultado = cursor.fetchall()
                conexion.commit()
                return [dict(fila) for fila in resultado] if resultado else []
        except Exception:
            conexion.rollback()
            raise



def euros(valor):
    try:
        return f"{float(valor):,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return "0,00 €"


# ============================================================
# SEGURIDAD: PIN DEL PROPIETARIO
# ============================================================

def crear_hash_pin(pin, salt=None):
    """Genera un hash PBKDF2 del PIN con una sal aleatoria."""
    if salt is None:
        salt = secrets.token_bytes(16)

    pin_hash = hashlib.pbkdf2_hmac(
        "sha256",
        pin.encode("utf-8"),
        salt,
        600_000
    )

    return salt.hex(), pin_hash.hex()


def obtener_credencial_pin():
    filas = consultar("""
        SELECT salt, pin_hash
        FROM public.seguridad
        WHERE id = 1
    """)

    if not filas:
        return None

    return filas[0]


def verificar_pin(pin):
    credencial = obtener_credencial_pin()

    if not credencial:
        return False

    try:
        salt = bytes.fromhex(credencial["salt"])
        hash_guardado = bytes.fromhex(credencial["pin_hash"])

        hash_introducido = hashlib.pbkdf2_hmac(
            "sha256",
            pin.encode("utf-8"),
            salt,
            600_000
        )

        return hmac.compare_digest(hash_introducido, hash_guardado)

    except (ValueError, TypeError, KeyError):
        return False


def guardar_nuevo_pin(pin):
    salt_hex, hash_hex = crear_hash_pin(pin)

    ejecutar("""
        INSERT INTO public.seguridad (id, salt, pin_hash, actualizado)
        VALUES (1, %s, %s, NOW())
        ON CONFLICT (id)
        DO UPDATE SET
            salt = EXCLUDED.salt,
            pin_hash = EXCLUDED.pin_hash,
            actualizado = NOW()
    """, (salt_hex, hash_hex))


# ============================================================
# INICIALIZACIÓN DE TABLAS
# ============================================================

@st.cache_resource(show_spinner=False)
def inicializar_base_datos():

    with conectar_db() as conexion:

        try:
            with conexion.cursor() as cursor:

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS public.servicios (
                        id SERIAL PRIMARY KEY,
                        nombre VARCHAR(150) NOT NULL UNIQUE,
                        precio NUMERIC(10,2) NOT NULL DEFAULT 0,
                        activo BOOLEAN NOT NULL DEFAULT TRUE
                    );
                """)

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS public.configuracion_web (
                        clave VARCHAR(100) PRIMARY KEY,
                        valor TEXT
                    );
                """)

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS public.citas (
                        id SERIAL PRIMARY KEY,
                        cliente VARCHAR(150) NOT NULL,
                        telefono VARCHAR(50) NOT NULL,
                        servicio VARCHAR(150) NOT NULL,
                        precio NUMERIC(10,2) NOT NULL DEFAULT 0,
                        fecha DATE NOT NULL,
                        hora TIME NOT NULL,
                        pagada BOOLEAN NOT NULL DEFAULT FALSE
                    );
                """)

                cursor.execute("""
                    ALTER TABLE public.citas ADD COLUMN IF NOT EXISTS empleado TEXT NOT NULL DEFAULT 'Edu';
                    CREATE UNIQUE INDEX IF NOT EXISTS uq_citas_empleado_fecha_hora
                    ON public.citas (empleado, fecha, hora);
                    DROP INDEX IF EXISTS public.uq_citas_fecha_hora;
                """)

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS public.productos (
                        id SERIAL PRIMARY KEY,
                        nombre VARCHAR(150) NOT NULL,
                        precio NUMERIC(10,2) NOT NULL DEFAULT 0,
                        activo BOOLEAN NOT NULL DEFAULT TRUE
                    );
                """)

                # Esta tabla guarda el hash del PIN, nunca el PIN en texto plano.
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS public.seguridad (
                        id SMALLINT PRIMARY KEY CHECK (id = 1),
                        salt VARCHAR(64) NOT NULL,
                        pin_hash VARCHAR(128) NOT NULL,
                        actualizado TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    );
                """)

                cursor.execute("""
                    INSERT INTO public.servicios
                        (nombre, precio, activo)
                    VALUES
                        ('Corte de caballero', 12, TRUE),
                        ('Corte infantil', 9, TRUE),
                        ('Arreglo de barba', 7, TRUE),
                        ('Corte + barba', 17, TRUE)
                    ON CONFLICT (nombre) DO NOTHING;
                """)

                valores_iniciales = {
                    "nombre": "PELUQUERÍA",
                    "eslogan": "TU ESTILO, NUESTRA PASIÓN",
                    "descripcion": "Cuidamos cada detalle para que salgas con tu mejor imagen.",
                    "direccion": "",
                    "telefono": "",
                    "whatsapp": "",
                    "horario": "Lunes a viernes: 09:00 - 14:00 y 16:00 - 20:00",
                    "logo": "",
                    "foto_portada": "https://images.unsplash.com/photo-1503951914875-452162b0f3f1?auto=format&fit=crop&w=1800&q=85",
                    "galeria": "",
                    "sobre_nosotros": "Somos una peluquería dedicada al cuidado de tu imagen. Nuestro objetivo es ofrecerte un servicio profesional y personalizado."
                }

                for clave, valor in valores_iniciales.items():
                    cursor.execute("""
                        INSERT INTO public.configuracion_web (clave, valor)
                        VALUES (%s, %s)
                        ON CONFLICT (clave) DO NOTHING;
                    """, (clave, valor))

                # Solo se establece el PIN inicial si todavía no existe.
                # Si OWNER_PIN está definido en Streamlit Secrets se utiliza ese valor.
                pin_inicial = str(st.secrets.get("OWNER_PIN", "1234")).strip()
                cursor.execute("""
                    SELECT id
                    FROM public.seguridad
                    WHERE id = 1
                """)
                existe_pin = cursor.fetchone()

                if not existe_pin:
                    salt = secrets.token_bytes(16)
                    pin_hash = hashlib.pbkdf2_hmac(
                        "sha256",
                        pin_inicial.encode("utf-8"),
                        salt,
                        600_000
                    )

                    cursor.execute("""
                        INSERT INTO public.seguridad
                            (id, salt, pin_hash, actualizado)
                        VALUES (1, %s, %s, NOW())
                        ON CONFLICT (id) DO NOTHING
                    """, (salt.hex(), pin_hash.hex()))

            conexion.commit()

        except Exception:
            conexion.rollback()
            raise




# ============================================================
# CONFIGURACIÓN DE LA PELUQUERÍA
# ============================================================

@st.cache_data(ttl=30, show_spinner=False)
def obtener_configuracion():

    filas = consultar("""
        SELECT clave, valor
        FROM public.configuracion_web
    """)

    configuracion = {}

    for fila in filas:
        configuracion[fila["clave"]] = fila["valor"] or ""

    return configuracion


def guardar_configuracion(clave, valor):

    ejecutar("""
        INSERT INTO public.configuracion_web (clave, valor)
        VALUES (%s, %s)
        ON CONFLICT (clave)
        DO UPDATE SET valor = EXCLUDED.valor
    """, (clave, str(valor)))
    obtener_configuracion.clear()


# ============================================================
# SERVICIOS
# ============================================================

def obtener_servicios(activos=False):

    if activos:
        return consultar("""
            SELECT id, nombre, precio, activo
            FROM public.servicios
            WHERE activo = TRUE
            ORDER BY nombre
        """)

    return consultar("""
        SELECT id, nombre, precio, activo
        FROM public.servicios
        ORDER BY nombre
    """)


# ============================================================
# PRODUCTOS
# ============================================================

def obtener_productos(activos=False):

    if activos:
        return consultar("""
            SELECT id, nombre, precio, activo
            FROM public.productos
            WHERE activo = TRUE
            ORDER BY nombre
        """)

    return consultar("""
        SELECT id, nombre, precio, activo
        FROM public.productos
        ORDER BY nombre
    """)


# ============================================================
# HORARIOS DE RESERVA
# ============================================================

def generar_horarios():

    horarios = []

    # Mañana: 09:00 a 14:00
    for minutos in range(9 * 60, 14 * 60, 30):
        hora = time(minutos // 60, minutos % 60)
        horarios.append(hora.strftime("%H:%M"))

    # Tarde: 16:00 a 20:00
    for minutos in range(16 * 60, 20 * 60, 30):
        hora = time(minutos // 60, minutos % 60)
        horarios.append(hora.strftime("%H:%M"))

    return horarios


def hora_texto(valor):
    if hasattr(valor, "strftime"):
        return valor.strftime("%H:%M")
    return str(valor)[:5]


def obtener_horas_ocupadas(fecha_seleccionada, empleado="Edu"):

    filas = consultar("""
        SELECT hora
        FROM public.citas
        WHERE fecha = %s AND empleado = %s
    """, (fecha_seleccionada, empleado))

    return [hora_texto(fila["hora"]) for fila in filas]


def horarios_disponibles(fecha_seleccionada, empleado="Edu"):

    todos = generar_horarios()
    ocupados = obtener_horas_ocupadas(fecha_seleccionada, empleado)

    disponibles = [
        hora for hora in todos
        if hora not in ocupados
    ]

    if fecha_seleccionada == date.today():
        hora_actual = datetime.now().strftime("%H:%M")

        disponibles = [
            hora for hora in disponibles
            if hora > hora_actual
        ]

    return disponibles


# ============================================================
# RESERVA ATÓMICA EN SUPABASE
# ============================================================

def reservar_cita(cliente, telefono, servicio, precio, fecha_reserva, hora_reserva, empleado):
    """Guarda una cita sin permitir duplicados en Supabase/PostgreSQL."""
    with conectar_db() as conexion:
        try:
            with conexion.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    INSERT INTO public.citas
                        (cliente, telefono, servicio, precio, fecha, hora, pagada, empleado)
                    VALUES (%s, %s, %s, %s, %s, %s, FALSE, %s)
                    ON CONFLICT (empleado, fecha, hora) DO NOTHING
                    RETURNING id
                """, (
                    cliente, telefono, servicio, precio,
                    fecha_reserva, hora_reserva, empleado
                ))
                guardada = cursor.fetchone()
            conexion.commit()
            return guardada is not None
        except Exception:
            conexion.rollback()
            raise



# ============================================================
# SESIÓN
# ============================================================

if "pagina" not in st.session_state:
    st.session_state.pagina = "Inicio"

if "admin_autenticado" not in st.session_state:
    st.session_state.admin_autenticado = False

if "mensaje_pin" not in st.session_state:
    st.session_state.mensaje_pin = ""


def ir_a(pagina):
    st.session_state.pagina = pagina
    if pagina == "Reservar":
        st.session_state.pop("reserva_flujo", None)
    if pagina == "Propietario":
        st.session_state.seccion_admin = None
    st.rerun()


# ============================================================
# ENCABEZADO Y NAVEGACIÓN
# ============================================================

def mostrar_encabezado(config):
    nombre = escape(config.get("nombre", "PELUQUERÍA"))
    logo = config.get("logo", "").strip()
    if logo:
        st.image(logo, width=100)
    st.markdown(f"<h1 style='text-align:center'>✂ {nombre}</h1>", unsafe_allow_html=True)
    paginas = [("Reservar", "📅 Reservar cita"), ("Servicios", "✂️ Servicios y precios"),
               ("Inicio", "🏠 Inicio"), ("Propietario", "🔐 Propietario")]
    if st.session_state.pagina == "Inicio":
        with st.container(key="menu_publico"):
            for i in range(0, len(paginas), 2):
                for col, (pagina, texto) in zip(st.columns(2), paginas[i:i+2]):
                    with col:
                        if st.button(texto, key=f"nav_{pagina}", use_container_width=True):
                            ir_a(pagina)
    else:
        if st.button("← Menú principal", key="volver_inicio", use_container_width=True):
            ir_a("Inicio")



# ============================================================
# PIE DE PÁGINA
# ============================================================

def mostrar_footer(config):

    nombre = escape(config.get("nombre", "PELUQUERÍA"))

    st.markdown(f"""
    <div class="footer">
        <strong>{nombre}</strong><br><br>
        Peluquería · Barbería<br>
        <span class="small-text">
        © {datetime.now().year} Todos los derechos reservados
        </span>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# PÁGINA DE INICIO
# ============================================================

def pagina_inicio(config):
    eslogan = escape(config.get("eslogan", ""))
    descripcion = escape(config.get("descripcion", ""))
    st.markdown(f'<div class="section-title"><h2>{eslogan}</h2><p>{descripcion}</p></div>', unsafe_allow_html=True)



# ============================================================
# PÁGINA DE SERVICIOS
# ============================================================

def pagina_servicios():
    st.header("Servicios y precios")
    servicios = obtener_servicios(activos=True)
    if not servicios:
        st.info("Actualmente no hay servicios publicados.")
        return
    tarjetas = "".join(f'<div class="info-card"><h3>{escape(x["nombre"])}</h3><h2>{euros(x["precio"])}</h2></div>' for x in servicios)
    st.markdown(f'<div class="service-grid">{tarjetas}</div>', unsafe_allow_html=True)
    if st.button("📅 RESERVAR CITA", use_container_width=True, type="primary"):
        ir_a("Reservar")



# ============================================================
# PÁGINA DE RESERVAS
# ============================================================

def elegir_servicio_tactil(servicios, clave, seleccionado=None):
    with st.container(key="reserva_servicios" if clave == "publico" else "reserva_servicios_admin"):
        for i in range(0, len(servicios), 2):
            for col, servicio in zip(st.columns(2), servicios[i:i+2]):
                with col:
                    if st.button(f"✂️ {servicio['nombre']} · {euros(servicio['precio'])}", key=f"{clave}_serv_{servicio['id']}", type="primary" if seleccionado == servicio['id'] else "secondary", use_container_width=True):
                        return servicio['id']
    return None


EMPLEADOS = ("Edu", "Compañero Edu")

def elegir_empleado(clave, actual=None):
    with st.container(key="empleados_" + clave):
        for col, nombre in zip(st.columns(2), EMPLEADOS):
            with col:
                if st.button("👤 " + nombre.upper(), key=f"{clave}_{nombre}", type="primary" if actual == nombre else "secondary", use_container_width=True):
                    return nombre
    return None

def empleado_panel(clave):
    estado = "empleado_" + clave
    actual = st.session_state.get(estado)
    elegido = elegir_empleado(clave, actual)
    if elegido and elegido != actual:
        st.session_state[estado] = elegido
        st.session_state.pop("agenda_seleccion", None)
        st.rerun()
    if actual:
        st.caption("Empleado seleccionado: " + actual)
    else:
        st.info("Selecciona un empleado para continuar.")
    return actual

def pagina_reservar():
    st.header("Reserva tu cita")
    r = st.session_state.setdefault("reserva_flujo", {"paso": 1})
    if r["paso"] != 4:
        st.subheader("Elige tu peluquero")
        elegido = elegir_empleado("publico_empleado", r.get("empleado"))
        if elegido and elegido != r.get("empleado"):
            r.clear()
            r.update(paso=1, empleado=elegido)
            st.rerun()
        if not r.get("empleado"):
            return
    paso = r["paso"]
    hoy = datetime.now(ZoneInfo("Europe/Madrid")).date()
    if paso == 4:
        st.success("¡Reserva confirmada!")
        st.write(r["resumen"])
        if st.button("Nueva reserva", use_container_width=True):
            st.session_state.pop("reserva_flujo", None)
            st.rerun()
        return
    st.progress(paso / 3, text=f"Paso {paso} de 3 · " + ["Servicio", "Horario", "Tus datos"][paso-1])
    servicios = obtener_servicios(activos=True)
    servicio = next((x for x in servicios if x['id'] == r.get('servicio')), None)
    if paso > 1 and not servicio:
        r['paso'] = 1
        st.rerun()
    if paso == 1:
        st.subheader("¿Qué servicio necesitas?")
        if not servicios:
            st.warning("No hay servicios disponibles.")
        sid = elegir_servicio_tactil(servicios, "publico")
        if sid is not None:
            r.update(servicio=sid, paso=2)
            st.rerun()
        return
    st.caption(f"{servicio['nombre']} · {euros(servicio['precio'])}")
    if st.button("← Atrás", key="reserva_atras"):
        r['paso'] -= 1
        st.rerun()
    if paso == 2:
        st.subheader("¿Cuándo quieres venir?")
        r.setdefault('fecha', hoy)
        r.setdefault('otro', False)
        with st.container(key="reserva_dias"):
            for col, etiqueta, fecha in zip(st.columns(3), ['Hoy','Mañana','Otro día'], [hoy,hoy+timedelta(days=1),None]):
                with col:
                    if st.button(etiqueta, key=f"r_dia_{etiqueta}", type="primary" if (r['otro'] if fecha is None else not r['otro'] and r['fecha']==fecha) else "secondary", use_container_width=True):
                        r['otro'] = fecha is None
                        if fecha is not None: r['fecha'] = fecha
                        r.pop('hora',None)
                        st.rerun()
        if r['otro']:
            fecha = st.date_input("Elige el día", value=max(hoy,r['fecha']), min_value=hoy, key="r_calendario")
            if fecha != r['fecha']: r.pop('hora',None)
            r['fecha'] = fecha
        fecha = max(hoy,r['fecha']); r['fecha'] = fecha
        ocupadas = set(obtener_horas_ocupadas(fecha, r["empleado"]))
        ahora = datetime.now(ZoneInfo("Europe/Madrid"))
        st.caption("Verde: libre · Rojo: reservado")
        futuras = [h for h in generar_horarios() if (fecha,h) > (ahora.date(),ahora.strftime("%H:%M"))]
        if not futuras:
            st.info("No quedan horarios para este día. Selecciona otra fecha.")
        with st.container(key="reserva_horas"):
            for titulo in ('Mañana','Tarde'):
                horas = [h for h in futuras if (h < '15:00') == (titulo == 'Mañana')]
                if not horas: continue
                st.markdown(f"### {titulo}")
                for i in range(0,len(horas),3):
                    for col,h in zip(st.columns(3),horas[i:i+3]):
                        estado = 'ocupada' if h in ocupadas else 'libre'
                        with col:
                            if st.button(h + (' · Ocupada' if estado=='ocupada' else ''), key=f"r_{estado}_{h}", disabled=estado!='libre', type="primary" if r.get('hora')==h else "secondary", use_container_width=True):
                                r.update(hora=h,paso=3)
                                st.rerun()
        return
    st.subheader("Confirma tus datos")
    st.info(f"{servicio['nombre']} · {r['fecha']:%d/%m/%Y} · {r['hora']} · {euros(servicio['precio'])}")
    with st.form("reserva_confirmacion"):
        cliente = st.text_input("Nombre y apellidos", value=r.get('cliente',''), placeholder="Escribe tu nombre y apellidos")
        telefono = st.text_input("Teléfono", value=r.get('telefono',''), placeholder="Escribe tu número de teléfono")
        aceptar = st.checkbox("He leído y acepto la política de privacidad.")
        enviar = st.form_submit_button("CONFIRMAR CITA", use_container_width=True)
    if enviar:
        r.update(cliente=cliente,telefono=telefono)
        if not cliente.strip() or not telefono.strip() or not aceptar:
            st.error("Introduce tus datos y acepta la política de privacidad.")
            return
        ahora = datetime.now(ZoneInfo("Europe/Madrid"))
        if (r['fecha'],r['hora']) <= (ahora.date(),ahora.strftime('%H:%M')) or r['hora'] not in generar_horarios():
            st.error("El horario ya no es válido. Vuelve atrás y selecciona otro.")
            return
        if reservar_cita(cliente.strip(),telefono.strip(),servicio['nombre'],servicio['precio'],r['fecha'],r['hora'],r['empleado']):
            r['resumen'] = f"{r['empleado']} · {cliente} · {servicio['nombre']} · {r['fecha']:%d/%m/%Y} · {r['hora']} · {euros(servicio['precio'])}"
            r['paso'] = 4
            st.rerun()
        else:
            st.error("Otro cliente acaba de reservar esa hora. Vuelve atrás y elige otra.")


# ============================================================
# PÁGINA DE GALERÍA
# ============================================================





# ============================================================
# PÁGINA DE CONTACTO
# ============================================================





# ============================================================
# PANEL DE PROPIETARIO
# ============================================================

def panel_cambiar_pin():

    st.markdown("---")

    with st.expander("🔐 CAMBIAR PIN DE ACCESO", expanded=False):

        st.write(
            "Cambia el PIN que utilizas para entrar al panel de propietario. "
            "El PIN se almacena en la base de datos mediante un hash seguro."
        )

        with st.form("form_cambiar_pin"):

            pin_actual = st.text_input(
                "PIN actual",
                type="password",
                key="pin_actual_cambio"
            )

            pin_nuevo = st.text_input(
                "Nuevo PIN (entre 4 y 12 cifras)",
                type="password",
                key="pin_nuevo_cambio"
            )

            confirmar_pin = st.text_input(
                "Confirma el nuevo PIN",
                type="password",
                key="confirmar_pin_cambio"
            )

            cambiar = st.form_submit_button(
                "GUARDAR NUEVO PIN",
                use_container_width=True
            )

        if cambiar:

            if not verificar_pin(pin_actual):
                st.error("El PIN actual no es correcto.")

            elif not pin_nuevo.isdigit() or not (4 <= len(pin_nuevo) <= 12):
                st.error("El nuevo PIN debe contener entre 4 y 12 cifras.")

            elif pin_nuevo != confirmar_pin:
                st.error("La confirmación no coincide con el nuevo PIN.")

            elif pin_nuevo == pin_actual:
                st.error("El nuevo PIN debe ser diferente del actual.")

            else:
                try:
                    guardar_nuevo_pin(pin_nuevo)
                    st.session_state.admin_autenticado = False
                    st.session_state.mensaje_pin = (
                        "PIN cambiado correctamente. Vuelve a entrar con tu nuevo PIN."
                    )
                    st.rerun()

                except Exception:
                    st.error("No se ha podido actualizar el PIN. Inténtalo de nuevo.")


def pagina_propietario():

    if not st.session_state.admin_autenticado:

        if st.session_state.mensaje_pin:
            st.success(st.session_state.mensaje_pin)
            st.session_state.mensaje_pin = ""

        st.markdown("""
        <div class="section-title">
            <h2>ACCESO DE PROPIETARIO</h2>
            <div class="gold-line"></div>
            <p>Introduce tu PIN para acceder al panel de gestión.</p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_propietario"):

            pin = st.text_input(
                "PIN de acceso",
                type="password"
            )

            entrar = st.form_submit_button(
                "ENTRAR AL PANEL",
                use_container_width=True
            )

        if entrar:

            if verificar_pin(pin):
                st.session_state.admin_autenticado = True
                st.session_state.seccion_admin = None
                st.rerun()
            else:
                st.error("PIN incorrecto.")

        return

    st.markdown("""
    <div class="section-title">
        <h2>PANEL DE ADMINISTRACIÓN</h2>
        <div class="gold-line"></div>
        <p>Gestiona tu peluquería desde un único lugar.</p>
    </div>
    """, unsafe_allow_html=True)

    opciones = [("citas", "📅 CITAS", panel_citas), ("caja", "💰 CAJA", panel_caja),
                ("servicios", "✂️ SERVICIOS", panel_servicios), ("productos", "🧴 PRODUCTOS", panel_productos),
                ("web", "⚙️ CONFIGURACIÓN", panel_web), ("salir", "🚪 SALIR", None)]
    if "seccion_admin" not in st.session_state:
        st.session_state.seccion_admin = None
    if st.session_state.seccion_admin is None:
        with st.container(key="menu_admin"):
            for i in range(0, len(opciones), 2):
                for col, (clave, texto, _) in zip(st.columns(2), opciones[i:i+2]):
                    with col:
                        if st.button(texto, key=f"admin_{clave}", use_container_width=True):
                            if clave == "salir":
                                st.session_state.admin_autenticado = False
                            else:
                                st.session_state.seccion_admin = clave
                            st.rerun()
    else:
        if st.button("← Volver al panel", key="volver_panel", use_container_width=True):
            st.session_state.seccion_admin = None
            st.rerun()
        for clave, _, funcion in opciones:
            if clave == st.session_state.seccion_admin and funcion:
                funcion()
                if clave == "web":
                    panel_cambiar_pin()
                break


# ============================================================
# PANEL DE CITAS
# ============================================================

def panel_citas():
    st.subheader("Agenda diaria")
    empleado = empleado_panel("citas")
    if not empleado: return
    fecha = st.date_input("Selecciona el día", value=date.today(), key="fecha_citas_admin")
    citas = consultar("""
        SELECT id, cliente, telefono, servicio, precio, fecha, hora, pagada
        FROM public.citas WHERE fecha = %s AND empleado = %s ORDER BY hora
    """, (fecha, empleado))
    por_hora = {hora_texto(c['hora']): c for c in citas}
    cobrado = sum((c['precio'] for c in citas if c['pagada']), Decimal('0'))
    pendiente = sum((c['precio'] for c in citas if not c['pagada']), Decimal('0'))
    c1, c2, c3 = st.columns(3)
    c1.metric("Citas", len(citas))
    c2.metric("Cobrado", euros(cobrado))
    c3.metric("Pendiente", euros(pendiente))
    if st.session_state.pop('agenda_mensaje', None):
        st.success("Operación realizada correctamente.")
    st.caption("🟩 Libre · 🟥 Reservada · 🟦 Cobrada")
    ahora = datetime.now(ZoneInfo('Europe/Madrid'))
    def estado(hora):
        cita = por_hora.get(hora)
        if not cita:
            return 'libre', 'Libre'
        if cita['pagada']:
            return 'cobrada', 'Cobrada'
        if (fecha, hora) <= (ahora.date(), ahora.strftime('%H:%M')):
            return 'pendiente', 'Pendiente'
        return 'reservada', 'Reservada'
    seleccion = st.session_state.get('agenda_seleccion')
    horarios = [h for h in sorted(set(generar_horarios()) | set(por_hora)) if (fecha,h) > (ahora.date(),ahora.strftime("%H:%M"))]
    if seleccion and (seleccion[0] != fecha or seleccion[1] not in horarios):
        st.session_state.pop("agenda_seleccion", None)
        seleccion = None
    if not horarios:
        st.info("No quedan horarios para este día. Consulta Caja para gestionar citas anteriores.")
        return
    with st.container(key='agenda_visual'):
        for titulo, horas in [('Mañana', [h for h in horarios if h < '15:00']), ('Tarde', [h for h in horarios if h >= '15:00'])]:
            if not horas: continue
            st.markdown(f'### {titulo}')
            for i in range(0, len(horas), 3):
                for col, hora in zip(st.columns(3), horas[i:i+3]):
                    color, etiqueta = estado(hora)
                    with col:
                        if st.button(f'{hora} · {etiqueta}', key=f'agenda_{color}_{hora.replace(":", "")}', type='primary' if seleccion == (fecha, hora) else 'secondary', use_container_width=True):
                            st.session_state.agenda_seleccion = (fecha, hora)
                            seleccion = (fecha, hora)
    if not seleccion or seleccion[0] != fecha:
        st.info('Pulsa un horario para gestionar la cita.')
        return
    hora = seleccion[1]
    with st.container(border=True):
        st.subheader(f'{hora} · {fecha.strftime("%d/%m/%Y")}')
        cita = por_hora.get(hora)
        if cita:
            st.write('Cliente:', cita['cliente'])
            st.write('Teléfono:', cita['telefono'])
            st.write('Servicio:', cita['servicio'])
            st.metric('Importe', euros(cita['precio']))
            if cita['pagada']:
                st.success('CITA COBRADA')
            elif st.button('COBRAR CITA', key=f'agenda_cobrar_{cita["id"]}', type='primary', use_container_width=True):
                ejecutar('UPDATE public.citas SET pagada = TRUE WHERE id = %s AND empleado = %s AND pagada = FALSE', (cita['id'], empleado))
                st.session_state.agenda_mensaje = True
                st.rerun()
        elif hora in generar_horarios():
            servicios = obtener_servicios(activos=True)
            if not servicios:
                st.warning('No hay servicios activos.')
                return
            opciones = {s['id']: s for s in servicios}
            clave = f"agenda_servicio_{empleado}_{fecha}_{hora}"
            sid = elegir_servicio_tactil(servicios, "admin", st.session_state.get(clave))
            if sid is not None:
                st.session_state[clave] = sid
                st.rerun()
            sid = st.session_state.get(clave)
            if sid not in opciones:
                st.info("Selecciona un servicio para continuar.")
                return
            st.caption(f"{opciones[sid]['nombre']} · {euros(opciones[sid]['precio'])}")
            with st.form(f'agenda_alta_{empleado}_{fecha}_{hora}'):
                cliente = st.text_input('Nombre del cliente')
                telefono = st.text_input('Teléfono')
                guardar = st.form_submit_button('REGISTRAR CITA', use_container_width=True)
            if guardar:
                ahora_alta = datetime.now(ZoneInfo("Europe/Madrid"))
                if (fecha, hora) <= (ahora_alta.date(), ahora_alta.strftime("%H:%M")):
                    st.error("Este horario ya ha pasado.")
                    return
                if not cliente.strip() or not telefono.strip():
                    st.error('Introduce nombre y teléfono.')
                else:
                    servicio = opciones[sid]
                    if reservar_cita(cliente.strip(), telefono.strip(), servicio['nombre'], servicio['precio'], fecha, hora, empleado):
                        st.session_state.agenda_mensaje = True
                        st.rerun()
                    else:
                        st.error('Ese horario acaba de ocuparse. Actualiza la agenda.')
        if st.button('Cerrar detalle', key='agenda_cerrar'):
            st.session_state.pop('agenda_seleccion', None)
            st.rerun()


# ============================================================
# PANEL DE CAJA
# ============================================================

def panel_caja():

    st.subheader("Caja y facturación")
    empleado = empleado_panel("caja")
    if not empleado: return

    hoy = date.today()

    citas_hoy = consultar("""
        SELECT precio, pagada
        FROM public.citas
        WHERE fecha = %s AND empleado = %s
    """, (hoy, empleado))

    cobrado_hoy = sum(
        (Decimal(str(c["precio"])) for c in citas_hoy if c["pagada"]),
        Decimal("0")
    )

    pendiente_hoy = sum(
        (Decimal(str(c["precio"])) for c in citas_hoy if not c["pagada"]),
        Decimal("0")
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Facturación cobrada hoy", euros(cobrado_hoy))
    c2.metric("Pendiente hoy", euros(pendiente_hoy))
    c3.metric("Citas hoy", len(citas_hoy))

    st.markdown("---")

    st.markdown("### Resumen mensual")

    mes = st.selectbox(
        "Mes",
        list(range(1, 13)),
        index=hoy.month - 1,
        format_func=lambda x: [
            "Enero", "Febrero", "Marzo", "Abril",
            "Mayo", "Junio", "Julio", "Agosto",
            "Septiembre", "Octubre", "Noviembre", "Diciembre"
        ][x - 1]
    )

    anio = st.number_input(
        "Año",
        min_value=2024,
        max_value=2100,
        value=hoy.year,
        step=1
    )

    primer_dia = date(int(anio), mes, 1)

    if mes == 12:
        primer_dia_siguiente = date(int(anio) + 1, 1, 1)
    else:
        primer_dia_siguiente = date(int(anio), mes + 1, 1)

    citas_mes = consultar("""
        SELECT id, cliente, telefono, servicio, precio,
               fecha, hora, pagada
        FROM public.citas
        WHERE fecha >= %s AND fecha < %s AND empleado = %s
        ORDER BY fecha DESC, hora DESC
    """, (primer_dia, primer_dia_siguiente, empleado))

    cobrado_mes = sum(
        (Decimal(str(c["precio"])) for c in citas_mes if c["pagada"]),
        Decimal("0")
    )

    pendiente_mes = sum(
        (Decimal(str(c["precio"])) for c in citas_mes if not c["pagada"]),
        Decimal("0")
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Cobrado del mes", euros(cobrado_mes))
    c2.metric("Pendiente del mes", euros(pendiente_mes))
    c3.metric("Número de citas", len(citas_mes))

    st.markdown("---")

    st.markdown("### Histórico de citas")

    if not citas_mes:
        st.info("No hay movimientos en este mes.")
        return

    for cita in citas_mes:

        with st.container(border=True):

            c1, c2, c3 = st.columns([2, 2, 1])

            with c1:
                st.write(f"**{cita['cliente']}**")
                st.write(cita["fecha"].strftime("%d/%m/%Y"))
                st.write(hora_texto(cita["hora"]))

            with c2:
                st.write(cita["servicio"])
                st.write(euros(cita["precio"]))

            with c3:

                if cita["pagada"]:
                    st.success("PAGADA")
                else:
                    st.warning("PENDIENTE")

                    if st.button(
                        "COBRAR",
                        key=f"cobrar_historico_{cita['id']}"
                    ):

                        ejecutar("""
                            UPDATE public.citas
                            SET pagada = TRUE
                            WHERE id = %s AND empleado = %s AND pagada = FALSE
                        """, (cita["id"], empleado))

                        st.rerun()


# ============================================================
# PANEL DE SERVICIOS
# ============================================================

def panel_servicios():

    st.subheader("Administrar servicios y cortes")

    st.write(
        "Los servicios activos aparecerán automáticamente "
        "en la página pública de reservas."
    )

    with st.expander("➕ Añadir nuevo servicio", expanded=False):

        with st.form("nuevo_servicio"):

            nombre = st.text_input("Nombre del servicio")

            precio = st.number_input(
                "Precio (€)",
                min_value=0.0,
                value=12.0,
                step=0.5
            )

            crear = st.form_submit_button(
                "GUARDAR SERVICIO",
                use_container_width=True
            )

        if crear:

            if not nombre.strip():
                st.error("Escribe el nombre del servicio.")

            else:

                try:

                    ejecutar("""
                        INSERT INTO public.servicios
                        (nombre, precio, activo)
                        VALUES (%s, %s, TRUE)
                    """, (nombre.strip(), precio))

                    st.success("Servicio añadido correctamente.")
                    st.rerun()

                except psycopg2.IntegrityError:
                    st.error("Ya existe un servicio con ese nombre.")

    servicios = obtener_servicios()

    st.markdown("---")
    st.markdown("### Servicios existentes")

    if not servicios:
        st.info("Todavía no has creado servicios.")
        return

    opciones = {
        f"{s['nombre']} — {euros(s['precio'])}": s["id"]
        for s in servicios
    }

    seleccion = st.selectbox(
        "Selecciona un servicio para modificarlo",
        list(opciones.keys()),
        key="editar_servicio_select"
    )

    servicio = next(
        s for s in servicios
        if s["id"] == opciones[seleccion]
    )

    with st.form("editar_servicio"):

        nombre_nuevo = st.text_input(
            "Nombre",
            value=servicio["nombre"]
        )

        precio_nuevo = st.number_input(
            "Precio (€)",
            min_value=0.0,
            value=float(servicio["precio"]),
            step=0.5
        )

        activo_nuevo = st.checkbox(
            "Servicio visible para los clientes",
            value=servicio["activo"]
        )

        guardar = st.form_submit_button(
            "GUARDAR CAMBIOS",
            use_container_width=True
        )

    if guardar:

        try:

            ejecutar("""
                UPDATE public.servicios
                SET nombre = %s,
                    precio = %s,
                    activo = %s
                WHERE id = %s
            """, (
                nombre_nuevo.strip(),
                precio_nuevo,
                activo_nuevo,
                servicio["id"]
            ))

            st.success("Servicio actualizado.")
            st.rerun()

        except psycopg2.IntegrityError:
            st.error("Ya existe un servicio con ese nombre.")

    st.markdown("---")

    if servicio["activo"]:
        st.success("Este servicio está publicado.")
    else:
        st.warning("Este servicio está desactivado y no aparece en las reservas.")

    if st.button(
        "🗑️ ELIMINAR SERVICIO",
        key="eliminar_servicio"
    ):

        ejecutar("""
            DELETE FROM public.servicios
            WHERE id = %s
        """, (servicio["id"],))

        st.success("Servicio eliminado.")
        st.rerun()


# ============================================================
# PANEL DE PRODUCTOS
# ============================================================

def panel_productos():

    st.subheader("Gestión de productos")

    with st.expander("➕ Añadir producto", expanded=False):

        with st.form("nuevo_producto"):

            nombre = st.text_input("Nombre del producto")

            precio = st.number_input(
                "Precio (€)",
                min_value=0.0,
                value=10.0,
                step=0.5
            )

            crear = st.form_submit_button(
                "AÑADIR PRODUCTO",
                use_container_width=True
            )

        if crear:

            if not nombre.strip():
                st.error("Introduce el nombre del producto.")

            else:

                ejecutar("""
                    INSERT INTO public.productos
                    (nombre, precio, activo)
                    VALUES (%s, %s, TRUE)
                """, (nombre.strip(), precio))

                st.success("Producto añadido.")
                st.rerun()

    productos = obtener_productos()

    st.markdown("---")
    st.markdown("### Productos registrados")

    if not productos:
        st.info("No hay productos registrados.")
        return

    opciones = {
        f"{p['nombre']} — {euros(p['precio'])}": p["id"]
        for p in productos
    }

    seleccion = st.selectbox(
        "Selecciona un producto",
        list(opciones.keys()),
        key="editar_producto_select"
    )

    producto = next(
        p for p in productos
        if p["id"] == opciones[seleccion]
    )

    with st.form("editar_producto"):

        nombre_nuevo = st.text_input(
            "Nombre del producto",
            value=producto["nombre"]
        )

        precio_nuevo = st.number_input(
            "Precio (€)",
            min_value=0.0,
            value=float(producto["precio"]),
            step=0.5
        )

        activo_nuevo = st.checkbox(
            "Producto activo",
            value=producto["activo"]
        )

        guardar = st.form_submit_button(
            "GUARDAR CAMBIOS",
            use_container_width=True
        )

    if guardar:

        ejecutar("""
            UPDATE public.productos
            SET nombre = %s,
                precio = %s,
                activo = %s
            WHERE id = %s
        """, (
            nombre_nuevo.strip(),
            precio_nuevo,
            activo_nuevo,
            producto["id"]
        ))

        st.success("Producto actualizado.")
        st.rerun()

    if st.button(
        "🗑️ ELIMINAR PRODUCTO",
        key="eliminar_producto"
    ):

        ejecutar("""
            DELETE FROM public.productos
            WHERE id = %s
        """, (producto["id"],))

        st.success("Producto eliminado.")
        st.rerun()


# ============================================================
# PANEL DE CONFIGURACIÓN DE LA WEB
# ============================================================

def panel_web():

    st.subheader("Personaliza la página pública")

    st.write(
        "Desde aquí puedes cambiar la presentación de la peluquería "
        "sin tener que modificar el código."
    )

    config = obtener_configuracion()

    with st.form("form_configuracion_web"):

        nombre = st.text_input(
            "Nombre de la peluquería",
            value=config.get("nombre", "")
        )

        eslogan = st.text_input(
            "Eslogan principal",
            value=config.get("eslogan", "")
        )

        descripcion = st.text_area(
            "Texto de presentación de la portada",
            value=config.get("descripcion", "")
        )

        st.markdown("### Identidad visual")

        logo = st.text_input(
            "URL del logotipo",
            value=config.get("logo", ""),
            help="Pega aquí el enlace público de tu logotipo."
        )

        guardar = st.form_submit_button(
            "GUARDAR CONFIGURACIÓN DE LA WEB",
            use_container_width=True
        )

    if guardar:

        valores = {
            "nombre": nombre,
            "eslogan": eslogan,
            "descripcion": descripcion,
            "logo": logo
        }

        ejecutar("""
            INSERT INTO public.configuracion_web (clave, valor)
            SELECT * FROM unnest(%s::text[], %s::text[])
            ON CONFLICT (clave) DO UPDATE SET valor = EXCLUDED.valor
        """, (list(valores), list(valores.values())))
        obtener_configuracion.clear()

        st.success("Configuración guardada correctamente.")
        st.rerun()

    st.markdown("---")
    st.markdown("### Vista previa del logotipo")

    if config.get("logo", "").strip():
        st.image(config["logo"], width=180)
    else:
        st.info("Todavía no has configurado un logotipo.")


# ============================================================
# EJECUCIÓN PRINCIPAL
# ============================================================

try:

    inicializar_base_datos()

    configuracion = obtener_configuracion()

    if st.session_state.pagina not in ("Inicio", "Servicios", "Reservar", "Propietario"):
        st.session_state.pagina = "Inicio"
    mostrar_encabezado(configuracion)

    pagina = st.session_state.pagina

    if pagina == "Inicio":
        pagina_inicio(configuracion)

    elif pagina == "Servicios":
        pagina_servicios()

    elif pagina == "Reservar":
        pagina_reservar()

    elif pagina == "Propietario":
        pagina_propietario()

    mostrar_footer(configuracion)

except Exception as error:

    st.error("No se ha podido cargar la aplicación.")
    st.error(str(error))

    st.info(
        "Comprueba la conexión con Supabase y las variables "
        "de configuración de la aplicación."
    )
