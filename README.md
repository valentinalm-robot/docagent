# DocAgent O&M — Robot.com

Agente de documentación técnica para operaciones y mantenimiento.

## Stack (100% gratuito)
- **UI**: Streamlit  
- **LLM**: Gemini (`gemini-flash-lite-latest`, Google AI)  
- **Embeddings**: sentence-transformers `all-MiniLM-L6-v2` (local)  
- **Vector DB**: ChromaDB (local)  
- **Auth**: Firebase (email + contraseña)  
- **PDF**: xhtml2pdf + Jinja2  

---

## Setup local

```bash
git clone <repo> && cd docagent
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
cp .env.example .env   # Llena los valores
streamlit run app.py
```

Para desarrollo sin login: `SKIP_AUTH=true` en `.env`

---

## Deploy Streamlit Cloud

1. Sube a GitHub (excluye `.env` y `secrets.toml`)
2. share.streamlit.io → New app → selecciona `app.py`
3. Settings → Secrets → pega los valores de `.streamlit/secrets.toml`

---

## Formato de archivos

`[PRODUCTO]_[TIPO]_[version].[ext]`

| Tipo | Keywords |
|------|----------|
| datasheet | datasheet, specs, ficha |
| bom | bom, bill_of_materials |
| assembly | assembly, assembly_sequence |
| electronic_diagram | electronic_diagram, schematic |
| safety | safety, seguridad |
| calibration | calibration, flash |
| manual | manual, guide |
| off_shelf | off_shelf, vendor_manual |

**Ejemplos:** `R-Top_datasheet_v1.pdf`, `R-Top_BOM_v1.xlsx`, `R-Top_electronic_diagram_v1.jpg`

---

## Estructura

```
docagent/
├── app.py                     # Streamlit UI + login
├── agent/
│   ├── ingestor.py            # Extrae texto de PDF/xlsx/img (con OCR Gemini)
│   ├── embedder.py            # sentence-transformers + ChromaDB
│   ├── generator.py           # Gemini → genera manual
│   └── storage.py             # Proyectos, archivos subidos, historial
├── pdf_export/exporter.py     # HTML → PDF (xhtml2pdf)
├── templates/manual_template.py  # 8 secciones del manual
├── assets/                    # Fuentes Yellix + logo
├── static/auth.html           # Popup de OAuth (no usado aún)
├── .streamlit/
│   ├── config.toml            # Tema oscuro
│   └── secrets.toml           # Credenciales (NO subir a git)
├── requirements.txt
└── .env.example
```
