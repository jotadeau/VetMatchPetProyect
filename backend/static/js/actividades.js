// Lista de actividades (simulación)
const actividades = [
    {
        id: 1,
        titulo: "Carrera Agility para Principiantes",
        fecha: "Sábado, 26 de Octubre, 10:00 - 12:00",
        descripcion: "Una introducción divertida y segura al mundo del agility.",
        lugar: "Parque Central, Zona Norte",
        max: "10 mascotas",
        tipo: "agility",
        mes: "octubre",
        img: "../assets/img/CarreraAgilitty.jpeg"
    },
    {
        id: 2,
        titulo: "Jornada de Socialización para Cachorros",
        fecha: "Domingo, 27 de Octubre, 09:00 - 13:00",
        descripcion: "Una actividad para que los cachorros aprendan a interactuar.",
        lugar: "Área Canina del Río",
        max: "13 mascotas",
        tipo: "socialización",
        mes: "octubre",
        img: "../assets/img/socializacionPerritos.jpg"
    },
    {
        id: 3,
        titulo: "Taller de Obediencia Canina Avanzada",
        fecha: "Sábado, 1 de Noviembre, 16:00 - 18:00",
        descripcion: "Perfecciona comandos avanzados con entrenadores.",
        lugar: "Centro Comunitario Oeste",
        max: "12 mascotas",
        tipo: "obediencia",
        mes: "noviembre",
        img: "../assets/img/obedienciaCanina.jpg"
    },
    {
        id: 4,
        titulo: "Día de Piscina y Juegos Acuáticos",
        fecha: "Domingo, 2 de Noviembre, 11:00 - 13:30",
        descripcion: "Un evento refrescante lleno de juegos y natación segura.",
        lugar: "Club Canino ‘AquaPets’",
        max: "20 mascotas",
        tipo: "acuático",
        mes: "noviembre",
        img: "../assets/img/piscinaperros.png"
    }
];

let misActividades = [];

// Renderizar actividades
function cargarActividades() {
    const cont = document.getElementById("listaActividades");
    cont.innerHTML = "";

    actividades.forEach(a => {
        cont.innerHTML += `
            <div class="card">
                <img src="${a.img}">
                <div class="card-content">
                    <p class="fecha">${a.fecha}</p>
                    <h4>${a.titulo}</h4>
                    <p class="descripcion">${a.descripcion}</p>

                    <div class="info-row">📍 ${a.lugar}</div>
                    <div class="info-row">🐾 Máximo ${a.max}</div>

                    <button class="btn-inscribir" onclick="inscribir(${a.id})">Inscribirse</button>
                </div>
            </div>
        `;
    });
}

// Guardar en "Mis Actividades"
function inscribir(id) {
    const actividad = actividades.find(a => a.id === id);
    if (!actividad) return;

    misActividades.push(actividad);
    actualizarMisActividades();
    alert("¡Actividad inscrita!");
}

function actualizarMisActividades() {
    const lista = document.getElementById("misActividades");
    lista.innerHTML = "";

    misActividades.forEach(a => {
        lista.innerHTML += `<li>📌 ${a.titulo} — ${a.fecha}</li>`;
    });
}

// Inicializar
cargarActividades();
