import io
import os
import base64
import datetime
from jinja2 import Environment
from templates.manual_template import MANUAL_SECTIONS, DOCUMENT_CATEGORIES

_ASSETS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
_fonts_registered = False


def _register_fonts():
    """Register Yellix TTFs with reportlab directly (avoids xhtml2pdf's
    temp-file font handling, which is broken on Windows)."""
    global _fonts_registered
    if _fonts_registered:
        return
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.fonts import addMapping

    faces = {
        "Yellix": "Yellix-Regular.ttf",
        "Yellix-Bold": "Yellix-SemiBold.ttf",
        "Yellix-Medium": "Yellix-Medium.ttf",
    }
    for name, fn in faces.items():
        path = os.path.join(_ASSETS, fn)
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont(name, path))
            except Exception:
                pass
    # bold/normal mapping so <strong> picks SemiBold
    addMapping("Yellix", 0, 0, "Yellix")
    addMapping("Yellix", 1, 0, "Yellix-Bold")
    addMapping("Yellix", 0, 1, "Yellix")
    addMapping("Yellix", 1, 1, "Yellix-Bold")
    # make xhtml2pdf aware of the font name (its context copies DEFAULT_FONT)
    try:
        from xhtml2pdf.default import DEFAULT_FONT
        DEFAULT_FONT["yellix"] = "Yellix"
        DEFAULT_FONT["yellixmedium"] = "Yellix-Medium"
    except Exception:
        pass
    _fonts_registered = True

# --- Robot.com brand tokens ---
BLACK = "#000000"
WHITE = "#ffffff"
YELLOW = "#fff65d"
GRAY_LIGHT = "#f8f6f3"
GRAY_MID = "#e8e7e5"
GRAY_DARK = "#cac9c6"
GRAY_TEXT = "#5c5b58"

