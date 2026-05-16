import os, time, json
import streamlit as st
from dotenv import load_dotenv
load_dotenv()

for k in ["GEMINI_API_KEY","FIREBASE_API_KEY","FIREBASE_AUTH_DOMAIN",
          "FIREBASE_PROJECT_ID","FIREBASE_STORAGE_BUCKET",
          "FIREBASE_MESSAGING_SENDER_ID","FIREBASE_APP_ID","SKIP_AUTH"]:
    try:
        if k in st.secrets: os.environ[k] = st.secrets[k]
    except Exception:
        pass

st.set_page_config(page_title="DocAgent O&M", page_icon="X", layout="wide")

# --- CSS (written as separate variable to avoid Python decimal literal issues) ---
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
    ".stepper{display:flex;align-items:center;margin-bottom:22px}",
    ".step{display:flex;align-items:center;gap:7px;font-size:12px;color:#555;padding:5px 14px;border-radius:16px}",
    ".step.active{color:#00d4ff;background:rgba(0,212,255,0.08);font-weight:600}",
    ".step.done{color:#00cc66}",
    ".step-dot{width:20px;height:20px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:9px;font-weight:700;border:2px solid currentColor}",
    ".product-card{background:#12122a;border:1px solid #1e1e3a;border-radius:10px;padding:16px 20px;margin-bottom:10px;display:flex;align-items:center;gap:14px}",
    ".progress-bar{height:4px;background:#1e1e3a;border-radius:2px;margin-top:6px;overflow:hidden}",
    ".progress-fill{height:100%;border-radius:2px}",
    ".gap-item{display:flex;align-items:flex-start;padding:10px 14px;background:#0d0d20;border:1px solid #2a1a1a;border-radius:8px;margin-bottom:8px;gap:12px}",
    ".gap-item.warn{border-color:#2a2a0a}",
    ".file-badge{display:inline-flex;align-items:center;gap:5px;background:#12122a;border:1px solid #2a2a5a;border-radius:6px;padding:3px 9px;font-size:11px;color:#8888cc;margin:3px}",
    ".stButton button{background:linear-gradient(135deg,#003a5a,#005a8a)!important;color:white!important;border:none!important;border-radius:8px!important;font-weight:600!important}",
]
CSS = "<style>" + " ".join(_css_parts) + "</style>"

# --- Session state ---
for k, v in [("authenticated", False), ("user_email", ""), ("page", "portfolio"),
             ("current_product", None), ("products", {}), ("step", 0)]:
    if k not in st.session_state:
        st.session_state[k] = v


