from flask import Flask, render_template, request, redirect, jsonify
import oracledb
import os

app = Flask(__name__)

# ===== CONFIG ORACLE =====
##RUTAS DEL WALLET DESCOMPRIMIDO Y EL INSTANT CLIENT
wallet_path = r"C:\Users\XT\Downloads\Wallet_BD02"
instant_client_path = r"C:\Users\XT\Downloads\instantclient_23_0"

oracledb.init_oracle_client(
    lib_dir=instant_client_path,
    config_dir=wallet_path
)

##CONEXION A LA BASE DE DATOS
def get_connection():
    return oracledb.connect(
        user="client_tablas",
        password="palabraPaso2026",
        dsn="bd02_high"
    )

## LA TABLA CLIENTES
# ==========================
#        RUTAS CRUD
# ==========================

# 1️⃣ LISTAR CLIENTES
@app.route("/")
def index():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ID_CLIENTE, NOMBRE, TELEFONO, CORREO, DIRECCION
        FROM CLIENTES
        ORDER BY ID_CLIENTE
    """)

    clientes = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("index.html", clientes=clientes)


# 2️⃣ FORM NUEVO CLIENTE
@app.route("/nuevo")
def nuevo():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT ID_PAIS, NOMBRE FROM PAIS ORDER BY NOMBRE")
    paises = cursor.fetchall()
    print("PAISES:", paises)
    cursor.close()
    conn.close()

    return render_template("nuevo.html", paises=paises)


# 3️⃣ CREAR CLIENTE
@app.route("/crear", methods=["POST"])
def crear():
    nombre = request.form["nombre"]
    telefono = request.form["telefono"]
    correo = request.form["correo"]
    direccion = request.form["direccion"]
    distrito_id = request.form["distrito_id"]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO CLIENTES (NOMBRE, TELEFONO, CORREO, DIRECCION, DISTRITO_ID)
        VALUES (:1, :2, :3, :4, :5)
    """, (nombre, telefono, correo, direccion, distrito_id))

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/")


# 4️⃣ FORM EDITAR
@app.route("/editar/<int:id_cliente>")
def editar(id_cliente):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ID_CLIENTE, NOMBRE, TELEFONO, CORREO, DIRECCION
        FROM CLIENTES
        WHERE ID_CLIENTE = :1
    """, (id_cliente,))

    cliente = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template("editar.html", cliente=cliente)


# 5️⃣ ACTUALIZAR
@app.route("/actualizar/<int:id_cliente>", methods=["POST"])
def actualizar(id_cliente):
    nombre = request.form["nombre"]
    telefono = request.form["telefono"]
    correo = request.form["correo"]
    direccion = request.form["direccion"]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE CLIENTES
        SET NOMBRE = :1,
            TELEFONO = :2,
            CORREO = :3,
            DIRECCION = :4
        WHERE ID_CLIENTE = :5
    """, (nombre, telefono, correo, direccion, id_cliente))

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/")


# 6️⃣ ELIMINAR
@app.route("/eliminar/<int:id_cliente>", methods=["POST"])
def eliminar(id_cliente):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM CLIENTES
        WHERE ID_CLIENTE = :1
    """, (id_cliente,))

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/")
##RUTAS DINAMICAS PARA LAS PROVINCIAS Y DISTRITOS Y LOS DEMAS
# ==========================
#        APIs DINÁMICAS
# ==========================

@app.route("/api/provincias/<int:pais_id>")
def api_provincias(pais_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ID_PROVINCIA, NOMBRE
        FROM PROVINCIA
        WHERE PAIS_ID = :1
        ORDER BY NOMBRE
    """, (pais_id,))

    provincias = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(provincias)


@app.route("/api/cantones/<int:provincia_id>")
def api_cantones(provincia_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ID_CANTON, NOMBRE
        FROM CANTON
        WHERE PROVINCIA_ID = :1
        ORDER BY NOMBRE
    """, (provincia_id,))

    cantones = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(cantones)


@app.route("/api/distritos/<int:canton_id>")
def api_distritos(canton_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ID_DISTRITO, NOMBRE
        FROM DISTRITO
        WHERE CANTON_ID = :1
        ORDER BY NOMBRE
    """, (canton_id,))

    distritos = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(distritos)

if __name__ == "__main__":
    app.run(debug=True)

