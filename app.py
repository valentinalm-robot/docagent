import os
import base64
import datetime
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

for k in ["GEMINI_API_KEY", "FIREBASE_API_KEY", "FIREBASE_AUTH_DOMAIN",
          "FIREBASE_PROJECT_ID", "FIREBASE_STORAGE_BUCKET",
          "FIREBASE_MESSAGING_SENDER_ID", "FIREBASE_APP_ID", "SKIP_AUTH"]:
    try:
        if k in st.secrets:
            os.environ[k] = st.secrets[k]
    except Exception:
        pass

st.set_page_config(page_title="DocAgent O&M", page_icon="⬡", layout="wide")

# --- CSS ---
_css_parts = [
    "@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&display=swap');",
    "html,body,[class*=css]{font-family:'Space Grotesk',sans-serif!important}",
    ".stApp{background:#0d0d1a;color:#e0e0f0}",
    "section[data-testid=stSidebar]{background:#0a0a16!important;border-right:1px solid #1e1e3a}",
    "section[data-testid=stSidebar] *{color:#c0c0e0!important}",
    "#MainMenu,footer,header{visibility:hidden}",
    ".card{background:#12122a;border:1px solid #1e1e3a;border-radius:12px;padding:18px 22px;margin-bottom:14px}",
    ".card-title{font-size:11px;font-weight:600;color:#8888cc;text-transform:uppercase;letter-spacing:1px;margin-bottom:10px}",
    ".stat-row{display:flex;gap:12px;margin-bottom:18px}",
    ".stat-card{flex:1;background:#12122a;border:1px solid #1e1e3a;border-radius:10px;padding:14px 16px;text-align:center}",
    ".s-val{font-size:24px;font-weight:700;line-height:1}",
    ".s-lbl{font-size:10px;color:#666;text-transform:uppercase;letter-spacing:1px;margin-top:3px}",
    ".green{color:#00cc66}.yellow{color:#ffaa00}.red{color:#ff4444}.blue{color:#00d4ff}",
    ".product-card{background:#12122a;border:1px solid #1e1e3a;border-radius:10px;padding:16px 20px;margin-bottom:10px;display:flex;align-items:center;gap:14px}",
    ".progress-bar{height:4px;background:#1e1e3a;border-radius:2px;margin-top:6px;overflow:hidden}",
    ".progress-fill{height:100%;border-radius:2px}",
    ".doc-row{background:#12122a;border:1px solid #1e1e3a;border-radius:10px;padding:14px 18px;margin-bottom:10px}",
    ".doc-title{font-size:14px;font-weight:700;color:#e0e0f0}",
    ".doc-hint{font-size:11px;color:#777;margin-top:2px}",
    ".pill{display:inline-block;padding:2px 9px;border-radius:9px;font-size:10px;font-weight:700;margin-left:6px}",
    ".pill-ok{background:#0a2a1a;color:#00cc66}",
    ".pill-no{background:#2a0a0a;color:#ff4444}",
    ".pill-opt{background:#1a1a2e;color:#8888cc}",
    ".hist-item{background:#0d0d20;border-left:3px solid #00d4ff;border-radius:6px;padding:10px 14px;margin-bottom:8px}",
    ".stButton button{background:linear-gradient(135deg,#003a5a,#005a8a)!important;color:white!important;border:none!important;border-radius:8px!important;font-weight:600!important}",
    ".stDownloadButton button{background:linear-gradient(135deg,#0a5a2a,#00803a)!important;color:white!important;border:none!important;border-radius:8px!important;font-weight:600!important}",
]
CSS = "<style>" + " ".join(_css_parts) + "</style>"


def logo_svg(size=32):
    return (
        f"<svg width='{size}' height='{size}' viewBox='0 0 100 100' xmlns='http://www.w3.org/2000/svg'>"
        "<polygon points='50,4 91,27 91,73 50,96 9,73 9,27' fill='none' stroke='#00d4ff' stroke-width='6'/>"
        "<circle cx='36' cy='44' r='7' fill='#00d4ff'/>"
        "<circle cx='64' cy='44' r='7' fill='#00d4ff'/>"
        "<rect x='34' y='64' width='32' height='6' rx='3' fill='#00d4ff'/>"
        "</svg>"
    )