def check_auth():
    if os.environ.get("SKIP_AUTH", "").lower() == "true":
        st.session_state.authenticated = True
        st.session_state.user_email = "dev@robot.com"
        return True
    if st.session_state.authenticated:
        return True
    params = st.query_params
    if "auth_email" in params:
        email = params["auth_email"]
        if email.endswith("@robot.com"):
            st.session_state.authenticated = True
            st.session_state.user_email = email
            st.query_params.clear()
            st.rerun()

    st.markdown('<style>.stApp{background:linear-gradient(135deg,#0a0a1a,#1a1a3e)!important}</style>', unsafe_allow_html=True)
    _, col, _ = st.columns([1, 1.1, 1])
    with col:
        st.markdown("<div style='height:60px'></div>", unsafe_allow_html=True)
        cfg = {
            "apiKey": os.environ.get("FIREBASE_API_KEY", ""),
            "authDomain": os.environ.get("FIREBASE_AUTH_DOMAIN", ""),
            "projectId": os.environ.get("FIREBASE_PROJECT_ID", ""),
            "storageBucket": os.environ.get("FIREBASE_STORAGE_BUCKET", ""),
            "messagingSenderId": os.environ.get("FIREBASE_MESSAGING_SENDER_ID", ""),
            "appId": os.environ.get("FIREBASE_APP_ID", ""),
        }
        html = (
            "<div style='text-align:center;padding:40px 32px;background:rgba(255,255,255,0.04);"
            "border:1px solid rgba(255,255,255,0.1);border-radius:16px;'>"
            "<div style='font-size:26px;font-weight:700;color:#00d4ff;letter-spacing:2px;margin-bottom:6px;'>&#x2B22; ROBOT.COM</div>"
            "<div style='font-size:18px;font-weight:600;color:white;margin-bottom:4px;'>DocAgent O&amp;M</div>"
            "<div style='font-size:12px;color:#888;margin-bottom:28px;'>Technical Documentation Generator</div>"
            "<button id='gBtn' style='display:flex;align-items:center;justify-content:center;gap:10px;"
            "background:white;color:#1a1a2e;border:none;border-radius:8px;padding:11px 22px;"
            "font-size:14px;font-weight:600;cursor:pointer;width:100%;margin-bottom:10px;'>"
            "<img src='https://www.gstatic.com/firebasejs/ui/2.0.0/images/auth/google.svg' width='18'/>"
            "Sign in with Google</button>"
            "<div id='err' style='color:#ff6666;font-size:11px;margin-top:6px;'></div>"
            "<div style='color:#555;font-size:10px;margin-top:10px;'>&#x1F512; Restricted to @robot.com</div>"
            "</div>"
            "<script type='module'>"
            "import {initializeApp} from 'https://www.gstatic.com/firebasejs/10.12.0/firebase-app.js';"
            "import {getAuth,signInWithPopup,GoogleAuthProvider} from 'https://www.gstatic.com/firebasejs/10.12.0/firebase-auth.js';"
            f"const app=initializeApp({json.dumps(cfg)});"
            "const auth=getAuth(app);const prov=new GoogleAuthProvider();"
            "prov.setCustomParameters({hd:'robot.com'});"
            "document.getElementById('gBtn').onclick=()=>{"
            "signInWithPopup(auth,prov).then(r=>{"
            "const email=r.user.email;"
            "if(!email.endsWith('@robot.com')){document.getElementById('err').innerText='@robot.com only';return;}"
            "const url=new URL(window.location);"
            "url.searchParams.set('auth_email',email);"
            "window.parent.location.href=url.toString();"
            "}).catch(e=>{document.getElementById('err').innerText=e.message;});"
            "};"
            "</script>"
        )
        st.components.v1.html(html, height=300)
    return False


def topbar():
    prod = st.session_state.current_product or ""
    proj = f"Proyecto: <strong style='color:#00d4ff'>{prod}</strong>" if prod else "Mis proyectos"
    init = (st.session_state.user_email[0].upper() if st.session_state.user_email else "?")
    st.markdown(
        f"<div style='display:flex;align-items:center;justify-content:space-between;"
        f"padding:10px 0 18px;border-bottom:1px solid #1e1e3a;margin-bottom:20px;'>"
        f"<div style='display:flex;align-items:center;gap:10px;'>"
        f"<span style='font-size:20px'>&#x2B22;</span>"
        f"<div><div style='font-size:20px;font-weight:700;color:#00d4ff;letter-spacing:1px'>DocAgent O&amp;M</div>"
        f"<div style='font-size:11px;color:#556'>Generador de documentaci&#xF3;n t&#xE9;cnica</div></div></div>"
        f"<div style='display:flex;align-items:center;gap:14px;'>"
        f"<div style='font-size:12px;color:#888'>{proj}</div>"
        f"<div style='width:32px;height:32px;border-radius:50%;background:#00d4ff;display:flex;align-items:center;"
        f"justify-content:center;font-size:12px;font-weight:700;color:#0a0a1a'>{init}</div>"
        f"</div></div>",
        unsafe_allow_html=True
    )


def stepper(cur):
    steps = [("1","Cargar fuentes"),("2","Revisar borrador"),("3","Completar vac&#xED;os"),("4","Exportar")]
    html = '<div class="stepper">'
    for i, (n, l) in enumerate(steps):
        cls = "done" if i < cur else ("active" if i == cur else "")
        ic = "&#x2713;" if i < cur else n
        html += f'<div class="step {cls}"><div class="step-dot">{ic}</div>{l}</div>'
        if i < len(steps)-1:
            html += '<span style="color:#333;padding:0 4px">&#x203A;</span>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


