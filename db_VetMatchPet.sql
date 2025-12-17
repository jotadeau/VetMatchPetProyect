-- Database: VetMatchPet_db

CREATE DATABASE "VetMatchPet_db"

-- Table: public.veterinarios


CREATE TABLE IF NOT EXISTS veterinarios
(
    id_veterinario integer NOT NULL DEFAULT ,
    nombre_veterinario character varying(200) NOT NULL UNIQUE,
    especialidad character varying(300)  NOT NULL,
    horarios_disponible time[],
    CONSTRAINT veterinarios_pkey PRIMARY KEY (id_veterinario)
)

-- Table: public.usuarios


CREATE TABLE IF NOT EXISTS usuarios
(
    id_user integer NOT NULL DEFAULT,
    nombre_completo character varying(200) NOT NULL,
    correo character varying(150) NOT NULL,
    direccion character varying(200)  NOT NULL,
    password character varying(200)  NOT NULL,
    CONSTRAINT usuarios_pkey PRIMARY KEY (id_user),
    CONSTRAINT usuarios_correo_key UNIQUE (correo)
)


-- Table: public.misactividades


CREATE TABLE IF NOT EXISTS misactividades
(
    id_actividad integer,
    id_mascota integer,
    CONSTRAINT unica_mascota_actividad UNIQUE (id_actividad, id_mascota),
    CONSTRAINT misactividades_id_actividad_fkey FOREIGN KEY (id_actividad)
        REFERENCES actividades (id_actividad) MATCH SIMPLE
        ON UPDATE NO ACTION
        ON DELETE NO ACTION,
    CONSTRAINT misactividades_id_mascota_fkey FOREIGN KEY (id_mascota)
        REFERENCES mascota (id_mascota) MATCH SIMPLE
        ON UPDATE NO ACTION
        ON DELETE NO ACTION
)



-- Table: public.matches

--

CREATE TABLE IF NOT EXISTS matches
(
    id_match integer NOT NULL DEFAULT,
    id_mascota_origen integer,
    id_mascota_destino integer,
    fecha timestamp without time zone DEFAULT now(),
    estado character varying(20) NOT NULL DEFAULT 'pendiente'::character varying,
    CONSTRAINT id_match PRIMARY KEY (id_match)
)

-- Table: public.mascota

-- DROP TABLE IF EXISTS public.mascota;

CREATE TABLE IF NOT EXISTS mascota
(
    id_mascota integer NOT NULL DEFAULT,
    nombre_mascota character varying(200)  NOT NULL,
    raza character varying(200)  NOT NULL,
    fecha_nacimiento date NOT NULL,
    sexo character varying(200)  NOT NULL,
    img_mascota character varying(300) ,
    id_dueño integer,
    estado_aprobacion boolean,
    CONSTRAINT mascota_pkey PRIMARY KEY (id_mascota),
    CONSTRAINT "id_dueño" FOREIGN KEY ("id_dueño")
        REFERENCES usuarios (id_user)
        ON DELETE CASCADE
)

-- Table: public.citasvet


CREATE TABLE IF NOT EXISTS citasvet
(
    id_cita integer NOT NULL DEFAULT ,
    tipo_consulta character varying(100) NOT NULL,
    id_veterinario integer NOT NULL,
    fecha_cita date NOT NULL,
    hora_cita time without time zone NOT NULL,
    id_mascota integer,
    motivo_consulta character varying(500) NOT NULL,
    CONSTRAINT id_cita PRIMARY KEY (id_cita),
    CONSTRAINT id_mascota FOREIGN KEY (id_mascota)
        REFERENCES mascota (id_mascota)
        ON DELETE CASCADE,
    CONSTRAINT id_veterinario FOREIGN KEY (id_veterinario)
        REFERENCES veterinarios (id_veterinario)
        ON DELETE CASCADE
)

-- Table: public.chat_mensajes


CREATE TABLE IF NOT EXISTS chat_mensajes
(
    id_mensaje integer NOT NULL DEFAULT,
    id_match integer NOT NULL,
    id_usuario integer NOT NULL,
    mensaje text NOT NULL,
    fecha timestamp without time zone DEFAULT ,
    CONSTRAINT id_mensaje PRIMARY KEY (id_mensaje),
    CONSTRAINT id_match FOREIGN KEY (id_match)
        REFERENCES matches (id_match)
        ON DELETE CASCADE,
    CONSTRAINT id_usuario FOREIGN KEY (id_usuario)
        REFERENCES usuarios (id_user)
        ON DELETE CASCADE
)

-- Table: public.chat


CREATE TABLE IF NOT EXISTS chat
(
    id_chat integer NOT NULL ,
    id_match integer,
    fecha_creacion timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT id_chat PRIMARY KEY (id_chat),
    CONSTRAINT id_match FOREIGN KEY (id_match)
        REFERENCES matches (id_match) 
)

-- Table: public.actividades


CREATE TABLE IF NOT EXISTS actividades
(
    id_actividad integer NOT NULL DEFAULT 
    nombre_actividad character varying NOT NULL,
    tipo_actividad character varying NOT NULL,
    fecha_actividad date NOT NULL,
    hora_actividad time without time zone NOT NULL,
    lugar_actividad character varying NOT NULL,
    maximo_mascotas integer,
    img_actividad character varying ,
    CONSTRAINT id_actividad PRIMARY KEY (id_actividad)
)
