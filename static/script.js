async function post(url, datos) {
    let r;
    try {
        r = await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(datos || {}),
        });
    } catch (e) {
        throw new Error("No se pudo conectar con el servidor");
    }
    const json = await r.json();
    if (!r.ok) throw new Error(json.error || "Error");
    return json;
}

function mensaje(el, texto, error) {
    el.textContent = texto;
    el.style.color = error ? "#ff8a8a" : "";
}

function llenarLista(el, items) {
    el.innerHTML = "";
    items.forEach((t) => {
        const li = document.createElement("li");
        li.textContent = t;
        el.appendChild(li);
    });
}

async function accion(boton, estado, fn) {
    boton.disabled = true;
    try {
        await fn();
    } catch (e) {
        mensaje(estado, e.message, true);
    }
    boton.disabled = false;
}

/* Descarga de los libros  */

const btnDescargar = document.getElementById("btn-descargar");
const estadoDescarga = document.getElementById("estado-descarga");

btnDescargar.onclick = () =>
    accion(btnDescargar, estadoDescarga, async () => {
        const n = parseInt(document.getElementById("cantidad").value);
        if (!n || n < 1 || n > 100) throw new Error("Pon un numero entre 1 y 100");
        mensaje(estadoDescarga, "Descargando, tarda un rato...");
        const r = await post("/api/descargar", { cantidad: n });
        mensaje(estadoDescarga, `Se descargaron ${r.total} libros`);
        llenarLista(document.getElementById("resultado-descarga"), r.libros);
       await cargarLibros();
    });

async function cargarLibros() {
    const libros = await (await fetch("/api/libros")).json();
    for (const id of ["libro-describir", "libro-gusta"]) {
        const sel = document.getElementById(id);
        sel.innerHTML = "";
        libros.forEach((l) => sel.add(new Option(l, l)));
    }
}

/* calcula el peso TF-IDF*/
const btnCalcular = document.getElementById("btn-calcular");
const estadoCalculo = document.getElementById("estado-calculo");

btnCalcular.onclick = () =>
    accion(btnCalcular, estadoCalculo, async () => {
        mensaje(estadoCalculo, "Calculando con PySpark...");
        const r = await post("/api/calcular");
        mensaje(estadoCalculo, `Listo, matriz de ${r.total} x ${r.total} guardada`);
    });

const btnDescribir = document.getElementById("btn-describir");

btnDescribir.onclick = async () => {
    const libro = document.getElementById("libro-describir").value;
    const n = parseInt(document.getElementById("num-palabras").value);
    if (!libro || !n || n < 1) {
        alert("Elige un libro y pon un numero mayor a 0");
        return;
    }
    btnDescribir.disabled = true;
    try {
        const r = await post("/api/describir", { libro, n });
        llenarLista(document.getElementById("resultado-describir"), r.resultado);
    } catch (e) {
        alert(e.message);
    }
    btnDescribir.disabled = false;
};

const btnRecomendar = document.getElementById("btn-recomendar");

btnRecomendar.onclick = async () => {
    const libro = document.getElementById("libro-gusta").value;
    const n = parseInt(document.getElementById("num-recomendaciones").value);
    if (!libro || !n || n < 1) {
        alert("Elige un libro y pon un numero mayor a 0");
        return;
    }
    btnRecomendar.disabled = true;
    try {
        const r = await post("/api/recomendar", { libro, n });
        llenarLista(document.getElementById("resultado-recomendar"), r.resultado);
    } catch (e) {
        alert(e.message);
    }
    btnRecomendar.disabled = false;
};

cargarLibros();