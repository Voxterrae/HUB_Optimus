(() => {
  "use strict";

  const initial = [
    {id:"EVT-HUB-001",title:"Runtime status snapshot",source:"HUB Optimus",status:"observed",age:"2 min",schema:"fixture.v1",time:"2026-12-17T09:00:00Z",hash:"sha256:demo-001",description:"Observación sintética del estado publicado por un productor de ejemplo.",kind:"status"},
    {id:"EVT-REL-002",title:"Relay event receipt",source:"Reley",status:"observed",age:"4 min",schema:"fixture.v1",time:"2026-12-17T08:58:00Z",hash:"sha256:demo-002",description:"Recibo sintético de evento. No representa una conexión con Reley.",kind:"receipt"},
    {id:"EVT-DEV-003",title:"Device observation",source:"Device Bridge",status:"unknown",age:"—",schema:"fixture.v1",time:"2026-12-17T08:54:00Z",hash:"sha256:demo-003",description:"La fuente no aporta una observación concluyente. Unknown no significa offline.",kind:"device"},
    {id:"EVT-OPR-004",title:"Human-reviewed evidence ref",source:"Operator",status:"inferred",age:"12 min",schema:"fixture.v1",time:"2026-12-17T08:50:00Z",hash:"sha256:demo-004",description:"Relación inferida para demostrar trazabilidad. Requiere revisión humana.",kind:"evidence"}
  ];

  let records = structuredClone(initial);
  let stream = initial.map(r => ({id:r.id,title:r.title,status:r.status}));
  let duplicates = 0;
  let invalid = 0;
  let sequence = 5;
  let selected = records[0].id;

  const $ = id => document.getElementById(id);
  const esc = value => String(value).replace(/[&<>"']/g, c => ({
    "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"
  }[c]));
  const timeNow = () => new Date().toLocaleTimeString("es-ES",{hour12:false});

  function log(level, message) {
    const row = document.createElement("div");
    row.className = "log-line";
    row.innerHTML = `<time>${timeNow()}</time><span class="log-${level}">${level.toUpperCase()}</span><p>${esc(message)}</p>`;
    $("console-log").prepend(row);
  }

  function statusLabel(status) {
    return status.charAt(0).toUpperCase()+status.slice(1);
  }

  function renderTable() {
    const query = $("search-input").value.toLowerCase();
    const filter = $("status-filter").value;
    const visible = records.filter(r =>
      (filter === "all" || r.status === filter) &&
      [r.id,r.title,r.source,r.status].join(" ").toLowerCase().includes(query)
    );

    if (!visible.some(r => r.id === selected)) selected = visible[0]?.id ?? null;

    $("evidence-rows").innerHTML = visible.map(r =>
      `<tr data-id="${esc(r.id)}" class="${r.id===selected?"selected":""}" tabindex="0" aria-label="Ver ${esc(r.id)}"><td>${esc(r.id)}</td><td class="producer">${esc(r.source)}</td><td><span class="state-pill state-${r.status}">${r.status}</span></td><td>${esc(r.age)}</td><td>↗</td></tr>`
    ).join("");
    $("empty-state").hidden = visible.length !== 0;
    $("event-count").textContent = `${records.length} referencias`;

    document.querySelectorAll("#evidence-rows tr").forEach(row => {
      const choose = () => {
        selected = row.dataset.id;
        renderTable();
        renderDetail();
        const selectedRow = [...document.querySelectorAll("#evidence-rows tr")]
          .find(node => node.dataset.id === selected);
        if (selectedRow) selectedRow.focus({preventScroll:true});
      };
      row.addEventListener("click", choose);
      row.addEventListener("keydown", e => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          choose();
        }
      });
    });
  }

  function renderDetail() {
    const r = records.find(x => x.id === selected);
    $("detail-id").textContent = r?.id ?? "—";
    $("detail-title").textContent = r?.title ?? "Sin selección";
    $("detail-description").textContent = r?.description ?? "No hay referencias que coincidan con los filtros.";
    $("detail-source").textContent = r?.source ?? "—";
    $("detail-status").textContent = r ? statusLabel(r.status) : "—";
    $("detail-schema").textContent = r?.schema ?? "—";
    $("detail-time").textContent = r?.time ?? "—";
    $("detail-hash").textContent = r?.hash ?? "—";
  }

  function renderStream() {
    const visible = stream.slice(0,12);
    $("stream-list").innerHTML = visible.map(x =>
      `<div class="stream-item"><small>${esc(x.status.toUpperCase())}</small><b>${esc(x.id)}</b><span>${esc(x.title)}</span></div>`
    ).join("");
    $("stream-total").textContent = `${stream.length} EVENTS`;
  }

  function renderMetrics() {
    const unknownCount = records.filter(r => r.status === "unknown").length;
    $("signal-count").textContent = String(records.length).padStart(2,"0");
    $("valid-count").textContent = String(records.length).padStart(2,"0");
    $("duplicate-count").textContent = String(duplicates).padStart(2,"0");
    $("invalid-count").textContent = String(invalid).padStart(2,"0");
    $("unknown-count").textContent = String(unknownCount).padStart(2,"0");

    const box = $("rule-output");
    if (unknownCount > 0) {
      box.innerHTML = '<span class="rule-mark">◇</span><div><b>Observación desconocida</b><small>Hay una fuente sin respuesta concluyente. No se infiere estado offline.</small></div>';
    } else if (invalid > 0) {
      box.innerHTML = '<span class="rule-mark">!</span><div><b>Payload rechazado</b><small>El validador local ha rechazado un evento mal formado.</small></div>';
    } else if (duplicates > 0) {
      box.innerHTML = '<span class="rule-mark">↺</span><div><b>Duplicado controlado</b><small>El mismo event ID no se ha insertado por segunda vez.</small></div>';
    } else {
      box.innerHTML = '<span class="rule-mark">◇</span><div><b>Sin anomalías sintéticas</b><small>Las reglas solo evalúan los fixtures de esta sesión.</small></div>';
    }
  }

  function render() {
    renderTable();
    renderDetail();
    renderStream();
    renderMetrics();
  }

  function addStream(id,title,status) {
    stream.unshift({id,title,status});
    renderStream();
  }

  function emit() {
    const id = `EVT-LAB-${String(sequence++).padStart(3,"0")}`;
    const r = {
      id,title:"Synthetic context observation",source:"Local Lab",status:"observed",
      age:"ahora",schema:"fixture.v1",time:new Date().toISOString(),
      hash:`sha256:local-${id.toLowerCase()}`,
      description:"Evento generado localmente por el simulador. No ha salido del navegador.",
      kind:"synthetic"
    };
    records.unshift(r);
    selected = id;
    addStream(id,r.title,"observed");
    log("ok",`Evento ${id} validado e indexado en memoria.`);
    render();
  }

  $("emit-event").addEventListener("click",emit);

  $("emit-duplicate").addEventListener("click",() => {
    const r = records[0];
    if (!r) return;
    duplicates++;
    log("warn",`Duplicado de ${r.id} detectado. No se crea una segunda referencia.`);
    addStream(r.id,"Duplicate rejected","duplicate");
    renderMetrics();
  });

  $("emit-invalid").addEventListener("click",() => {
    invalid++;
    log("error","Payload rechazado: falta event_id y schema_version. No se incorpora al índice.");
    addStream("INVALID-PAYLOAD","Schema validation failed","rejected");
    renderMetrics();
  });

  $("emit-timeout").addEventListener("click",() => {
    const id = `EVT-TIMEOUT-${String(sequence++).padStart(3,"0")}`;
    const r = {
      id,title:"Source response timeout",source:"Device Bridge (fixture)",status:"unknown",
      age:"sin respuesta",schema:"fixture.v1",time:new Date().toISOString(),
      hash:`sha256:timeout-${id.toLowerCase()}`,
      description:"No hubo respuesta dentro del plazo sintético. El estado permanece unknown; no se declara offline.",
      kind:"timeout"
    };
    records.unshift(r);
    selected = id;
    addStream(id,r.title,"unknown");
    log("warn",`Timeout de ${id}. Estado = unknown; no se infiere offline.`);
    render();
  });

  $("rebuild").addEventListener("click",() => {
    log("ok","Read model reconstruido desde las referencias en memoria. No se ha consultado ninguna fuente.");
    render();
  });

  $("reset-lab").addEventListener("click",() => {
    records = structuredClone(initial);
    stream = initial.map(r => ({id:r.id,title:r.title,status:r.status}));
    duplicates = 0;
    invalid = 0;
    sequence = 5;
    selected = records[0].id;
    $("search-input").value = "";
    $("status-filter").value = "all";
    $("console-log").innerHTML = "";
    log("ok","Sesión reiniciada. Fixtures sintéticos restaurados.");
    render();
  });

  $("search-input").addEventListener("input",() => {
    renderTable();
    renderDetail();
  });
  $("status-filter").addEventListener("change",() => {
    renderTable();
    renderDetail();
  });

  render();
})();