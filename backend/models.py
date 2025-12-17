from config import get_connection
from flask_bcrypt import Bcrypt
import random
from datetime import date, timedelta, time

bcrypt = Bcrypt()

#NUESTRA CLASE USUARIO---------------------------------------------------------------------------------------------------------------------
class Usuario:
    @staticmethod
    def crear(nombre_completo, correo, direccion,password):
        password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO usuarios (nombre_completo, correo, direccion,password) VALUES (%s, %s, %s, %s) RETURNING id_user;",
            (nombre_completo, correo, direccion,password_hash)
        )
        id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        return id

    @staticmethod
    def login(correo):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM usuarios WHERE correo=%s;", (correo,))
        usuario = cur.fetchone()
        cur.close()
        conn.close()
        return usuario
    

    @staticmethod
    def obtener_por_id(usuario_id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT nombre_completo, correo, direccion
            FROM usuarios
            WHERE id_user = %s
        """, (usuario_id,))
        return cur.fetchone()

    @staticmethod
    def actualizar_perfil(usuario_id, nombre_completo, correo, direccion):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE usuarios
            SET nombre_completo = %s,
                correo = %s,
                direccion = %s
            WHERE id_user = %s
        """, (nombre_completo, correo, direccion, usuario_id))
        conn.commit()




#NUESTRA CLASE MASCOTA-----------------------------------------------------------------------------------
class Mascota:
    @staticmethod
    def crear(nombre, raza, fecha, sexo, img, dueño):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO mascota 
            (nombre_mascota, raza, fecha_nacimiento, sexo, img_mascota, id_dueño)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id_mascota
        """, (nombre, raza, fecha, sexo, img, dueño))

        id_mascota = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        return id_mascota

    @staticmethod
    def obtener_por_usuario(id_usuario):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                id_mascota,
                nombre_mascota,
                raza,
                EXTRACT(YEAR FROM AGE(fecha_nacimiento)) AS edad,
                img_mascota,
                estado_aprobacion
            FROM mascota
            WHERE id_dueño = %s
        """, (id_usuario,))

        mascotas = cur.fetchall()
        cur.close()
        conn.close()

        return [
            {
                "id_mascota": m[0],
                "nombre_mascota": m[1],
                "raza": m[2],
                "edad": int(m[3]) if m[3] else 0,
                "img_mascota": m[4],
                "estado_aprobacion": m[5]
            } for m in mascotas
        ]
        
    @staticmethod
    def obtener_por_id(id_mascota):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id_mascota, nombre_mascota, raza, fecha_nacimiento, sexo, img_mascota, id_dueño
            FROM mascota
            WHERE id_mascota = %s
        """, (id_mascota,))
        mascota = cur.fetchone()
        cur.close()
        conn.close()
        if mascota:
            return {
                "id_mascota": mascota[0],
                "nombre_mascota": mascota[1],
                "raza": mascota[2],
                "fecha_nacimiento": mascota[3].isoformat() if mascota[3] else "",
                "sexo": mascota[4],
                "img_mascota": mascota[5],
                "id_dueño": mascota[6]
            }
        return None

    @staticmethod
    def editar(id_mascota, nombre, raza, fecha, sexo, img):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE mascota
            SET nombre_mascota = %s,
                raza = %s,
                fecha_nacimiento = %s,
                sexo = %s,
                img_mascota = %s
            WHERE id_mascota = %s
        """, (nombre, raza, fecha, sexo, img, id_mascota))
        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def borrar(id_mascota):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "DELETE FROM mascota WHERE id_mascota = %s",
            (id_mascota,)
        )

        conn.commit()
        cur.close()
        conn.close()


#NUESTRA CLASE MATCH----------------------------------------------------------------------------------------------------------------