HTML = """<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8">
<style>
@page {
  size: letter;
  @frame header_frame { -pdf-frame-content: header_content; left: 63pt; top: 34pt; width: 486pt; height: 40pt; }
  @frame content_frame { left: 63pt; top: 84pt; width: 486pt; height: 636pt; }
  @frame footer_frame { -pdf-frame-content: footer_content; left: 63pt; top: 748pt; width: 486pt; height: 24pt; }
}

body { font-family: "Yellix"; font-size: 11pt; color: #000000; line-height: 1.45; }

/* Header / footer */
.hdr { width: 100%; }
.hdr td { vertical-align: middle; font-size: 8pt; color: #cac9c6; font-weight: bold; }
.hdr-line { border-bottom: 0.75pt solid #cac9c6; margin-top: 3pt; }
.ftr-line { border-top: 0.75pt solid #cac9c6; margin-bottom: 3pt; }
.ftr { width: 100%; }
.ftr td { font-size: 8pt; color: #cac9c6; }

/* Title block */
.doc-title { font-size: 28pt; font-weight: bold; color: #000000; margin: 8pt 0 4pt; }
.doc-sub { font-size: 13pt; color: #000000; padding-bottom: 6pt; border-bottom: 1pt solid #cac9c6; margin-bottom: 4pt; }
.doc-meta { font-size: 10pt; color: #cac9c6; margin: 8pt 0 18pt; }

/* Headings */
h1 { font-size: 16pt; font-weight: bold; color: #000000; border-bottom: 1pt solid #cac9c6;
     padding-bottom: 4pt; margin: 20pt 0 8pt; page-break-before: always; -pdf-keep-with-next: true; }
h1.first { page-break-before: avoid; }
h2 { font-size: 13pt; font-weight: bold; color: #000000; margin: 16pt 0 6pt; -pdf-keep-with-next: true; }
p.body { font-size: 11pt; color: #000000; margin: 4pt 0; }
p.muted { color: #cac9c6; font-style: italic; }

/* Product image */
.prod-img { max-width: 320px; max-height: 220px; }

/* Striped data tables */
table.data { width: 100%; border-collapse: collapse; margin: 6pt 0 12pt; table-layout: fixed; }
table.data th { background-color: #cac9c6; color: #000000; font-weight: bold; font-size: 10pt;
                text-align: left; padding: 6pt 8pt; border: 0.5pt solid #cac9c6; }
table.data td { font-size: 10pt; color: #5c5b58; padding: 6pt 8pt; border: 0.5pt solid #cac9c6;
                vertical-align: top; word-wrap: break-word; }
table.data tr.even td { background-color: #f8f6f3; }
table.data tr.odd td { background-color: #ffffff; }
a { color: #5c5b58; text-decoration: underline; }
.src { font-size: 8pt; color: #5c5b58; }

/* Meta table (cover) */
table.meta { width: 100%; border-collapse: collapse; margin-bottom: 6pt; }
table.meta td { font-size: 11pt; padding: 4pt 0; }
.meta-lbl { color: #5c5b58; width: 38%; }
.meta-val { color: #000000; font-weight: bold; }

/* Yellow action callout */
table.callout { width: 100%; border-collapse: collapse; margin: 10pt 0; }
table.callout td { background-color: #fff65d; color: #000000; font-size: 10pt; padding: 9pt 12pt; }

/* Status tags */
.t-ok { color: #5c5b58; font-weight: bold; }
.t-no { color: #000000; font-weight: bold; }
.t-opt { color: #cac9c6; font-weight: bold; }

/* Closing note */
.closing { border-top: 0.75pt solid #e8e7e5; padding-top: 6pt; margin-top: 18pt;
           font-size: 9pt; color: #cac9c6; }
</style></head><body>

<div id="header_content">
  <table class="hdr"><tr>
    <td width="150"><img src="{{ logo_uri }}" style="height:16pt"/></td>
    <td width="120">CONFIDENTIAL</td>
    <td style="text-align:right">{{ m.product_name|upper }}</td>
  </tr></table>
  <div class="hdr-line"></div>
</div>

<div id="footer_content">
  <div class="ftr-line"></div>
  <table class="ftr"><tr>
    <td>Private &amp; Confidential</td>
    <td style="text-align:right">Page <pdf:pagenumber/></td>
  </tr></table>
</div>

<!-- Title block -->
<div class="doc-title">{{ m.product_name or 'Proyecto' }}</div>
<div class="doc-sub">Operations &amp; Maintenance Documentation</div>
<div class="doc-meta">{{ meta_line }}</div>

<table class="meta">
  <tr><td class="meta-lbl">Product Name</td><td class="meta-val">{{ m.product_name or '—' }}</td></tr>
  <tr><td class="meta-lbl">Model / Version</td><td class="meta-val">{{ m.model_version or '—' }}</td></tr>
  <tr><td class="meta-lbl">Robot Type</td><td class="meta-val">{{ m.robot_type or '—' }}</td></tr>
  <tr><td class="meta-lbl">Document Version</td><td class="meta-val">{{ m.doc_version or 'v0.1' }}</td></tr>
  <tr><td class="meta-lbl">Issue Date</td><td class="meta-val">{{ m.issue_date or date }}</td></tr>
</table>

<h1 class="first">Product Information</h1>
{% if image_uri %}
<h2>Imagen del producto</h2>
<img class="prod-img" src="{{ image_uri }}"/>
{% endif %}
<h2>Descripción del producto o servicio</h2>
{% if description %}<p class="body">{{ description }}</p>{% else %}<p class="muted">Sin descripción.</p>{% endif %}

<h1>Project Documentation</h1>
{% if missing_required %}
<table class="callout"><tr><td>
  <strong>Action:</strong> Falta documentación crítica. Cargar: {{ missing_required|join(', ') }}.
</td></tr></table>
{% endif %}
<table class="data">
  <tr><th width="22%">Documento</th><th width="58%">Link / Archivo</th><th width="20%">Estado</th></tr>
  {% for d in docs %}
  <tr class="{{ 'even' if loop.index is even else 'odd' }}">
    <td><strong>{{ d.title }}</strong></td>
    <td>
      {% if d.entries %}
        {% for e in d.entries %}
          {% if e.label %}<strong>{{ e.label }}:</strong> {% endif %}
          {% if e.link %}<a href="{{ e.link }}">{{ e.link|shortlink }}</a>{% endif %}
          {% if e.file_name %}{% if e.link %}<br/>{% endif %}{{ e.file_name }}{% endif %}
          {% if e.description %}<div>{{ e.description }}</div>{% endif %}
          <br/>
        {% endfor %}
      {% else %}<span class="muted">—</span>{% endif %}
    </td>
    <td>
      {% if d.present %}<span class="t-ok">Cargado</span>
      {% elif d.required %}<span class="t-no">Falta</span>
      {% else %}<span class="t-opt">Opcional</span>{% endif %}
    </td>
  </tr>
  {% endfor %}
</table>

{% if has_manual %}
<h1>Extracted Technical Information</h1>
<p class="body" style="font-size:9pt;color:#5c5b58">Generada por IA a partir de los documentos cargados. Cada valor indica su documento de origen.</p>
{% for s in sections %}
<h2>{{ s.title }}</h2>
<table class="data"><tr><th width="30%">Campo</th><th width="46%">Valor</th><th width="24%">Fuente</th></tr>
{% for f in s.fields %}
<tr class="{{ 'even' if loop.index is even else 'odd' }}">
  <td><strong>{{ f.label }}</strong></td>
  <td>{% if f.value %}{{ f.value }}{% else %}<span class="muted">—</span>{% endif %}</td>
  <td>{% if f.source %}<span class="src">{% if f.source_link %}<a href="{{ f.source_link }}">{{ f.source|shortname }}</a>{% else %}{{ f.source|shortname }}{% endif %}</span>{% else %}<span class="muted">—</span>{% endif %}</td>
</tr>
{% endfor %}
</table>
{% endfor %}
{% endif %}

{% if history %}
<h1>Modification History</h1>
<table class="data">
  <tr><th width="17%">Fecha</th><th width="21%">Responsable</th><th width="29%">Correo</th><th width="33%">Resumen</th></tr>
  {% for h in history %}
  <tr class="{{ 'even' if loop.index is even else 'odd' }}">
    <td>{{ h.date|datefmt }}</td><td>{{ h.name }}</td><td>{{ h.email|shortname(28) }}</td><td>{{ h.summary }}</td>
  </tr>
  {% endfor %}
</table>
{% endif %}

<div class="closing">Prepared by Robot.com O&amp;M &nbsp;|&nbsp; {{ month_year }}</div>
</body></html>"""