# --- Session state ---
for k, v in [("page", "portfolio"), ("current_project_id", None),
             ("editor_name", ""), ("editor_email", "")]:
    if k not in st.session_state:
        st.session_state[k] = v


# ----------------- shared UI -----------------
def topbar(subtitle=""):
    extra = (
        f"<div style='font-size:12px;color:#888'>{subtitle}</div>" if subtitle else
        "<div style='font-size:12px;color:#888'>Generador de documentación técnica</div>"
    )
    st.markdown(
        "<div style='display:flex;align-items:center;justify-content:space-between;"
        "padding:6px 0 18px;border-bottom:1px solid #1e1e3a;margin-bottom:22px;'>"
        "<div style='display:flex;align-items:center;gap:12px;'>"
        f"{logo_svg(38)}"
        "<div><div style='font-size:21px;font-weight:700;color:#00d4ff;letter-spacing:1px'>DocAgent O&amp;M</div>"
        "<div style='font-size:11px;color:#556'>Robot.com · Operations &amp; Maintenance</div></div></div>"
        f"<div style='text-align:right'>{extra}</div>"
        "</div>",
        unsafe_allow_html=True,
    )


def uploader_sidebar():
    """Capture name + email of whoever edits documentation."""
    with st.sidebar:
        st.markdown(f"<div style='text-align:center;margin-bottom:6px'>{logo_svg(40)}</div>", unsafe_allow_html=True)
        st.markdown(
            "<div style='text-align:center;font-weight:700;color:#00d4ff;letter-spacing:1px;margin-bottom:18px'>ROBOT.COM</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<div style='font-size:10px;color:#666;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px'>"
            "Responsable de la documentación</div>",
            unsafe_allow_html=True,
        )
        st.session_state.editor_name = st.text_input(
            "Nombre", value=st.session_state.editor_name, placeholder="Tu nombre", key="sb_name"
        )
        st.session_state.editor_email = st.text_input(
            "Correo", value=st.session_state.editor_email, placeholder="tu@correo.com", key="sb_email"
        )
        st.caption("Requerido para guardar o modificar documentación.")


def editor_ok() -> bool:
    return bool(st.session_state.editor_name.strip() and "@" in st.session_state.editor_email)


def doc_has_content(doc) -> bool:
    if isinstance(doc, list):
        return len(doc) > 0
    return bool(doc.get("link") or doc.get("file_name") or doc.get("description"))


def project_completeness(project) -> dict:
    from templates.manual_template import DOCUMENT_CATEGORIES
    total = len(DOCUMENT_CATEGORIES)
    present = sum(1 for c in DOCUMENT_CATEGORIES if doc_has_content(project["documents"].get(c["id"], {})))
    required = [c for c in DOCUMENT_CATEGORIES if c.get("naming_required")]
    missing_required = [c for c in required if not doc_has_content(project["documents"].get(c["id"], {}))]
    return {
        "pct": round(present / total * 100) if total else 0,
        "present": present,
        "total": total,
        "missing_required": missing_required,
    }


