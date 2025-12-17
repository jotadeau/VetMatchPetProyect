from flask import Flask, render_template, session, redirect, url_for, request
from routes_auth import auth
from models import Usuario
import os
from flask import jsonify
from werkzeug.utils import secure_filename
from models import Mascota, Cita, Veterinario, Actividad, Administrador,Match, Chat


app = Flask(__name__)
app.secret_key = "clave_super_secreta"

#para poder ingresar imagenes

basedir = os.path.abspath(os.path.dirname(__file__))

UPLOAD_FOLDER = os.path.join(basedir, "static/uploads/mascotas")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
UPLOAD_ACTIVIDADES = os.path.join(basedir, "static/uploads/actividades")

os.makedirs(UPLOAD_ACTIVIDADES, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


app.register_blueprint(auth)

#MUESTRA EL INDEX SI NO ESTA LOGEADO, Y  REDIRIGE A HOME SI SI LO ESTA
@app.route("/")
def index():
    if "usuario_id" in session:
        return redirect(url_for("home"))
    return render_template("index.html")

#RUTA PARA ABRI HOME
@app.route("/home")
def home():
    if "usuario_id" not in session:
        return redirect(url_for("index"))

    return render_template(
        "home.html",
        nombre=session["nombre_completo"]
    )

#RUTA PARA ABRIR MI PERFIL, OBTIENE LA INFORMACION DEL PERFIL DEL USER EN SESSION Y PUEDE ACTUALIZAR SU INFORMACION
@app.route("/perfil", methods=["GET", "POST"])
def perfil():
    if "usuario_id" not in session:
        return redirect(url_for("index"))

    usuario_id = session["usuario_id"]

    if request.method == "POST":
        nombre = request.form.get("nombre_completo")
        correo = request.form.get("correo")
        direccion = request.form.get("direccion")
        Usuario.actualizar_perfil(
            usuario_id,
            nombre,
            correo,
            direccion
        )

        session["nombre_completo"] = nombre  # actualizar sesión

        return redirect(url_for("perfil"))

    usuario = Usuario.obtener_por_id(usuario_id)

    return render_template(
        "miPerfil.html",
        usuario=usuario,
        nombre=session["nombre_completo"]
    )

#RUTA PARA QUE PUEDA AGREGAR MASCOTAS
@app.route("/mascotas", methods=["POST"])
def registrar_mascota():
    if "usuario_id" not in session:
        return {"error": "No autorizado"}, 401

    file = request.files.get("img_mascota")

    if not file or not allowed_file(file.filename):
        return {"error": "Archivo inválido"}, 400
    


    filename = secure_filename(file.filename)
    path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(path)

    id_mascota = Mascota.crear(
        nombre=request.form["name"],
        raza=request.form["breed"],
        fecha=request.form["dob"],
        sexo=request.form["sex"],
        img=f"uploads/mascotas/{filename}",
        dueño=session["usuario_id"]
    )

    Cita.crear_verificacion(id_mascota)

    return {"success": True}

#RURA DONDE MUESTRA LAS MASCOTAS DEL USUARIO EN SESSION
@app.route("/api/mis-mascotas")
def mis_mascotas():
    if "usuario_id" not in session:
        return jsonify([])

    mascotas = Mascota.obtener_por_usuario(session["usuario_id"])
    return jsonify(mascotas)

#ESTE LO USAMOS PARA PODER EDITAR LA MASCOTA ME TRAIGA EL ID DE LA MASCOTA QUE SELECIONO
@app.route("/api/mascotas/<int:id_mascota>")
def obtener_mascota(id_mascota):
    if "usuario_id" not in session:
        return {"error": "No autorizado"}, 401

    mascota = Mascota.obtener_por_id(id_mascota)

    if not mascota or mascota["id_dueño"] != session["usuario_id"]:
        return {"error": "No autorizado"}, 403

    return jsonify(mascota)


#ESTE LO USAMOS PARA EDITAR LA INFORMACION DE LA MASCOTA
@app.route("/mascotas/editar/<int:id_mascota>", methods=["POST"])
def editar_mascota(id_mascota):
    if "usuario_id" not in session:
        return {"error": "No autorizado"}, 401

    mascota = Mascota.obtener_por_id(id_mascota)

    if not mascota or mascota["id_dueño"] != session["usuario_id"]:
        return {"error": "No autorizado para editar esta mascota"}, 403

    nombre = request.form.get("name")
    raza = request.form.get("breed")
    fecha = request.form.get("dob") 
    sexo = request.form.get("sex")

    # Si hay archivo nuevo, guarda y actualiza nombre
    file = request.files.get("img_mascota")
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(path)
        img_path = f"uploads/mascotas/{filename}"
    else:
        img_path = mascota["img_mascota"]  # mantener imagen anterior si no suben

    Mascota.editar(
        id_mascota=id_mascota,
        nombre=nombre,
        raza=raza,
        fecha=fecha,
        sexo=sexo,
        img=img_path
    )

    return {"success": True}


#ESTE LO USAMOS PARA BORRAR LA MASCOTA 
@app.route("/mascotas/borrar/<int:id_mascota>", methods=["POST"])
def borrar_mascota(id_mascota):
    if "usuario_id" not in session:
        return {"error": "No autorizado"}, 401

    mascota = Mascota.obtener_por_id(id_mascota)

    if not mascota or mascota["id_dueño"] != session["usuario_id"]:
        return {"error": "No autorizado para borrar esta mascota"}, 403

    Mascota.borrar(id_mascota)

    return {"success": True}



#ESTA RUTA PARA PODER ABRIR NUESTRA PAGINA SOBRE NOSOTROS
@app.route("/sobreNosotros")
def sobreNosotros():

    if "usuario_id" not in session:
        return redirect(url_for("index"))

    return render_template("sobreNosotros.html", nombre=session["nombre_completo"])
    

#ESTA RUTA PARA PODER ABRIR NUESTRA PAGINA SHOP
@app.route("/shop")
def shop():

    if "usuario_id" not in session:
        return redirect(url_for("index"))

    return render_template("shop.html", nombre=session["nombre_completo"])
    

#ESTA RUTA PARA PODER ABRIR NUESTRA PAGINA ACTIVIDADES    
@app.route("/actividades")
def actividades():

    if "usuario_id" not in session:
        return redirect(url_for("index"))

    return render_template("actividades.html", nombre=session["nombre_completo"])


#NOS TRAE LAS ACTIVIDADES DISPONIBLES 
@app.route("/api/actividades")
def actividades_disponibles():
    actividades = Actividad.obtener_disponibles()
    return jsonify(actividades)


#PARA CALCULAR LA CANTIDAD DE CUPOS QUE HAY 
@app.route("/api/actividades/<int:id>/cupos")
def cupos_actividad(id):
    return jsonify({
        "inscritos": Actividad.contar_inscritos(id)
    })

#PARA INSCRIBIRSE EN ALGUNA ACTIVIDAD
@app.route("/api/inscribirse", methods=["POST"])
def inscribirse():
    if "usuario_id" not in session:
        return {"error": "No autorizado"}, 401

    data = request.json

    try:
        Actividad.inscribir(data["actividad"], data["mascotas"])
        return {"success": True}
    except Exception as e:
        return {"error": str(e)}, 400
@app.route("/api/actividades/<int:id>/mascotas-inscritas")
def mascotas_inscritas(id):
    if "usuario_id" not in session:
        return jsonify([])

    data = Actividad.obtener_mascotas_inscritas(id)
    return jsonify(data)

#MUESTRA LAS ACTIVIDADES INSCRITAS
@app.route("/api/mis-actividades")
def mis_actividades():
    return jsonify(Actividad.mis_actividades(session["usuario_id"]))

@app.route("/api/cancelar-inscripcion", methods=["POST"])
def cancelar_inscripcion():
    data = request.get_json()

    Actividad.cancelar_inscripcion(
        data["actividad"],
        data["mascota"],
        session["usuario_id"]
    )

    return jsonify({"ok": True})


#NOS MUESTRA LA PAGINA VETERINARTIA
@app.route("/veterinaria")
def veterinaria():

    if "usuario_id" not in session:
        return redirect(url_for("index"))

    return render_template("veterinaria.html", nombre=session["nombre_completo"])

#NOS OBTIENE TODOS LOS VETERINARIOS
@app.route("/api/veterinarios")
def veterinarios():
    return jsonify(Veterinario.obtener_todos())

#NOS MUESTRA LOS HORARIOS DISPONIBLES DEL VETERINARIO
@app.route("/api/veterinarios/<int:id_veterinario>/disponibilidad")
def disponibilidad_veterinario(id_veterinario):
    return jsonify(Veterinario.disponibilidad(id_veterinario))


#STA RUTA ES USADA POR ADMIN PARA QUE LE LISTE LOS VETERINARIOS EXISTENTES
@app.route("/api/admin/veterinarios/<int:id>")
def admin_veterinario(id):
    return jsonify(Veterinario.obtener_por_id(id))

#ESTA PARA QUE EL ADMIN INSERTE NUEVOS VETERINARIOS
@app.route("/api/admin/veterinarios", methods=["POST"])
def crear_veterinario():
    data = request.get_json()

    nombre = data["nombre"]
    especialidad = data["especialidad"]
    horarios = data["horarios"]


    Veterinario.crear(nombre, especialidad, horarios)

    return {"success": True}

#EL ADMIN EDITA VETERINARIOS
@app.route("/api/admin/veterinarios/editar/<int:id>", methods=["POST"])
def editar_veterinario(id):
    data = request.json
    Veterinario.editar(
        id,
        data["nombre"],
        data["especialidad"],
        data["horarios"]
    )
    return {"success": True}

#EL ADMIN ELIMINA VETERINARIOS
@app.route("/api/admin/veterinarios/eliminar/<int:id>", methods=["POST"])
def eliminar_veterinario(id):
    Veterinario.eliminar(id)
    return {"success": True}


#CREA CITAS
@app.route("/api/crear-cita", methods=["POST"])
def crear_cita():
    if "usuario_id" not in session:
        return {"error": "No autorizado"}, 401

    data = request.json

    Cita.crear(
        data["tipo"],
        data["veterinario"],
        data["fecha"],
        data["hora"],
        data["mascota"],
        data["motivo"]
    )

    return {"success": True}

#MUESTRA LAS CITAS DE LAS MASCOTAS DE USUARIO
@app.route("/api/mis-citas")
def mis_citas():
    if "usuario_id" not in session:
        return jsonify([])

    return jsonify(Cita.obtener_por_usuario_citas(session["usuario_id"]))

#CANCELA LAS CITAS
@app.route("/api/cancelar-cita/<int:id_cita>", methods=["POST"])
def cancelar_cita(id_cita):
    if "usuario_id" not in session:
        return {"error": "No autorizado"}, 401

    Cita.cancelar(id_cita, session["usuario_id"])
    return {"success": True}


#ABRE EL MATCH
@app.route("/match")
def match():

    if "usuario_id" not in session:
        return redirect(url_for("index"))

    return render_template("match.html", nombre=session["nombre_completo"])

#SACA LAS MASCOTAS QUE SI PUEDE MOSTRAR EN EL MATCH ES DECIR LAS QUE NO SON DEL USUARIO EN SESSION
@app.route("/api/match/mascota/<int:id_mascota>")
def obtener_mascota_match(id_mascota):
    mascota = Match.mascotas_para_match(
        id_mascota,
        session["usuario_id"]
    )
    return jsonify(mascota)

#CUANDO LE DA LIKE EN MATCH
@app.route("/api/match/like", methods=["POST"])
def dar_match():
    data = request.get_json()

    Match.guardar_match(
        data["origen"],
        data["destino"]
    )

    return jsonify({"ok": True})

#MUESTRA QUIENES TE DIEORN MATCH
@app.route("/api/match/likes-recibidos")
def likes_recibidos():
    return jsonify(
        Match.likes_recibidos(session["usuario_id"])
    )

#PARA ACEPTAR LOS MATCH
@app.route("/api/match/aceptar", methods=["POST"])
def aceptar_match():
    data = request.get_json()
    Match.aceptar_match(data["id_match"])
    return jsonify({"ok": True})



#CANCELAS EL MATCH
@app.route("/api/match/cancelar", methods=["POST"])
def cancelar_match():
    Match.cancelar_match(request.json["id_match"])
    return jsonify({"ok": True})

#MUESTRA LAS PERSONAS QUE HICIERON MATCH MUTUO
@app.route("/api/match/mis-matches")
def mis_matches():
    return jsonify(
        Match.mis_matches(session["usuario_id"])
    )

#PARA CREAR EL CHAT Y CHATEEN 
@app.route("/api/chat/<int:id_match>")
def obtener_chat(id_match):
    if "usuario_id" not in session:
        return jsonify([])

    mensajes = Chat.obtener_mensajes(
        id_match,
        session["usuario_id"]
    )

    return jsonify(mensajes)

#ENVIA EL CHAT
@app.route("/api/chat/enviar", methods=["POST"])
def enviar_chat():
    if "usuario_id" not in session:
        return {"error": "No autorizado"}, 401

    data = request.json

    Chat.enviar_mensaje(
        data["id_match"],
        session["usuario_id"],
        data["mensaje"]
    )

    return jsonify({"ok": True})

#PARA ABRIR CONTACTANOS 
@app.route("/contactanos")
def contactanos():
    return render_template("contactanos.html")


#PARA ABRIR EL HTML DE ADMINISTRADOR
@app.route("/administrador")
def administrador():
    if "usuario_id" not in session:
        return redirect(url_for("index"))

    if not session.get("admin"):
        return redirect(url_for("home"))

    return render_template("administrador.html")

#LISTA LAS ACTIVIDADES
@app.route("/api/admin/actividades")
def admin_actividades():
    return jsonify(Administrador.listar())

#TRAE LA ACTIVIDAD QUE SELECCIONE
@app.route("/api/admin/actividades/<int:id>")
def admin_actividad(id):
    return jsonify(Administrador.listar_por_id(id))

#CREA ACTIVIDAD EL ADMIN
@app.route("/api/admin/actividades", methods=["POST"])
def crear_actividad():
    nombre = request.form["nombre"]
    tipo = request.form["tipo"]
    fecha = request.form["fecha"]
    hora = request.form["hora"]
    lugar = request.form["lugar"]
    maximo = request.form["maximo"]

    file = request.files.get("img")

    file = request.files.get("img_actividad")

    img_path = None
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        path = os.path.join(UPLOAD_ACTIVIDADES, filename)
        file.save(path)
        img_path = f"uploads/actividades/{filename}"



    Administrador.crear(
        nombre, tipo, fecha, hora, lugar, maximo, img_path
    )

    return {"success": True}

#EDITA ACTIVDAD
@app.route("/api/admin/actividades/editar/<int:id>", methods=["POST"])
def editar_actividad(id):
    nombre = request.form["nombre"]
    tipo = request.form["tipo"]
    fecha = request.form["fecha"]
    hora = request.form["hora"]
    lugar = request.form["lugar"]
    maximo = request.form["maximo"]

    actividad = Administrador.listar_por_id(id)
    img_path = actividad["img_actividad"]  # mantiene la anterior

    file = request.files.get("img_actividad")
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        path = os.path.join(UPLOAD_ACTIVIDADES, filename)
        file.save(path)
        img_path = f"uploads/actividades/{filename}"

    Actividad.editar(
        id, nombre, tipo, fecha, hora, lugar, maximo, img_path
    )

    return {"success": True}

#ELIMINA ACTIVIDAD
@app.route("/api/admin/actividades/eliminar/<int:id>", methods=["POST"])
def eliminar_actividad(id):
    Administrador.eliminar(id)
    return {"success": True}


if __name__ == "__main__":
    app.run(debug=True)