class Match: 
    @staticmethod
    def mascotas_para_match(id_mascota_origen, id_usuario):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                m.id_mascota,
                m.nombre_mascota,
                m.raza,

                CASE 
                    WHEN age(current_date, m.fecha_nacimiento) < interval '1 year'
                    THEN EXTRACT(MONTH FROM age(current_date, m.fecha_nacimiento))::int
                    ELSE EXTRACT(YEAR FROM age(current_date, m.fecha_nacimiento))::int
                END AS edad,

                CASE 
                    WHEN age(current_date, m.fecha_nacimiento) < interval '1 year'
                    THEN 'meses'
                    ELSE 'años'
                END AS tipo_edad,

                m.sexo,
                m.img_mascota

            FROM mascota m
            WHERE m.id_dueño != %s
            AND m.id_mascota NOT IN (
                SELECT id_mascota_destino
                FROM matches
                WHERE id_mascota_origen = %s
            )
            ORDER BY RANDOM()
            LIMIT 1
        """, (id_usuario, id_mascota_origen))

        row = cur.fetchone()
        cur.close()
        conn.close()

        if not row:
            return {"fin": True}

        return {
            "id": row[0],
            "nombre": row[1],
            "raza": row[2],
            "edad": row[3],
            "tipo_edad": row[4],
            "sexo": row[5],
            "imagen": row[6]
        }

    @staticmethod
    def guardar_match(id_origen, id_destino):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO matches (id_mascota_origen, id_mascota_destino)
            VALUES (%s, %s)
        """, (id_origen, id_destino))

        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def likes_recibidos(usuario):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
                SELECT 
                    m2.id_mascota,
                    m2.nombre_mascota,
                    m2.sexo,
                    m2.img_mascota,
                    ma.id_match,
                    m1.nombre_mascota AS mascota_mia
                FROM matches ma
                JOIN mascota m1 ON m1.id_mascota = ma.id_mascota_destino
                JOIN mascota m2 ON m2.id_mascota = ma.id_mascota_origen
                WHERE m1.id_dueño = %s
                AND ma.estado = 'pendiente'
                ORDER BY m1.nombre_mascota

        """, (usuario,))

        rows = cur.fetchall()
        cur.close()
        conn.close()

        data = {}
        for r in rows:
            mascota_mia = r[5]
            if mascota_mia not in data:
                data[mascota_mia] = []

            data[mascota_mia].append({
                "id_match": r[4],
                "nombre": r[1],
                "sexo": r[2],
                "imagen": r[3],
                "edad": Match.calcular_edad(r[0])
            })

        return [
            {"mascota_nombre": k, "likes": v}
            for k, v in data.items()
        ]

    @staticmethod
    def aceptar_match(id_match):
        conn = get_connection()
        cur = conn.cursor()

        #  obtener datos del like original
        cur.execute("""
            SELECT id_mascota_origen, id_mascota_destino
            FROM matches
            WHERE id_match = %s
        """, (id_match,))
        origen, destino = cur.fetchone()

        #  aceptar el like original
        cur.execute("""
            UPDATE matches
            SET estado = 'aceptado'
            WHERE id_match = %s
        """, (id_match,))

        #  crear match inverso SI NO EXISTE
        cur.execute("""
            INSERT INTO matches (id_mascota_origen, id_mascota_destino, estado)
            SELECT %s, %s, 'aceptado'
            WHERE NOT EXISTS (
                SELECT 1 FROM matches
                WHERE id_mascota_origen = %s
                AND id_mascota_destino = %s
            )
        """, (destino, origen, destino, origen))

        conn.commit()
        cur.close()
        conn.close()



    @staticmethod
    def cancelar_match(id_match):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE matches
            SET estado = 'rechazado'
            WHERE id_match = %s
        """, (id_match,))

        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def mis_matches(usuario):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT DISTINCT ON (
                LEAST(ma.id_mascota_origen, ma.id_mascota_destino),
                GREATEST(ma.id_mascota_origen, ma.id_mascota_destino)
            )
                m_mia.nombre_mascota AS mascota_mia,
                m_otra.id_mascota,
                m_otra.nombre_mascota,
                m_otra.sexo,
                m_otra.img_mascota,
                ma.id_match
            FROM matches ma
            JOIN mascota m_mia 
                ON m_mia.id_mascota = 
                    CASE 
                        WHEN ma.id_mascota_origen IN (
                            SELECT id_mascota FROM mascota WHERE id_dueño = %s
                        )
                        THEN ma.id_mascota_origen
                        ELSE ma.id_mascota_destino
                    END
            JOIN mascota m_otra 
                ON m_otra.id_mascota =
                    CASE 
                        WHEN ma.id_mascota_origen = m_mia.id_mascota
                        THEN ma.id_mascota_destino
                        ELSE ma.id_mascota_origen
                    END
            WHERE ma.estado = 'aceptado'
            ORDER BY
                LEAST(ma.id_mascota_origen, ma.id_mascota_destino),
                GREATEST(ma.id_mascota_origen, ma.id_mascota_destino)
        """, (usuario,))

        rows = cur.fetchall()
        cur.close()
        conn.close()

        data = {}
        for r in rows:
            mascota = r[0]
            if mascota not in data:
                data[mascota] = []

            data[mascota].append({
                "id_match": r[5],
                "nombre": r[2],
                "sexo": r[3],
                "imagen": r[4],
                "edad": Match.calcular_edad(r[1])
            })

        return [
                {"mascota_nombre": k, "matches": v}
                for k, v in data.items()
            ]
    @staticmethod
    def calcular_edad(id_mascota):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT fecha_nacimiento
            FROM mascota
            WHERE id_mascota = %s
        """, (id_mascota,))

        fecha = cur.fetchone()[0]
        cur.close()
        conn.close()

        from datetime import date
        hoy = date.today()
        meses = (hoy.year - fecha.year) * 12 + hoy.month - fecha.month

        if meses < 12:
            return f"{meses} meses"
        return f"{meses // 12} años"