def _shortlink(url, n=46):
    """Shorten a URL's visible text so it can't overflow the table cell.
    The full URL stays in the href; only the displayed text is trimmed."""
    if not url:
        return ""
    url = str(url)
    return url if len(url) <= n else url[:n] + "…"


def _shortname(text, n=24):
    """Shorten a filename/long token so it fits a narrow cell."""
    if not text:
        return ""
    text = str(text)
    return text if len(text) <= n else text[: n - 1] + "…"


def _datefmt(value):
    """Format an ISO timestamp as 'YYYY-MM-DD HH:MM' (drop seconds / the T)."""
    if not value:
        return ""
    s = str(value).replace("T", " ")
    return s[:16]


def _data_uri(img_bytes, default_mime="image/png"):
    if not img_bytes:
        return ""
    head = img_bytes[:8]
    if head.startswith(b"\x89PNG"):
        mime = "image/png"
    elif head[:3] == b"\xff\xd8\xff":
        mime = "image/jpeg"
    elif head[:4] == b"RIFF":
        mime = "image/webp"
    else:
        mime = default_mime
    return f"data:{mime};base64,{base64.b64encode(img_bytes).decode('ascii')}"


def _logo_uri():
    for name in ("logo.png", "logo.jpg", "logo.jpeg"):
        p = os.path.join(_ASSETS, name)
        if os.path.exists(p):
            with open(p, "rb") as f:
                return _data_uri(f.read())
    return ""


def _link_callback(uri, rel):
    """Resolve @font-face url() references to the assets folder."""
    base = os.path.basename(uri)
    candidate = os.path.join(_ASSETS, base)
    if os.path.exists(candidate):
        return candidate
    return uri


def _build_docs(project):
    docs, missing_required = [], []
    for cat in DOCUMENT_CATEGORIES:
        raw = project["documents"].get(cat["id"], [] if cat.get("multiple") else {})
        entries = []
        if isinstance(raw, list):
            entries = [it for it in raw if it.get("link") or it.get("file_name") or it.get("label")]
        else:
            if raw.get("link") or raw.get("file_name") or raw.get("description"):
                entries.append(raw)
        present = len(entries) > 0
        if cat.get("naming_required") and not present:
            missing_required.append(cat["title"])
        docs.append({
            "title": cat["title"],
            "required": cat.get("naming_required", False),
            "present": present,
            "entries": entries,
        })
    return docs, missing_required


_EMPTY_VALUES = {"", "missing", "n/a", "na", "none", "null", "-", "—"}


def _build_sections(manual_data):
    out = []
    for s in MANUAL_SECTIONS:
        sec_d = manual_data.get(s["id"], {})
        fields = []
        for sub in s.get("subsections", []):
            for f in sub["fields"]:
                fd = sec_d.get(f["name"], {})
                value = (fd.get("value") or "").strip()
                status = fd.get("status", "")
                # treat missing/placeholder values as empty so they render as "—"
                if status == "missing" or value.lower() in _EMPTY_VALUES:
                    value = ""
                fields.append({
                    "label": f["label"],
                    "value": value,
                    "source": fd.get("source", "") if value else "",
                    "source_link": fd.get("source_link", "") if value else "",
                })
        out.append({"title": s["title"], "fields": fields})
    return out


def _month_year(metadata):
    raw = metadata.get("issue_date", "")
    try:
        d = datetime.date.fromisoformat(raw)
        return d.strftime("%B %Y")
    except (ValueError, TypeError):
        return datetime.date.today().strftime("%B %Y")


def _meta_line(metadata):
    return f"{_month_year(metadata)}  |  Robot.com O&M"


def render_pdf(project, img_bytes=None):
    """Render the project's documentation PDF with the Robot.com brand style."""
    from xhtml2pdf import pisa

    _register_fonts()
    manual_data = project.get("manual_data", {})
    docs, missing_required = _build_docs(project)
    env = Environment(autoescape=True)
    env.filters["shortlink"] = _shortlink
    env.filters["shortname"] = _shortname
    env.filters["datefmt"] = _datefmt
    html = env.from_string(HTML).render(
        m=project.get("metadata", {}),
        description=project.get("description", ""),
        image_uri=_data_uri(img_bytes),
        logo_uri=_logo_uri(),
        docs=docs,
        missing_required=missing_required,
        has_manual=bool(manual_data),
        sections=_build_sections(manual_data),
        history=project.get("history", []),
        date=datetime.date.today().isoformat(),
        meta_line=_meta_line(project.get("metadata", {})),
        month_year=_month_year(project.get("metadata", {})),
    )
    buffer = io.BytesIO()
    pisa.CreatePDF(io.StringIO(html), dest=buffer, link_callback=_link_callback)
    return buffer.getvalue()
