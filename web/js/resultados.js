/*
  resultados.js · Código de la página "Resultados" (versión 1)
  Qué hace:  lee datos/resultados.json (lo escribe scripts/08_evaluar.py) y llena las tablas de la
             página; además pide a GitHub los cambios más recientes del repositorio como evidencia.
  Qué usa:   js/comun.js (menú, carga de JSON y avisos).
  Cómo se prueba: abrir el sitio publicado y entrar a "Resultados"; las tablas deben llenarse solas.
*/

var REPOSITORIO = "Souls-Nao/Proyecto-Final-Vigia-Jalisco";
var METODOS = ["cercana", "voraz", "hungaro"];

// ---------------------------------------------------------------------------
// 1. Ayudantes para armar tablas
// ---------------------------------------------------------------------------

// Escribe un número con decimales solo si los tiene ("98" o "27.4"); vacío se muestra como "—".
function numero(valor) {
  if (valor === null || valor === undefined) { return "—"; }
  return Number(valor).toLocaleString("es-MX", { maximumFractionDigits: 1 });
}

// Llena una tabla: "encabezados" es una lista de textos y "renglones", una lista de listas.
function llenarTabla(idTabla, encabezados, renglones) {
  var tabla = document.getElementById(idTabla);
  tabla.innerHTML = "";
  var fila = tabla.insertRow();
  encabezados.forEach(function (texto) {
    var celda = document.createElement("th");
    celda.textContent = texto;
    fila.appendChild(celda);
  });
  renglones.forEach(function (valores) {
    var renglon = tabla.insertRow();
    valores.forEach(function (valor) { renglon.insertCell().textContent = valor; });
  });
}

// Pone un dato del JSON en cada <span data-dato="..."> de la página.
function ponerDato(nombre, texto) {
  document.querySelectorAll('[data-dato="' + nombre + '"]').forEach(function (elemento) {
    elemento.textContent = texto;
  });
}

// ---------------------------------------------------------------------------
// 2. Tablas de resultados
// ---------------------------------------------------------------------------

function tablaClasificacion(datos) {
  var renglones = datos.clasificacion.map(function (f) {
    return [f.anio + " (" + f.uso + ")", f.clasificados_reales, numero(f.precision), numero(f.sensibilidad),
            numero(f.nivel_exacto_reglas) + " / " + numero(f.nivel_exacto_solo_puntos),
            numero(f.nivel_mas_menos_uno_reglas) + " / " + numero(f.nivel_mas_menos_uno_solo_puntos),
            f.criticos_como_bajos_reglas + " / " + f.criticos_como_bajos_solo_puntos];
  });
  llenarTabla("tabla-clasificacion",
    ["Año", "Clasificados como reales", "Precisión", "Sensibilidad", "Mismo nivel (reglas / solo puntos)",
     "±1 nivel (reglas / solo puntos)", "Críticos llamados bajos (reglas / solo puntos)"], renglones);
}

function tablaEstrategias(datos) {
  var renglones = datos.estrategias.map(function (f) {
    return [f.grupo, datos.nombres_metodo[f.metodo], numero(f.costo_del_plan), numero(f.demanda_cubierta_pct) + " %",
            numero(f.incendios_atendidos_pct) + " %", numero(f.primera_llegada_graves_min),
            numero(f.graves_a_tiempo_pct) + " %", numero(f.minutos_promedio)];
  });
  llenarTabla("tabla-estrategias",
    ["Casos", "Método", "Costo del plan", "Demanda cubierta", "Incendios atendidos",
     "Primera llegada a graves (min)", "Graves a tiempo", "Minutos por brigada"], renglones);
  var voraz = datos.hungaro_contra.voraz;
  var cercana = datos.hungaro_contra.cercana;
  var total = voraz.mejor + voraz.empate + voraz.peor;
  document.getElementById("texto-hungaro").innerHTML =
    "<strong>Caso por caso (" + total + " casos):</strong> el húngaro tiene menor costo que el voraz en " + voraz.mejor +
    ", el mismo en " + voraz.empate + " y mayor en " + voraz.peor + "; contra la más cercana es mejor en " +
    cercana.mejor + " y mayor en " + cercana.peor + ".";
}

// Tabla de tiempos: una columna por método (o por algoritmo) y un renglón por tamaño.
function tablaTiempos(idTabla, filas, columnaTamanio, columnaSerie, series, nombres, etiquetaTamanio) {
  var tamanios = [];
  filas.forEach(function (f) { if (tamanios.indexOf(f[columnaTamanio]) === -1) { tamanios.push(f[columnaTamanio]); } });
  var renglones = tamanios.map(function (tamanio) {
    var renglon = [tamanio.toLocaleString("es-MX")];
    series.forEach(function (serie) {
      var fila = filas.filter(function (f) { return f[columnaTamanio] === tamanio && f[columnaSerie] === serie; })[0];
      renglon.push(fila ? numero(fila.milisegundos) : "—");
    });
    return renglon;
  });
  llenarTabla(idTabla, [etiquetaTamanio].concat(series.map(function (s) { return nombres[s] + " (ms)"; })), renglones);
}

function mostrarResultados(datos) {
  ponerDato("casos_reales", datos.casos.reales);
  ponerDato("casos_combinados", datos.casos.combinados);
  ponerDato("tamanios", datos.casos.tamanios_combinados.join(", "));
  ponerDato("minutos_sin_cubrir", datos.minutos_sin_cubrir.toLocaleString("es-MX"));
  ponerDato("minutos_oportunos", datos.minutos_llegada_oportuna);
  tablaClasificacion(datos);
  tablaEstrategias(datos);
  tablaTiempos("tabla-tiempos-reparto", datos.tiempos_algoritmos, "incendios", "metodo", METODOS,
               datos.nombres_metodo, "Incendios a la vez");
  // En el algoritmo base, n son puntos de calor para DBSCAN e incendios candidatos para las reglas.
  llenarTabla("tabla-tiempos-base", ["Algoritmo base", "n", "Milisegundos"],
    datos.tiempos_agrupamiento.map(function (f) {
      return [f.algoritmo === "dbscan" ? "DBSCAN (n = puntos de calor)" : "Reglas (n = incendios candidatos)",
              f.n.toLocaleString("es-MX"), numero(f.milisegundos)];
    }));
}

// ---------------------------------------------------------------------------
// 3. Evidencia: los cambios más recientes del repositorio
// ---------------------------------------------------------------------------

// Pide a GitHub los últimos commits. Si no se puede (sin internet o límite de GitHub), deja el enlace.
function mostrarCommits() {
  fetch("https://api.github.com/repos/" + REPOSITORIO + "/commits?per_page=15")
    .then(function (respuesta) {
      if (!respuesta.ok) { throw new Error("GitHub respondió " + respuesta.status); }
      return respuesta.json();
    })
    .then(function (commits) {
      llenarTabla("tabla-commits", ["Fecha", "Quién", "Cambio"], commits.map(function (c) {
        return [c.commit.author.date.slice(0, 10), c.commit.author.name, c.commit.message.split("\n")[0]];
      }));
    })
    .catch(function () {
      llenarTabla("tabla-commits", ["Aviso"],
        [["No se pudo pedir el historial a GitHub en este momento; se puede ver completo en el enlace de arriba."]]);
    });
}

// Punto de partida de la página.
function iniciarPagina() {
  dibujarMenu();
  cargarJSON("datos/resultados.json", mostrarResultados, function (mensaje) {
    mostrarAviso("estado-resultados", mensaje);
  });
  mostrarCommits();
}

iniciarPagina();