#NUESTRA CLASE CITA----------------------------------------------------------------------------------------------
class Cita:

    @staticmethod
    def crear_verificacion(id_mascota):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT id_veterinario, horarios_disponible
            FROM veterinarios
            WHERE especialidad = 'Medicina General'
        """)
        vet = random.choice(cur.fetchall())

        fecha = Cita.fecha_lunes_viernes()
        hora = random.choice(vet[1])

        cur.execute("""
            INSERT INTO citasvet
            (tipo_consulta, id_veterinario, fecha_cita, hora_cita, id_mascota, motivo_consulta)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            "Verificación",
            vet[0],
            fecha,
            hora,
            id_mascota,
            "Verificación inicial"
        ))

        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def fecha_lunes_viernes():
        hoy = date.today()
        while True:
            dia = hoy + timedelta(days=random.randint(1, 10))
            if dia.weekday() < 5:
                return dia
            
    @staticmethod
    def crear(tipo, veterinario, fecha, hora, mascota, motivo):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO citasvet
            (tipo_consulta, id_veterinario, fecha_cita, hora_cita, id_mascota, motivo_consulta)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (tipo, veterinario, fecha, hora, mascota, motivo))

        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def obtener_por_usuario_citas(usuario_id):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT c.id_cita,
                c.fecha_cita,
                c.hora_cita,
                c.motivo_consulta,
                m.nombre_mascota AS mascota,
                v.nombre_veterinario AS veterinario
            FROM citasvet c
            JOIN mascota m ON c.id_mascota = m.id_mascota
            JOIN veterinarios v ON c.id_veterinario = v.id_veterinario
            WHERE m.id_dueño = %s
            ORDER BY c.fecha_cita, c.hora_cita
        """, (usuario_id,))

        citas = cur.fetchall()

        cur.close()
        conn.close()

        resultado = []
        for c in citas:
            resultado.append({
                "id_cita": c[0],
                "fecha": c[1].strftime("%Y-%m-%d"),
                "hora": c[2].strftime("%H:%M"),
                "motivo": c[3],
                "mascota": c[4],
                "veterinario": c[5]
            })

        return resultado

    @staticmethod
    def cancelar(id_cita, usuario_id):
        conn = get_connection()
        cur = conn.cursor()

        # Seguridad: solo cancela citas del usuario
        cur.execute("""
            DELETE FROM citasvet
            WHERE id_cita = %s
            AND id_mascota IN (
                SELECT id_mascota FROM mascota WHERE id_dueño = %s
            )
        """, (id_cita, usuario_id))

        conn.commit()
        cur.close()
        conn.close()


#NEUSTRA CLASE VETERINARIO -------------------------------------------------------------------------------
class Veterinario:


    @staticmethod
    def disponibilidad(id_veterinario):
        conn = get_connection()
        cur = conn.cursor()

        # Horarios base del veterinario
        cur.execute("""
            SELECT horarios_disponible
            FROM veterinarios
            WHERE id_veterinario = %s
        """, (id_veterinario,))
        horarios = cur.fetchone()[0]

        # Citas ocupadas
        cur.execute("""
            SELECT fecha_cita, hora_cita
            FROM citasvet
            WHERE id_veterinario = %s
        """, (id_veterinario,))
        ocupadas = cur.fetchall()

        cur.close()
        conn.close()

        # Convertimos ocupadas a dict
        ocupadas_dict = {}
        for f, h in ocupadas:
            f = f.isoformat()
            h = h.strftime("%H:%M")
            ocupadas_dict.setdefault(f, []).append(h)

        disponibles = []

        hoy = date.today()
        for i in range(1, 15):  # próximos 14 días
            dia = hoy + timedelta(days=i)

            if dia.weekday() >= 5:  # sábado o domingo
                continue

            fecha_str = dia.isoformat()

            horas_libres = [
                h.strftime("%H:%M") for h in horarios
                if fecha_str not in ocupadas_dict
                or h.strftime("%H:%M") not in ocupadas_dict[fecha_str]
            ]

            if horas_libres:
                disponibles.append({
                    "fecha": fecha_str,
                    "horas": horas_libres
                })

        return disponibles
    @staticmethod
    def obtener_todos():
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id_veterinario, nombre_veterinario, especialidad, horarios_disponible
            FROM veterinarios
        """)
        vets = cur.fetchall()
        cur.close()
        conn.close()

        return [
            {
                "id_veterinario": v[0],
                "nombre_veterinario": v[1],
                "especialidad": v[2],
                "horarios_disponible": [h.strftime("%H:%M") for h in v[3]]
            }
            for v in vets
        ]
    @staticmethod
    def obtener_por_id(id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT nombre_veterinario, especialidad, horarios_disponible
            FROM veterinarios
            WHERE id_veterinario = %s
        """, (id,))
        v = cur.fetchone()
        cur.close()
        conn.close()

        if not v:
            return None

        return {
            "nombre_veterinario": v[0],
            "especialidad": v[1],
            "horarios_disponible": [h.strftime("%H:%M") for h in v[2]]
        }

    @staticmethod
    def listar_admin():
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id_veterinario,
                   nombre_veterinario,
                   especialidad,
                   horarios_disponible
            FROM veterinarios
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()

        return [{
            "id": r[0],
            "nombre": r[1],
            "especialidad": r[2],
            "horarios": [h.strftime("%H:%M") for h in r[3]]
        } for r in rows]

    @staticmethod
    def crear(nombre, especialidad, horarios):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO veterinarios (nombre_veterinario, especialidad, horarios_disponible)
            VALUES (%s, %s, %s::time[])
        """, (nombre, especialidad, horarios))

        conn.commit()
        cur.close()
        conn.close()




    @staticmethod
    def editar(id, nombre, especialidad, horarios):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE veterinarios
            SET nombre_veterinario = %s,
                especialidad = %s,
                horarios_disponible = %s::time[]
            WHERE id_veterinario = %s
        """, (nombre, especialidad, horarios, id))

        conn.commit()
        cur.close()
        conn.close()


    @staticmethod
    def eliminar(id_veterinario):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM veterinarios WHERE id_veterinario=%s", (id_veterinario,))
        conn.commit()
        cur.close()
        conn.close()


#CLASE ADMINISTRADOR --------------------------------------------------------------------------------------------------
class Administrador:

    @staticmethod
    def listar():
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id_actividad,
                   nombre_actividad,
                   tipo_actividad,
                   fecha_actividad,
                   hora_actividad,
                   lugar_actividad,
                   maximo_mascotas,
                   img_actividad
            FROM actividades
            ORDER BY fecha_actividad DESC
        """)
        rows = cur.fetchall()
        cur.close()
        conn.close()

        return [{
            "id_actividad": r[0],
            "nombre_actividad": r[1],
            "tipo_actividad": r[2],
            "fecha_actividad": r[3].isoformat(),
            "hora_actividad": r[4].strftime("%H:%M"),
            "lugar_actividad": r[5],
            "maximo_mascotas": r[6],
            "img_actividad": r[7]
        } for r in rows]

    @staticmethod
    def listar_por_id(id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT nombre_actividad, tipo_actividad, fecha_actividad,
                   hora_actividad, lugar_actividad, maximo_mascotas, img_actividad
            FROM actividades
            WHERE id_actividad = %s
        """, (id,))
        f = cur.fetchone()
        cur.close()
        conn.close()

        if not f:
            return None

        return {
            "nombre_actividad": f[0],
            "tipo_actividad": f[1],
            "fecha_actividad": f[2].strftime("%Y-%m-%d"),
            "hora_actividad": f[3].strftime("%H:%M"),
            "lugar_actividad": f[4],
            "maximo_mascotas": f[5],
            "img_actividad": f[6]
        }

    @staticmethod
    def crear(nombre, tipo, fecha, hora, lugar, maximo, img):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO actividades
            (nombre_actividad, tipo_actividad, fecha_actividad, hora_actividad,
             lugar_actividad, maximo_mascotas, img_actividad)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (nombre, tipo, fecha, hora, lugar, maximo, img))
        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def editar(id, nombre, tipo, fecha, hora, lugar, maximo, img):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE actividades SET
                nombre_actividad=%s,
                tipo_actividad=%s,
                fecha_actividad=%s,
                hora_actividad=%s,
                lugar_actividad=%s,
                maximo_mascotas=%s,
                img_actividad=%s
            WHERE id_actividad=%s
        """, (nombre, tipo, fecha, hora, lugar, maximo, img, id))
        conn.commit()
        cur.close()
        conn.close()


    @staticmethod
    def eliminar(id_actividad):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM actividades WHERE id_actividad=%s", (id_actividad,))
        conn.commit()
        cur.close()
        conn.close()