def page_portfolio():
    from templates.manual_template import MANUAL_SECTIONS
    st.markdown(CSS, unsafe_allow_html=True)
    topbar()
    prods = st.session_state.products
    active = len(prods)
    ready = sum(1 for p in prods.values() if p.get("stats", {}).get("completeness_pct", 0) >= 80)
    crit = sum(p.get("stats", {}).get("missing_count", 0) for p in prods.values())
    st.markdown(
        f"<div class='stat-row'>"
        f"<div class='stat-card'><div class='s-val blue'>{active}</div><div class='s-lbl'>Proyectos activos</div></div>"
        f"<div class='stat-card'><div class='s-val green'>{ready}</div><div class='s-lbl'>Listos para revisi&#xF3;n</div></div>"
        f"<div class='stat-card'><div class='s-val red'>{crit}</div><div class='s-lbl'>Vac&#xED;os cr&#xED;ticos</div></div>"
        f"</div>",
        unsafe_allow_html=True
    )
    ca, cb = st.columns([6, 1])
    with ca:
        st.markdown("### Productos")
    with cb:
        if st.button("+ Nuevo"):
            st.session_state.page = "new_project"
            st.rerun()
    if not prods:
        st.markdown(
            "<div style='text-align:center;padding:60px;color:#444'>"
            "<div style='font-size:40px'>&#x1F4C2;</div>"
            "<div style='font-size:14px;color:#666;margin-top:10px'>No hay proyectos todav&#xED;a</div>"
            "</div>",
            unsafe_allow_html=True
        )
        return
    n_sec = len(MANUAL_SECTIONS)
    for pname, pdata in prods.items():
        stats = pdata.get("stats", {})
        pct = stats.get("completeness_pct", 0)
        missing = stats.get("missing_count", 0)
        verify = stats.get("verify_count", 0)
        files = pdata.get("files", [])
        color = "#00cc66" if pct >= 80 else ("#ffaa00" if pct >= 50 else "#ff4444")
        tag_style = "background:#0a2a1a;color:#00cc66" if pct >= 80 else ("background:#2a0a0a;color:#ff4444" if missing > 10 else "background:#0a1a2a;color:#00aaff")
        tag_txt = "Listo" if pct >= 80 else ("Info insuficiente" if missing > 10 else "En progreso")
        st.markdown(
            f"<div class='product-card'>"
            f"<div style='font-size:26px;width:44px;text-align:center'>&#x1F916;</div>"
            f"<div style='flex:1'>"
            f"<div><span style='font-size:14px;font-weight:700;color:#e0e0f0'>{pname}</span>"
            f"<span style='display:inline-block;padding:2px 8px;border-radius:9px;font-size:10px;font-weight:700;margin-left:6px;{tag_style}'>{tag_txt}</span></div>"
            f"<div style='font-size:11px;color:#555;margin-top:2px'>{len(files)} fuentes &middot; {n_sec} secciones</div>"
            f"<div style='display:flex;gap:14px;margin-top:5px;font-size:11px;color:#666'>"
            f"<span>&#x274C; {missing} vac&#xED;os</span><span>&#x26A0; {verify} por verificar</span></div>"
            f"<div class='progress-bar'><div class='progress-fill' style='width:{pct}%;background:{color}'></div></div>"
            f"</div>"
            f"<div style='font-size:15px;font-weight:700;color:{color}'>{pct}%</div>"
            f"</div>",
            unsafe_allow_html=True
        )
        _, btn_col = st.columns([5, 1])
        with btn_col:
            if st.button("Abrir" if pct < 80 else "Revisar", key=f"o_{pname}"):
                st.session_state.current_product = pname
                st.session_state.page = "project"
                st.session_state.step = pdata.get("step", 0)
                st.rerun()


def page_new_project():
    st.markdown(CSS, unsafe_allow_html=True)
    topbar()
    st.markdown("### + Nuevo proyecto")
    with st.form("npf"):
        name = st.text_input("Nombre del producto", placeholder="e.g. R-Top Mobile, KiwiBot K5")
        rtype = st.selectbox("Tipo de robot", ["Delivery", "Humanoid", "Quadruped", "Inspection", "Other"])
        ok = st.form_submit_button("Crear ->")
    if ok and name.strip():
        pname = name.strip()
        if pname not in st.session_state.products:
            st.session_state.products[pname] = {"files": [], "manual_data": {}, "stats": {}, "step": 0, "robot_type": rtype}
        st.session_state.current_product = pname
        st.session_state.page = "project"
        st.session_state.step = 0
        st.rerun()
    if st.button("<- Volver"):
        st.session_state.page = "portfolio"
        st.rerun()