# ----------------- pages -----------------
def page_portfolio():
    from agent import storage
    st.markdown(CSS, unsafe_allow_html=True)
    topbar("Mis proyectos")
    projects = storage.load_projects()

    active = len(projects)
    ready = 0
    crit = 0
    for p in projects.values():
        comp = project_completeness(p)
        if comp["pct"] >= 80:
            ready += 1
        crit += len(comp["missing_required"])

    st.markdown(
        f"<div class='stat-row'>"
        f"<div class='stat-card'><div class='s-val blue'>{active}</div><div class='s-lbl'>Proyectos</div></div>"
        f"<div class='stat-card'><div class='s-val green'>{ready}</div><div class='s-lbl'>Listos</div></div>"
        f"<div class='stat-card'><div class='s-val red'>{crit}</div><div class='s-lbl'>Docs críticos faltantes</div></div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    ca, cb = st.columns([6, 1])
    with ca:
        st.markdown("### Productos")
    with cb:
        if st.button("+ Nuevo"):
            st.session_state.page = "new_project"
            st.rerun()

    if not projects:
        st.markdown(
            "<div style='text-align:center;padding:60px;color:#444'>"
            "<div style='font-size:40px'>📂</div>"
            "<div style='font-size:14px;color:#666;margin-top:10px'>No hay proyectos todavía</div>"
            "</div>",
            unsafe_allow_html=True,
        )
        return

    for pid, p in sorted(projects.items(), key=lambda kv: kv[1].get("updated_at", ""), reverse=True):
        comp = project_completeness(p)
        pct = comp["pct"]
        meta = p["metadata"]
        color = "#00cc66" if pct >= 80 else ("#ffaa00" if pct >= 50 else "#ff4444")
        tag_style = "background:#0a2a1a;color:#00cc66" if pct >= 80 else "background:#2a1a0a;color:#ffaa00"
        tag_txt = "Listo" if pct >= 80 else "En progreso"
        st.markdown(
            f"<div class='product-card'>"
            f"<div style='font-size:26px;width:44px;text-align:center'>🤖</div>"
            f"<div style='flex:1'>"
            f"<div><span style='font-size:14px;font-weight:700;color:#e0e0f0'>{meta['product_name']}</span>"
            f"<span class='pill' style='{tag_style}'>{tag_txt}</span></div>"
            f"<div style='font-size:11px;color:#555;margin-top:2px'>{meta.get('model_version') or '—'} · {meta.get('robot_type','')} · {meta.get('doc_version','')}</div>"
            f"<div style='font-size:11px;color:#666;margin-top:4px'>{comp['present']}/{comp['total']} categorías · {len(comp['missing_required'])} críticas faltantes</div>"
            f"<div class='progress-bar'><div class='progress-fill' style='width:{pct}%;background:{color}'></div></div>"
            f"</div>"
            f"<div style='font-size:15px;font-weight:700;color:{color}'>{pct}%</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
        c1, c2, _ = st.columns([1, 1, 5])
        with c1:
            if st.button("Abrir", key=f"open_{pid}"):
                st.session_state.current_project_id = pid
                st.session_state.page = "project"
                st.rerun()
        with c2:
            if st.button("Eliminar", key=f"del_{pid}"):
                storage.delete_project(pid)
                st.rerun()


def page_new_project():
    from agent import storage
    from templates.manual_template import ROBOT_TYPES
    st.markdown(CSS, unsafe_allow_html=True)
    topbar("Nuevo proyecto")
    st.markdown("### + Nuevo proyecto")

    if not editor_ok():
        st.warning("Antes de crear un proyecto, ingresa tu nombre y correo en la barra lateral.")

    with st.form("new_proj"):
        name = st.text_input("Product Name", placeholder="e.g. KiwiBot K5")
        c1, c2 = st.columns(2)
        with c1:
            model = st.text_input("Model / Version", placeholder="e.g. K5.2, rev. 2026-03")
            rtype = st.selectbox("Robot Type", ROBOT_TYPES)
        with c2:
            dversion = st.text_input("Document Version", value="v0.1")
            issue = st.date_input("Issue Date", value=datetime.date.today())
        submitted = st.form_submit_button("Crear proyecto →")

    if submitted:
        if not name.strip():
            st.error("El nombre del producto es obligatorio.")
            return
        if not editor_ok():
            st.error("Ingresa tu nombre y correo en la barra lateral para crear el proyecto.")
            return
        proj = storage.new_project(name, rtype)
        if storage.get_project(proj["id"]):
            st.error("Ya existe un proyecto con ese nombre.")
            return
        proj["metadata"]["model_version"] = model.strip()
        proj["metadata"]["doc_version"] = dversion.strip() or "v0.1"
        proj["metadata"]["issue_date"] = issue.isoformat()
        storage.add_history(proj, st.session_state.editor_name, st.session_state.editor_email, "Creó el proyecto")
        storage.save_project(proj)
        st.session_state.current_project_id = proj["id"]
        st.session_state.page = "project"
        st.rerun()

    if st.button("← Volver"):
        st.session_state.page = "portfolio"
        st.rerun()


def tab_info(project):
    from agent import storage
    from templates.manual_template import ROBOT_TYPES
    meta = project["metadata"]
    st.markdown("#### Información del proyecto")
    c1, c2 = st.columns(2)
    with c1:
        pname = st.text_input("Product Name", value=meta.get("product_name", ""), key="m_name")
        model = st.text_input("Model / Version", value=meta.get("model_version", ""), key="m_model")
        rtype = st.selectbox("Robot Type", ROBOT_TYPES,
                             index=ROBOT_TYPES.index(meta["robot_type"]) if meta.get("robot_type") in ROBOT_TYPES else 0,
                             key="m_rtype")
    with c2:
        dversion = st.text_input("Document Version", value=meta.get("doc_version", "v0.1"), key="m_ver")
        try:
            issue_val = datetime.date.fromisoformat(meta.get("issue_date", datetime.date.today().isoformat()))
        except ValueError:
            issue_val = datetime.date.today()
        issue = st.date_input("Issue Date", value=issue_val, key="m_issue")

    st.markdown("##### Imagen del producto")
    if project.get("product_image"):
        img = storage.read_uploaded_file(project["product_image"])
        if img:
            st.image(img, width=240)
    img_up = st.file_uploader("Subir imagen", type=["jpg", "jpeg", "png", "webp"], key="img_up")

    st.markdown("##### Descripción del producto o servicio")
    desc = st.text_area("Descripción", value=project.get("description", ""), height=120,
                        label_visibility="collapsed", key="m_desc")

    if st.button("💾 Guardar información", key="save_info"):
        if not editor_ok():
            st.error("Ingresa tu nombre y correo en la barra lateral para guardar.")
            return
        meta["product_name"] = pname.strip()
        meta["model_version"] = model.strip()
        meta["robot_type"] = rtype
        meta["doc_version"] = dversion.strip()
        meta["issue_date"] = issue.isoformat()
        project["description"] = desc.strip()
        if img_up is not None:
            path = storage.save_uploaded_file(project["id"], "product_image", img_up.name, img_up.read())
            project["product_image"] = path
        storage.add_history(project, st.session_state.editor_name, st.session_state.editor_email,
                            "Actualizó la información del proyecto")
        storage.save_project(project)
        st.success("Información guardada.")
        st.rerun()


def tab_documents(project):
    from agent import storage
    from templates.manual_template import DOCUMENT_CATEGORIES, validate_doc_name
    pname = project["metadata"]["product_name"]
    st.markdown("#### Documentos del proyecto")
    st.caption("Cada documento puede ser un link y/o un archivo. Algunos requieren un formato de nombre específico.")

    pending = {}  # category_id -> staged changes

    for cat in DOCUMENT_CATEGORIES:
        cid = cat["id"]
        doc = project["documents"].get(cid, {} if not cat.get("multiple") else [])
        present = doc_has_content(doc)
        req_pill = ("<span class='pill pill-ok'>OK</span>" if present
                    else ("<span class='pill pill-no'>Falta</span>" if cat.get("naming_required")
                          else "<span class='pill pill-opt'>Opcional</span>"))
        naming = f" · formato: «{cat['naming_pattern'].format(project=pname)}»" if cat.get("naming_pattern") else ""
        st.markdown(
            f"<div class='doc-row'><div class='doc-title'>{cat['title']}{req_pill}</div>"
            f"<div class='doc-hint'>{cat['hint']}{naming}</div></div>",
            unsafe_allow_html=True,
        )

        if cat.get("multiple"):
            for i, item in enumerate(doc):
                st.markdown(f"- **{item.get('label') or 'Documento'}** — "
                            f"{item.get('link') or item.get('file_name') or '—'}")
            with st.expander("➕ Agregar documentación adicional"):
                label = st.text_input("Etiqueta", key=f"{cid}_label", placeholder="e.g. Certificación CE")
                link = st.text_input("Link", key=f"{cid}_link", placeholder="https://...")
                up = st.file_uploader("Archivo", key=f"{cid}_file",
                                      type=["pdf", "xlsx", "xls", "jpg", "jpeg", "png", "txt", "csv", "docx"])
                pending[cid] = {"label": label, "link": link, "file": up, "_mode": "append"}
        else:
            c1, c2 = st.columns([1, 1])
            with c1:
                link = st.text_input("Link", value=doc.get("link", ""), key=f"{cid}_link",
                                     placeholder="https://drive.google.com/...")
            with c2:
                up = st.file_uploader("Archivo", key=f"{cid}_file",
                                      type=["pdf", "xlsx", "xls", "jpg", "jpeg", "png", "txt", "csv", "docx"])
            if cid == "funcionamiento":
                descr = st.text_area("Descripción", value=doc.get("description", ""),
                                    key=f"{cid}_desc", height=80)
            else:
                descr = doc.get("description", "")

            # live naming validation
            if up is not None:
                res = validate_doc_name(cid, up.name, pname)
                if not res["ok"]:
                    st.warning(f"⚠ {res['alert']}")
                elif res["expected"]:
                    st.success(f"✓ Nombre correcto ({up.name})")
            current = doc.get("file_name")
            if current and up is None:
                st.caption(f"📄 Archivo actual: {current}")
            pending[cid] = {"link": link, "file": up, "description": descr, "_mode": "single"}

    st.markdown("---")
    if st.button("💾 Guardar documentos", key="save_docs"):
        if not editor_ok():
            st.error("Ingresa tu nombre y correo en la barra lateral para guardar.")
            return
        changes = []
        for cid, staged in pending.items():
            cat = next(c for c in DOCUMENT_CATEGORIES if c["id"] == cid)
            if staged["_mode"] == "append":
                if not (staged["label"] or staged["link"] or staged["file"]):
                    continue
                entry = {"label": staged["label"].strip(), "link": staged["link"].strip(),
                         "file_name": "", "file_path": ""}
                if staged["file"] is not None:
                    entry["file_name"] = staged["file"].name
                    entry["file_path"] = storage.save_uploaded_file(project["id"], cid, staged["file"].name, staged["file"].read())
                project["documents"][cid].append(entry)
                changes.append(cat["title"])
            else:
                doc = project["documents"][cid]
                before = (doc.get("link", ""), doc.get("file_name", ""), doc.get("description", ""))
                doc["link"] = staged["link"].strip()
                doc["description"] = staged.get("description", "").strip()
                if staged["file"] is not None:
                    res = validate_doc_name(cid, staged["file"].name, pname)
                    doc["file_name"] = staged["file"].name
                    doc["file_path"] = storage.save_uploaded_file(project["id"], cid, staged["file"].name, staged["file"].read())
                    doc["naming_ok"] = res["ok"]
                after = (doc.get("link", ""), doc.get("file_name", ""), doc.get("description", ""))
                if before != after:
                    changes.append(cat["title"])
        if changes:
            summary = "Actualizó documentos: " + ", ".join(sorted(set(changes)))
            storage.add_history(project, st.session_state.editor_name, st.session_state.editor_email, summary)
            storage.save_project(project)
            st.success(summary)
            st.rerun()
        else:
            st.info("No hubo cambios para guardar.")


def tab_ai(project):
    from agent import storage
    from templates.manual_template import MANUAL_SECTIONS

    st.markdown("#### Extracción con IA")
    st.caption("La IA lee los archivos subidos, extrae la información del manual y asocia el link de cada documento.")

    # Which categories have an actual uploaded file to read
    readable = []
    for cid, doc in project["documents"].items():
        items = doc if isinstance(doc, list) else [doc]
        for it in items:
            if it.get("file_path"):
                readable.append((cid, it))
    st.markdown(f"Archivos disponibles para análisis: **{len(readable)}**")
    for cid, it in readable:
        st.markdown(f"- 📄 {it['file_name']}  ·  _{cid}_")

    if not readable:
        st.info("Sube al menos un archivo en la pestaña Documentos para poder extraer información.")
        return

    if st.button("🤖 Procesar y extraer información", key="run_ai"):
        from agent.ingestor import extract_text, chunk_text, detect_file_type
        from agent.embedder import embed_chunks, reset_collection
        from agent.generator import generate_full_manual, compute_stats
        prog = st.progress(0.0)
        status = st.empty()
        reset_collection(project["id"])  # clean slate so re-runs don't keep stale chunks
        total_chunks = 0
        for idx, (cid, it) in enumerate(readable):
            status.markdown(f"<div style='color:#00d4ff;font-size:12px'>Procesando: {it['file_name']}...</div>", unsafe_allow_html=True)
            data = storage.read_uploaded_file(it["file_path"])
            if not data:
                continue
            ftype = detect_file_type(it["file_name"])
            text = extract_text(data, it["file_name"])
            chunks = chunk_text(text)
            n = embed_chunks(project["id"], it["file_name"], ftype, chunks)
            total_chunks += n
            prog.progress(min(0.5 * (idx + 1) / len(readable), 0.5))

        status.markdown(f"<div style='color:#00cc66;font-size:12px'>{total_chunks} fragmentos. Generando con Gemini...</div>", unsafe_allow_html=True)

        def gp(p, msg=""):
            prog.progress(0.5 + p * 0.5)
            if msg:
                status.markdown(f"<div style='color:#00d4ff;font-size:12px'>{msg}</div>", unsafe_allow_html=True)

        try:
            manual = generate_full_manual(project["id"], gp, documents=project["documents"])
            stats = compute_stats(manual)
            project["manual_data"] = manual
            project["stats"] = stats
            storage.add_history(project, st.session_state.editor_name or "IA",
                                st.session_state.editor_email or "ai@robot.com",
                                f"Ejecutó extracción con IA ({stats['completeness_pct']}% completitud)")
            storage.save_project(project)
            prog.progress(1.0)
            status.markdown(f"<div style='color:#00cc66;font-size:12px'>Completitud: {stats['completeness_pct']}%</div>", unsafe_allow_html=True)
            st.rerun()
        except Exception as e:
            st.error(f"Error al generar: {e}")

    # Show extracted data review
    manual = project.get("manual_data", {})
    stats = project.get("stats", {})
    if manual:
        pct = stats.get("completeness_pct", 0)
        pc = "green" if pct >= 80 else ("yellow" if pct >= 50 else "red")
        st.markdown(
            f"<div class='stat-row'>"
            f"<div class='stat-card'><div class='s-val {pc}'>{pct}%</div><div class='s-lbl'>Completitud</div></div>"
            f"<div class='stat-card'><div class='s-val red'>{stats.get('missing_count',0)}</div><div class='s-lbl'>Faltantes</div></div>"
            f"<div class='stat-card'><div class='s-val yellow'>{stats.get('verify_count',0)}</div><div class='s-lbl'>Por verificar</div></div>"
            f"<div class='stat-card'><div class='s-val blue'>{stats.get('filled_fields',0)}</div><div class='s-lbl'>Extraídos</div></div>"
            f"</div>",
            unsafe_allow_html=True,
        )
        titles = [f"{s['icon']} {s['title']}" for s in MANUAL_SECTIONS]
        si = st.selectbox("Sección", range(len(titles)), format_func=lambda i: titles[i], key="ai_sec")
        section = MANUAL_SECTIONS[si]
        sec_d = manual.get(section["id"], {})
        for sub in section.get("subsections", []):
            st.markdown(f"**{sub['title']}**")
            for field in sub["fields"]:
                fd = sec_d.get(field["name"], {})
                value = fd.get("value", "")
                link = fd.get("source_link", "")
                src = fd.get("source", "")
                c1, c2 = st.columns([3, 5])
                with c1:
                    st.markdown(f"<div style='font-size:12px;padding:6px 0;color:#c0c0e0'>{field['label']}</div>", unsafe_allow_html=True)
                with c2:
                    nv = st.text_input("v", value=value, key=f"ai_{section['id']}_{field['name']}",
                                       label_visibility="collapsed", placeholder="—")
                    if nv != value:
                        manual.setdefault(section["id"], {}).setdefault(field["name"], {})
                        manual[section["id"]][field["name"]]["value"] = nv
                        manual[section["id"]][field["name"]]["status"] = "confirmed"
                    if src:
                        srctxt = f"🔗 {src}" + (f" — {link}" if link else "")
                        st.caption(srctxt)
        if st.button("💾 Guardar cambios de revisión", key="save_review"):
            from agent.generator import compute_stats as _cs
            project["manual_data"] = manual
            project["stats"] = _cs(manual)
            storage.save_project(project)
            st.success("Revisión guardada.")
            st.rerun()


def tab_verify_export(project):
    from agent import storage
    from templates.manual_template import DOCUMENT_CATEGORIES
    from pdf_export.exporter import render_pdf
    st.markdown("#### Verificar y exportar")

    comp = project_completeness(project)
    st.markdown(
        f"<div class='stat-row'>"
        f"<div class='stat-card'><div class='s-val blue'>{comp['pct']}%</div><div class='s-lbl'>Documentación</div></div>"
        f"<div class='stat-card'><div class='s-val green'>{comp['present']}/{comp['total']}</div><div class='s-lbl'>Categorías</div></div>"
        f"<div class='stat-card'><div class='s-val red'>{len(comp['missing_required'])}</div><div class='s-lbl'>Críticas faltantes</div></div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    st.markdown("##### Estado de la documentación")
    for cat in DOCUMENT_CATEGORIES:
        doc = project["documents"].get(cat["id"], {})
        present = doc_has_content(doc)
        if present:
            icon, color = "✓", "#00cc66"
        elif cat.get("naming_required"):
            icon, color = "✗", "#ff4444"
        else:
            icon, color = "○", "#888"
        st.markdown(
            f"<div style='display:flex;justify-content:space-between;padding:6px 12px;background:#0d0d20;"
            f"border-radius:6px;margin-bottom:5px'>"
            f"<span style='color:#c0c0e0;font-size:13px'>{cat['title']}</span>"
            f"<span style='color:{color};font-weight:700'>{icon}</span></div>",
            unsafe_allow_html=True,
        )

    if comp["missing_required"]:
        names = ", ".join(c["title"] for c in comp["missing_required"])
        st.warning(f"Falta documentación crítica: {names}")

    st.markdown("---")
    verified = st.checkbox("He verificado que la información es correcta", key="verify_chk")
    if st.button("📤 Generar PDF", key="gen_pdf", disabled=not verified):
        try:
            img_bytes = storage.read_uploaded_file(project["product_image"]) if project.get("product_image") else None
            pdf = render_pdf(project, img_bytes)
            fname = project["metadata"]["product_name"].replace(" ", "_") or "proyecto"
            st.download_button("⬇ Descargar PDF", data=pdf, file_name=f"{fname}_documentacion.pdf",
                               mime="application/pdf")
            storage.add_history(project, st.session_state.editor_name or "—",
                                st.session_state.editor_email or "—", "Generó el PDF final")
            storage.save_project(project)
            st.success("PDF generado.")
        except Exception as e:
            st.error(f"Error al generar el PDF: {e}")


def tab_history(project):
    st.markdown("#### Historial de modificaciones")
    history = project.get("history", [])
    if not history:
        st.info("Sin modificaciones registradas todavía.")
        return
    for h in reversed(history):
        when = h.get("date", "").replace("T", " ")
        st.markdown(
            f"<div class='hist-item'>"
            f"<div style='font-size:13px;color:#e0e0f0;font-weight:600'>{h.get('summary','')}</div>"
            f"<div style='font-size:11px;color:#777;margin-top:3px'>"
            f"{h.get('name','?')} · {h.get('email','')} · {when}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )


def page_project():
    from agent import storage
    st.markdown(CSS, unsafe_allow_html=True)
    pid = st.session_state.current_project_id
    project = storage.get_project(pid)
    if not project:
        st.session_state.page = "portfolio"
        st.rerun()
        return

    meta = project["metadata"]
    topbar(f"Proyecto: {meta['product_name']}")
    if st.button("← Portafolio"):
        st.session_state.page = "portfolio"
        st.rerun()

    t1, t2, t3, t4, t5 = st.tabs(
        ["📋 Información", "📎 Documentos", "🤖 Extracción IA", "✅ Verificar y exportar", "🕓 Historial"]
    )
    with t1:
        tab_info(project)
    with t2:
        tab_documents(project)
    with t3:
        tab_ai(project)
    with t4:
        tab_verify_export(project)
    with t5:
        tab_history(project)


def main():
    uploader_sidebar()
    p = st.session_state.page
    if p == "portfolio":
        page_portfolio()
    elif p == "new_project":
        page_new_project()
    elif p == "project":
        if st.session_state.current_project_id:
            page_project()
        else:
            st.session_state.page = "portfolio"
            st.rerun()


if __name__ == "__main__":
    main()