#CLASE ACTIVIDAD-------------------------------------------------------------------------------------
class Actividad:
    
    @staticmethod
    def contar_inscritos(id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT COUNT(*) FROM misActividades WHERE id_actividad=%s",
            (id,))
        total = cur.fetchone()[0]
        cur.close()
        conn.close()
        return total

    @staticmethod
    @staticmethod
    def inscribir(id_actividad, mascotas):
        conn = get_connection()
        cur = conn.cursor()

        for m in mascotas:
            cur.execute("""
                SELECT 1 FROM misActividades
                WHERE id_actividad = %s AND id_mascota = %s
            """, (id_actividad, m))

            if cur.fetchone():
                raise Exception("Mascota ya inscrita")

            cur.execute("""
                INSERT INTO misActividades (id_actividad, id_mascota)
                VALUES (%s,%s)
            """, (id_actividad, m))

        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def obtener_mascotas_inscritas(id_actividad):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id_mascota
            FROM misActividades
            WHERE id_actividad = %s
        """, (id_actividad,))

        data = [r[0] for r in cur.fetchall()]

        cur.close()
        conn.close()
        return data

    @staticmethod
    def mis_actividades(usuario):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                a.id_actividad,
                m.id_mascota,
                a.nombre_actividad,
                a.fecha_actividad,
                a.hora_actividad,
                a.lugar_actividad,
                m.nombre_mascota
            FROM misActividades ma
            JOIN actividades a ON a.id_actividad = ma.id_actividad
            JOIN mascota m ON m.id_mascota = ma.id_mascota
            WHERE m.id_dueño = %s
            ORDER BY a.fecha_actividad, a.hora_actividad
        """, (usuario,))

        rows = cur.fetchall()
        cur.close()
        conn.close()

        return [
            {
                "id_actividad": r[0],
                "id_mascota": r[1],
                "actividad": r[2],
                "fecha": r[3].strftime("%Y-%m-%d"),
                "hora": str(r[4]),
                "lugar": r[5],
                "mascota": r[6]
            }
            for r in rows
        ]


    @staticmethod
    def obtener_disponibles():
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                a.id_actividad,
                a.nombre_actividad,
                a.tipo_actividad,
                a.fecha_actividad,
                a.hora_actividad,
                a.lugar_actividad,
                a.maximo_mascotas,
                a.img_actividad,
                COUNT(ma.id_mascota) AS inscritos
            FROM actividades a
            LEFT JOIN misActividades ma 
                ON a.id_actividad = ma.id_actividad
            GROUP BY a.id_actividad
            HAVING COUNT(ma.id_mascota) < a.maximo_mascotas
            ORDER BY a.fecha_actividad
        """)

        rows = cur.fetchall()
        cur.close()
        conn.close()

        return [
            {
                "id": r[0],
                "nombre": r[1],
                "tipo": r[2],
                "fecha": str(r[3]),
                "hora": str(r[4]),
                "lugar": r[5],
                "maximo": r[6],
                "img": r[7],
                "inscritos": r[8]
            }
            for r in rows
        ]
    
    @staticmethod
    def cancelar_inscripcion(id_actividad, id_mascota, usuario):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM misActividades
            USING mascota
            WHERE misActividades.id_mascota = mascota.id_mascota
            AND misActividades.id_actividad = %s
            AND misActividades.id_mascota = %s
            AND mascota.id_dueño = %s
        """, (id_actividad, id_mascota, usuario))

        conn.commit()
        cur.close()
        conn.close()



#CLASE CHAT---------------------------------------------------------------------------------------      
class Chat:

    @staticmethod
    def enviar_mensaje(id_match, id_usuario, mensaje):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO chat_mensajes (id_match, id_usuario, mensaje)
            VALUES (%s, %s, %s)
        """, (id_match, id_usuario, mensaje))

        conn.commit()
        cur.close()
        conn.close()

    @staticmethod
    def obtener_mensajes(id_match, id_usuario):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                cm.mensaje,
                cm.id_usuario
            FROM chat_mensajes cm
            WHERE cm.id_match = %s
            ORDER BY cm.fecha
        """, (id_match,))

        rows = cur.fetchall()
        cur.close()
        conn.close()

        return [
            {
                "texto": r[0],
                "mio": r[1] == id_usuario
            } for r in rows
        ]
