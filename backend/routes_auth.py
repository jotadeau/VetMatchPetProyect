from flask import Blueprint, request, render_template, redirect, url_for, session
from models import Usuario, bcrypt

auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        nombre_completo = request.form["nombre_completo"]
        correo = request.form["correo"]
        direccion = request.form["direccion"]
        password = request.form["password"]

        Usuario.crear(nombre_completo, correo, direccion, password)
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        correo = request.form["correo"]
        password = request.form["password"]

        usuario = Usuario.login(correo)

        if not usuario:
            return "Credenciales incorrectas"

        # 🔐 ACCESO ADMIN
        if password == "admin":
            session["usuario_id"] = usuario[0]
            session["nombre_completo"] = usuario[1]
            session["admin"] = True
            return redirect(url_for("administrador"))

        # 👤 LOGIN NORMAL
        if bcrypt.check_password_hash(usuario[4], password):
            session["usuario_id"] = usuario[0]
            session["nombre_completo"] = usuario[1]
            session["admin"] = False
            return redirect(url_for("home"))

        return "Credenciales incorrectas"

    return render_template("login.html")


@auth.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))