def page_project():
    from templates.manual_template import MANUAL_SECTIONS, FILE_TYPE_TO_SECTIONS
    from agent.ingestor import detect_file_type, extract_text, chunk_text
    from agent.embedder import embed_chunks
    from agent.generator import generate_full_manual, compute_stats
    from pdf_export.exporter import render_pdf

    st.markdown(CSS, unsafe_allow_html=True)
    product = st.session_state.current_product
    pdata = st.session_state.products.get(product, {})
    step = st.session_state.step
    topbar()
    stepper(step)

    with st.sidebar:
        st.markdown("<div style='font-size:10px;color:#555;text-transform:uppercase;letter-spacing:1px;margin-bottom:10px'>Secciones</div>", unsafe_allow_html=True)
        manual_data = pdata.get("manual_data", {})
        for sec in MANUAL_SECTIONS:
            all_f = [f for sub in sec.get("subsections", []) for f in sub["fields"]]
            sec_d = manual_data.get(sec["id"], {})
            if all_f and manual_data:
                filled = sum(1 for f in all_f if sec_d.get(f["name"], {}).get("value"))
                pct = int(filled / len(all_f) * 100)
                color = "#00cc66" if pct >= 80 else ("#ffaa00" if pct >= 40 else "#ff4444")
                pct_str = f"{pct}%"
            else:
                color = "#555"; pct_str = ""
            st.markdown(
                f"<div style='display:flex;justify-content:space-between;padding:7px 10px;"
                f"border-radius:7px;font-size:11px;margin-bottom:4px'>"
                f"<span style='flex:1;color:#c0c0e0'>{sec['icon']} {sec['title']}</span>"
                f"<span style='color:{color};font-weight:700'>{pct_str}</span></div>",
                unsafe_allow_html=True
            )
        st.markdown("<hr style='border-color:#1e1e3a;margin:12px 0'>", unsafe_allow_html=True)
        for f in pdata.get("files", []):
            st.markdown(f"<div class='file-badge'>&#x1F4C4; {f['name']}</div>", unsafe_allow_html=True)
        if st.button("<- Portafolio"):
            st.session_state.page = "portfolio"
            st.rerun()

    # ---- Step 0: Upload ----
    if step == 0:
        st.markdown(f"## &#x1F4C2; Cargar fuentes - {product}")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(
                "<div class='card'><div class='card-title'>Formato de nombre</div>"
                "<code style='color:#00d4ff'>[PRODUCTO]_[TIPO]_[version].[ext]</code></div>",
                unsafe_allow_html=True
            )
        with c2:
            st.markdown(
                "<div class='card'><div class='card-title'>Tipos reconocidos</div>"
                "<div style='font-size:11px;line-height:2;color:#888'>"
                "datasheet &middot; bom &middot; assembly &middot; electronic_diagram "
                "&middot; safety &middot; calibration &middot; manual &middot; off_shelf"
                "</div></div>",
                unsafe_allow_html=True
            )
        uploaded = st.file_uploader(
            "Sube los archivos del producto",
            type=["pdf", "xlsx", "xls", "jpg", "jpeg", "png", "txt", "csv"],
            accept_multiple_files=True
        )
        if uploaded:
            st.markdown("### Archivos detectados")
            for uf in uploaded:
                ftype = detect_file_type(uf.name)
                secs = FILE_TYPE_TO_SECTIONS.get(ftype, [])
                color = "#00cc66" if ftype != "unknown" else "#ffaa00"
                st.markdown(
                    f"<div style='display:flex;align-items:center;gap:10px;padding:9px 13px;"
                    f"background:#12122a;border:1px solid #1e1e3a;border-radius:8px;margin-bottom:7px'>"
                    f"<span>&#x1F4C4;</span>"
                    f"<div style='flex:1'><div style='font-size:12px;font-weight:600'>{uf.name}</div>"
                    f"<div style='font-size:10px;color:#555'>Tipo: <span style='color:{color}'>{ftype}</span>"
                    f" &middot; Secciones: {', '.join(secs[:3]) or 'desconocido'}</div></div>"
                    f"<div style='font-size:11px;color:#555'>{round(uf.size/1024,1)} KB</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )
            if st.button("Procesar y generar documentacion"):
                prog = st.progress(0)
                status_msg = st.empty()
                file_records = []
                total_chunks = 0
                for idx, uf in enumerate(uploaded):
                    status_msg.markdown(f"<div style='color:#00d4ff;font-size:12px'>Procesando: {uf.name}...</div>", unsafe_allow_html=True)
                    fb = uf.read()
                    ftype = detect_file_type(uf.name)
                    text = extract_text(fb, uf.name)
                    chunks = chunk_text(text)
                    def ep(p, i=idx): prog.progress(min(0.5 * (i + p) / len(uploaded), 0.5))
                    n = embed_chunks(product, uf.name, ftype, chunks, ep)
                    total_chunks += n
                    file_records.append({"name": uf.name, "type": ftype, "chunks": n})
                status_msg.markdown(f"<div style='color:#00cc66;font-size:12px'>{total_chunks} chunks. Generando con Gemini...</div>", unsafe_allow_html=True)
                prog.progress(0.5)
                def gp(p, msg=""):
                    prog.progress(0.5 + p * 0.5)
                    if msg:
                        status_msg.markdown(f"<div style='color:#00d4ff;font-size:12px'>{msg}</div>", unsafe_allow_html=True)
                manual_data = generate_full_manual(product, gp)
                stats = compute_stats(manual_data)
                st.session_state.products[product]["files"] = file_records
                st.session_state.products[product]["manual_data"] = manual_data
                st.session_state.products[product]["stats"] = stats
                st.session_state.products[product]["step"] = 1
                st.session_state.step = 1
                prog.progress(1.0)
                status_msg.markdown(f"<div style='color:#00cc66;font-size:12px'>Completitud: {stats['completeness_pct']}%</div>", unsafe_allow_html=True)
                time.sleep(1)
                st.rerun()

    # ---- Step 1: Review ----
    elif step == 1:
        manual_data = pdata.get("manual_data", {})
        stats = pdata.get("stats", {})
        st.markdown(f"## &#x1F4DD; Revisar borrador - {product}")
        pct = stats.get("completeness_pct", 0)
        pc = "green" if pct >= 80 else ("yellow" if pct >= 50 else "red")
        st.markdown(
            f"<div class='stat-row'>"
            f"<div class='stat-card'><div class='s-val {pc}'>{pct}%</div><div class='s-lbl'>Completitud global</div></div>"
            f"<div class='stat-card'><div class='s-val red'>{stats.get('missing_count',0)}</div><div class='s-lbl'>Campos faltantes</div></div>"
            f"<div class='stat-card'><div class='s-val yellow'>{stats.get('verify_count',0)}</div><div class='s-lbl'>Por verificar</div></div>"
            f"<div class='stat-card'><div class='s-val blue'>{stats.get('filled_fields',0)}</div><div class='s-lbl'>Extraidos</div></div>"
            f"</div>",
            unsafe_allow_html=True
        )
        sec_titles = [f"{s['icon']} {s['title']}" for s in MANUAL_SECTIONS]
        si = st.selectbox("Seccion", range(len(sec_titles)), format_func=lambda i: sec_titles[i])
        section = MANUAL_SECTIONS[si]
        sec_d = manual_data.get(section["id"], {})
        st.markdown(
            f"<div style='font-size:10px;color:#555;text-transform:uppercase;letter-spacing:1px'>"
            f"Seccion {si+1} de {len(MANUAL_SECTIONS)}</div>"
            f"<h3 style='margin-bottom:14px'>{section['title']}</h3>",
            unsafe_allow_html=True
        )
        for sub in section.get("subsections", []):
            st.markdown(f"**{sub['title']}**")
            for field in sub["fields"]:
                fd = sec_d.get(field["name"], {})
                fstatus = fd.get("status", "missing")
                value = fd.get("value", "")
                c1, c2, c3 = st.columns([3, 5, 2])
                with c1:
                    req = "[R]" if field["required"] else "[O]"
                    st.markdown(f"<div style='font-size:12px;padding:8px 0;color:#c0c0e0'>{req} <strong>{field['label']}</strong></div>", unsafe_allow_html=True)
                with c2:
                    nv = st.text_input("v", value=value, key=f"f_{section['id']}_{field['name']}", label_visibility="collapsed", placeholder="--")
                    if nv != value:
                        if section["id"] not in st.session_state.products[product]["manual_data"]:
                            st.session_state.products[product]["manual_data"][section["id"]] = {}
                        st.session_state.products[product]["manual_data"][section["id"]][field["name"]] = {"value": nv, "status": "confirmed", "source": "manual", "suggestion": ""}
                with c3:
                    sc = {"confirmed": "background:#0a2a1a;color:#00cc66", "low_confidence": "background:#2a1a0a;color:#ffaa00"}.get(fstatus, "background:#2a0a0a;color:#ff4444")
                    sl = {"confirmed": "OK", "low_confidence": "Verify"}.get(fstatus, "Missing")
                    st.markdown(f"<div style='{sc};padding:3px 8px;border-radius:6px;font-size:11px;display:inline-block'>{sl}</div>", unsafe_allow_html=True)
        _, bc, _ = st.columns([2, 2, 2])
        with bc:
            if st.button("Ver vacios ->"):
                st.session_state.step = 2
                st.session_state.products[product]["step"] = 2
                st.rerun()

    # ---- Step 2: Gaps ----
    elif step == 2:
        stats = pdata.get("stats", {})
        st.markdown(f"## &#x1F50D; Completar vacios - {product}")
        missing = stats.get("missing_critical", [])
        low_conf = stats.get("low_confidence", [])
        if missing:
            st.markdown(f"### Campos faltantes criticos ({len(missing)})")
            for g in missing:
                st.markdown(
                    f"<div class='gap-item'>"
                    f"<div style='flex:1'><div style='font-size:13px;font-weight:600;color:#e0e0f0'>{g['field']}</div>"
                    f"<div style='font-size:11px;color:#666'>{g['section']} &middot; {g.get('suggestion','Consultar equipo de diseno')}</div></div>"
                    f"<div style='background:#2a0a0a;color:#ff4444;padding:3px 9px;border-radius:9px;font-size:10px;font-weight:700;flex-shrink:0'>FALTA</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )
        else:
            st.success("No hay campos criticos faltantes")
        if low_conf:
            st.markdown(f"### Por verificar ({len(low_conf)})")
            for item in low_conf:
                st.markdown(
                    f"<div class='gap-item warn'>"
                    f"<div style='flex:1'><div style='font-size:13px;font-weight:600;color:#e0e0f0'>{item['field']}</div>"
                    f"<div style='font-size:11px;color:#666'>Encontrado: &quot;{item['value']}&quot; &middot; fuente: {item.get('source','desconocida')}</div></div>"
                    f"<div style='background:#2a1a0a;color:#ffaa00;padding:3px 9px;border-radius:9px;font-size:10px;font-weight:700;flex-shrink:0'>VERIFICAR</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )
        ca, cb = st.columns(2)
        with ca:
            if st.button("<- Revisar borrador"):
                st.session_state.step = 1
                st.rerun()
        with cb:
            if st.button("Exportar PDF ->"):
                st.session_state.step = 3
                st.session_state.products[product]["step"] = 3
                st.rerun()

    # ---- Step 3: Export ----
    elif step == 3:
        manual_data = pdata.get("manual_data", {})
        stats = pdata.get("stats", {})
        st.markdown(f"## &#x1F4E4; Exportar - {product}")
        pct = stats.get("completeness_pct", 0)
        color = "#00cc66" if pct >= 80 else ("#ffaa00" if pct >= 50 else "#ff4444")
        st.markdown(
            f"<div class='card' style='text-align:center'>"
            f"<div style='font-size:38px;font-weight:700;color:{color}'>{pct}%</div>"
            f"<div style='color:#666;font-size:12px;margin-top:4px'>Completitud del documento</div>"
            f"<div style='margin-top:10px;font-size:12px;color:#888'>"
            f"{stats.get('filled_fields',0)} campos &middot; {stats.get('missing_count',0)} faltantes &middot; {stats.get('verify_count',0)} por verificar"
            f"</div></div>",
            unsafe_allow_html=True
        )
        cover_meta = {"model_version": "v1.0", "robot_type": pdata.get("robot_type", "Delivery"), "doc_version": "v0.1", "doc_status": "Draft"}
        if st.button("Generar y descargar PDF"):
            with st.spinner("Generando PDF..."):
                try:
                    pdf = render_pdf(product, manual_data, stats, cover_meta)
                    st.download_button("Descargar Manual PDF", data=pdf, file_name=f"{product.replace(' ','_')}_manual.pdf", mime="application/pdf")
                    st.success("PDF generado exitosamente")
                except Exception as e:
                    st.error(f"Error: {e}")
        if st.button("<- Volver a vacios"):
            st.session_state.step = 2
            st.rerun()


def main():
    if not check_auth():
        return
    p = st.session_state.page
    if p == "portfolio":
        page_portfolio()
    elif p == "new_project":
        page_new_project()
    elif p == "project":
        if st.session_state.current_product:
            page_project()
        else:
            st.session_state.page = "portfolio"
            st.rerun()


if __name__ == "__main__":
    main()
