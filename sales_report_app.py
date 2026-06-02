import streamlit as st
import io
from datetime import date
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

st.set_page_config(page_title="Sales Report", page_icon="📊", layout="wide")

# ── Session state init ────────────────────────────────────────────────────────
def init():
    defaults = {
        "rows": [{"name":"","services":"","company":"","total_proposal":0.0,
                  "service_fee":0.0,"fee_collected":0.0,"remarks":""} for _ in range(3)],
        "consultant": "", "report_date": date.today(),
        "target": 0.0, "achieved": 0.0, "report_month": "May 2026",
        "dark_mode": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
init()

dm = st.session_state.dark_mode

# ── Theme tokens ──────────────────────────────────────────────────────────────
if dm:
    APP_BG       = "#0f172a"
    CARD_BG      = "#1e293b"
    CARD_BORDER  = "#334155"
    TEXT_PRIMARY = "#f1f5f9"
    TEXT_SEC     = "#94a3b8"
    TEXT_LABEL   = "#cbd5e1"
    INPUT_BG     = "#0f172a"
    INPUT_BORDER = "#475569"
    INPUT_TEXT   = "#f1f5f9"
    COL_HDR_BG   = "#1e3a5f"
    COL_HDR_TEXT = "#93c5fd"
    DIVIDER      = "#334155"
    ACCENT       = "#3b82f6"
    ACCENT_DARK  = "#2563eb"
    BADGE_BG     = "#3b82f6"
    BADGE_TEXT   = "#ffffff"
    STRIP_BG     = "#1e3a5f"
    STRIP_BORDER = "#2d4f7c"
    TOT_LABEL    = "#93c5fd"
    TOT_VAL      = "#f1f5f9"
    HR_COLOR     = "#334155"
    BTN_ADD_BG   = "#166534"
    BTN_ADD_HV   = "#15803d"
    BTN_REM_BG   = "#7f1d1d"
    BTN_REM_HV   = "#991b1b"
    BTN_EXP_BG   = "#1d4ed8"
    BTN_DL_BG    = "#15803d"
    TOGGLE_BG    = "#1e293b"
    TOGGLE_ICON  = "☀️"
    TOGGLE_LBL   = "Light Mode"
else:
    APP_BG       = "#f0f4f8"
    CARD_BG      = "#ffffff"
    CARD_BORDER  = "#e2e8f0"
    TEXT_PRIMARY = "#0f172a"
    TEXT_SEC     = "#64748b"
    TEXT_LABEL   = "#1e293b"
    INPUT_BG     = "#ffffff"
    INPUT_BORDER = "#94a3b8"
    INPUT_TEXT   = "#0f172a"
    COL_HDR_BG   = "#dbeafe"
    COL_HDR_TEXT = "#1e40af"
    DIVIDER      = "#e2e8f0"
    ACCENT       = "#1d4ed8"
    ACCENT_DARK  = "#1e40af"
    BADGE_BG     = "#1d4ed8"
    BADGE_TEXT   = "#ffffff"
    STRIP_BG     = "#1e3a5f"
    STRIP_BORDER = "#2d4f7c"
    TOT_LABEL    = "#93c5fd"
    TOT_VAL      = "#ffffff"
    HR_COLOR     = "#cbd5e1"
    BTN_ADD_BG   = "#16a34a"
    BTN_ADD_HV   = "#15803d"
    BTN_REM_BG   = "#dc2626"
    BTN_REM_HV   = "#b91c1c"
    BTN_EXP_BG   = "#1d4ed8"
    BTN_DL_BG    = "#16a34a"
    TOGGLE_BG    = "#f0f4f8"
    TOGGLE_ICON  = "🌙"
    TOGGLE_LBL   = "Dark Mode"

# ── CSS injection ─────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

  html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"],
  .main, .block-container, [data-testid="stHeader"] {{
    background-color: {APP_BG} !important;
    font-family: 'Inter', sans-serif !important;
  }}
  .block-container {{ padding-top: 1.5rem !important; padding-bottom: 2rem !important; }}

  /* Scrollbar */
  ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
  ::-webkit-scrollbar-track {{ background: {APP_BG}; }}
  ::-webkit-scrollbar-thumb {{ background: {INPUT_BORDER}; border-radius: 3px; }}

  /* All default text */
  html, body, p, span, div, label, h1, h2, h3, li {{
    color: {TEXT_PRIMARY} !important;
  }}

  /* Input fields */
  input, textarea,
  div[data-testid="stTextInput"] input,
  div[data-testid="stNumberInput"] input,
  div[data-testid="stDateInput"] input {{
    background-color: {INPUT_BG} !important;
    color: {INPUT_TEXT} !important;
    border: 1.5px solid {INPUT_BORDER} !important;
    border-radius: 8px !important;
    font-size: 13px !important;
    font-family: 'Inter', sans-serif !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
  }}
  input:focus, textarea:focus {{
    border-color: {ACCENT} !important;
    box-shadow: 0 0 0 3px {ACCENT}33 !important;
    outline: none !important;
  }}
  input::placeholder {{ color: {TEXT_SEC} !important; opacity: 1 !important; }}

  /* Labels */
  [data-testid="stWidgetLabel"] p,
  div[data-testid="stTextInput"] label,
  div[data-testid="stNumberInput"] label,
  div[data-testid="stDateInput"] label {{
    color: {TEXT_LABEL} !important;
    font-weight: 600 !important;
    font-size: 12px !important;
    letter-spacing: 0.3px !important;
  }}

  /* Number input spinners */
  div[data-testid="stNumberInput"] button {{
    background: {CARD_BG} !important;
    border-color: {INPUT_BORDER} !important;
    color: {TEXT_PRIMARY} !important;
  }}

  /* Date picker */
  div[data-testid="stDateInput"] button {{
    background: {INPUT_BG} !important;
    color: {TEXT_PRIMARY} !important;
    border-color: {INPUT_BORDER} !important;
  }}

  /* Cards */
  .card {{
    background: {CARD_BG};
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 18px;
    border: 1px solid {CARD_BORDER};
    box-shadow: 0 4px 12px rgba(0,0,0,{"0.3" if dm else "0.06"});
  }}
  .card-title {{
    font-size: 11px;
    font-weight: 700;
    color: {TEXT_SEC};
    text-transform: uppercase;
    letter-spacing: 1.5px;
    padding-bottom: 12px;
    margin-bottom: 18px;
    border-bottom: 2px solid {ACCENT};
    display: flex;
    align-items: center;
    gap: 8px;
  }}

  /* Page title */
  .page-title {{
    font-size: 30px;
    font-weight: 800;
    color: {TEXT_PRIMARY};
    text-align: center;
    letter-spacing: 3px;
    margin-bottom: 6px;
    background: linear-gradient(135deg, {ACCENT}, {"#60a5fa" if dm else "#3b82f6"});
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }}
  .page-sub {{
    font-size: 13px;
    color: {TEXT_SEC} !important;
    text-align: center;
    margin: 0;
  }}

  /* Column header pills */
  .col-label {{
    font-size: 10px;
    font-weight: 700;
    color: {COL_HDR_TEXT} !important;
    background: {COL_HDR_BG};
    border-radius: 6px;
    padding: 5px 4px;
    text-align: center;
    margin-bottom: 6px;
    letter-spacing: 0.3px;
    border: 1px solid {"#2d4f7c" if dm else "#bfdbfe"};
  }}

  /* Row number badge */
  .row-num {{
    font-size: 12px;
    font-weight: 800;
    color: {BADGE_TEXT} !important;
    background: linear-gradient(135deg, {BADGE_BG}, {ACCENT_DARK});
    border-radius: 50%;
    width: 28px;
    height: 28px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: auto;
    box-shadow: 0 2px 6px {BADGE_BG}66;
  }}

  /* Totals strip */
  .totals-strip {{
    background: linear-gradient(135deg, #1e3a5f, #0f2847);
    border-radius: 16px;
    padding: 20px 24px;
    display: flex;
    gap: 0;
    margin-bottom: 18px;
    border: 1px solid #2d4f7c;
    box-shadow: 0 6px 20px rgba(0,0,0,0.3);
  }}
  .tot-item {{
    flex: 1;
    text-align: center;
    padding: 4px 12px;
    border-right: 1px solid rgba(255,255,255,0.12);
  }}
  .tot-item:last-child {{ border-right: none; }}
  .tot-label {{ font-size: 9px; color: #93c5fd !important; font-weight: 700; text-transform: uppercase; letter-spacing: 1.2px; margin-bottom: 4px; }}
  .tot-val   {{ font-size: 17px; font-weight: 800; color: #f1f5f9 !important; }}
  .tot-green {{ color: #4ade80 !important; }}
  .tot-red   {{ color: #f87171 !important; }}

  /* Divider */
  hr {{ border: none !important; border-top: 1px solid {DIVIDER} !important; margin: 8px 0 10px !important; }}

  /* All stButton override */
  div[data-testid="stButton"] > button {{
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 9px 16px !important;
    transition: all 0.2s !important;
    cursor: pointer !important;
  }}

  /* Add / Remove / Export buttons by position — use class override via key */
  button[kind="secondary"] {{
    background: {CARD_BG} !important;
    color: {TEXT_PRIMARY} !important;
    border: 1.5px solid {INPUT_BORDER} !important;
  }}

  /* Download button */
  div[data-testid="stDownloadButton"] > button {{
    background: linear-gradient(135deg, {BTN_DL_BG}, #166534) !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    border-radius: 10px !important;
    font-size: 14px !important;
    padding: 11px 0 !important;
    box-shadow: 0 4px 12px {BTN_DL_BG}55 !important;
  }}

  /* Toggle button */
  .toggle-btn {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: {"#1e293b" if dm else "#e2e8f0"};
    color: {TEXT_PRIMARY} !important;
    border: 1.5px solid {INPUT_BORDER};
    border-radius: 50px;
    padding: 6px 16px 6px 12px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
  }}

  /* Streamlit header transparent */
  [data-testid="stHeader"] {{ background: transparent !important; box-shadow: none !important; }}
  [data-testid="stDecoration"] {{ display: none !important; }}
  .stSpinner > div {{ color: {ACCENT} !important; }}
</style>
""", unsafe_allow_html=True)

# ── Top bar: toggle ───────────────────────────────────────────────────────────
t_col1, t_col2 = st.columns([6, 1])
with t_col2:
    if st.button(f"{TOGGLE_ICON}  {TOGGLE_LBL}", use_container_width=True, key="toggle"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

# ── Page header ───────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="card" style="border-top:4px solid {ACCENT};padding-bottom:18px;margin-top:-8px">
  <div class="page-title">📋 SALES REPORT</div>
  <div class="page-sub">Fill in the details below and export a print-ready PDF</div>
</div>""", unsafe_allow_html=True)

# ── Report Info ───────────────────────────────────────────────────────────────
st.markdown(f'<div class="card"><div class="card-title">📌 Report Information</div>', unsafe_allow_html=True)
c1,c2,c3,c4,c5 = st.columns(5)
with c1: st.session_state.report_month = st.text_input("Report Month",   value=st.session_state.report_month)
with c2: st.session_state.consultant   = st.text_input("Consultant Name",value=st.session_state.consultant)
with c3: st.session_state.report_date  = st.date_input("Date",           value=st.session_state.report_date)
with c4: st.session_state.target       = st.number_input("Target (QAR)", value=st.session_state.target,   min_value=0.0, step=500.0, format="%.0f")
with c5: st.session_state.achieved     = st.number_input("Achieved (QAR)",value=st.session_state.achieved,min_value=0.0, step=500.0, format="%.0f")
st.markdown('</div>', unsafe_allow_html=True)

# ── Client Table ──────────────────────────────────────────────────────────────
st.markdown(f'<div class="card"><div class="card-title">👥 Client Entries</div>', unsafe_allow_html=True)

ba, br, _ = st.columns([1.2, 1.2, 3.6])
with ba:
    if st.button("➕  Add Row", use_container_width=True, key="add"):
        st.session_state.rows.append({"name":"","services":"","company":"",
            "total_proposal":0.0,"service_fee":0.0,"fee_collected":0.0,"remarks":""})
        st.rerun()
with br:
    if st.button("✕  Remove Last", use_container_width=True, key="rem") and len(st.session_state.rows) > 1:
        st.session_state.rows.pop(); st.rerun()

st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

COL_WIDTHS = [0.45, 1.7, 1.9, 1.7, 1.45, 1.45, 1.45, 1.9]
COL_LABELS = ["No","Name of Client","Services","Company Name",
              "Total Proposal","Service Fee","Fee Collected","Remarks"]

hdrs = st.columns(COL_WIDTHS)
for col, lbl in zip(hdrs, COL_LABELS):
    col.markdown(f"<div class='col-label'>{lbl}</div>", unsafe_allow_html=True)

st.markdown(f"<hr>", unsafe_allow_html=True)

for i, row in enumerate(st.session_state.rows):
    rc = st.columns(COL_WIDTHS)
    bg = f"{'#1e293b' if dm else '#f8fafc'}" if i % 2 == 0 else f"{'#162032' if dm else '#f1f5f9'}"
    with rc[0]:
        st.markdown(f"<div class='row-num'>{i+1}</div>", unsafe_allow_html=True)
    with rc[1]: row["name"]           = st.text_input(f"n{i}",  value=row["name"],           label_visibility="collapsed", placeholder="Client name", key=f"n{i}")
    with rc[2]: row["services"]       = st.text_input(f"s{i}",  value=row["services"],       label_visibility="collapsed", placeholder="e.g. Company Formation", key=f"s{i}")
    with rc[3]: row["company"]        = st.text_input(f"c{i}",  value=row["company"],        label_visibility="collapsed", placeholder="Company", key=f"c{i}")
    with rc[4]: row["total_proposal"] = st.number_input(f"tp{i}", value=row["total_proposal"], min_value=0.0, step=100.0, format="%.0f", label_visibility="collapsed", key=f"tp{i}")
    with rc[5]: row["service_fee"]    = st.number_input(f"sf{i}", value=row["service_fee"],    min_value=0.0, step=100.0, format="%.0f", label_visibility="collapsed", key=f"sf{i}")
    with rc[6]: row["fee_collected"]  = st.number_input(f"fc{i}", value=row["fee_collected"],  min_value=0.0, step=100.0, format="%.0f", label_visibility="collapsed", key=f"fc{i}")
    with rc[7]: row["remarks"]        = st.text_input(f"r{i}",   value=row["remarks"],        label_visibility="collapsed", placeholder="Remarks", key=f"r{i}")

st.markdown('</div>', unsafe_allow_html=True)

# ── Totals strip ──────────────────────────────────────────────────────────────
tp  = sum(r["total_proposal"] for r in st.session_state.rows)
tsf = sum(r["service_fee"]    for r in st.session_state.rows)
tc  = sum(r["fee_collected"]  for r in st.session_state.rows)
tr  = tsf - tc
deficit = st.session_state.achieved - st.session_state.target

def fmt(v): return f"QAR {v:,.0f}"
rc_cls = "tot-green" if tr      >= 0 else "tot-red"
dc_cls = "tot-green" if deficit >= 0 else "tot-red"

st.markdown(f"""
<div class="totals-strip">
  <div class="tot-item">
    <div class="tot-label">Total Proposals</div>
    <div class="tot-val">{fmt(tp)}</div>
  </div>
  <div class="tot-item">
    <div class="tot-label">Total Service Fee</div>
    <div class="tot-val">{fmt(tsf)}</div>
  </div>
  <div class="tot-item">
    <div class="tot-label">Fee Collected</div>
    <div class="tot-val">{fmt(tc)}</div>
  </div>
  <div class="tot-item">
    <div class="tot-label">Fee Remaining</div>
    <div class="tot-val {rc_cls}">{fmt(tr)}</div>
  </div>
  <div class="tot-item">
    <div class="tot-label">Target vs Achieved</div>
    <div class="tot-val {dc_cls}">{fmt(deficit)}</div>
  </div>
</div>""", unsafe_allow_html=True)

# ── PDF Export ────────────────────────────────────────────────────────────────
def generate_pdf():
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
        leftMargin=18*mm, rightMargin=18*mm, topMargin=14*mm, bottomMargin=18*mm)
    story = []

    title_s = ParagraphStyle('T',  fontSize=16, fontName='Helvetica-Bold', alignment=TA_CENTER, spaceAfter=8)
    bold_s  = ParagraphStyle('B',  fontSize=10, fontName='Helvetica-Bold')
    norm_s  = ParagraphStyle('N',  fontSize=10, fontName='Helvetica')
    th_s    = ParagraphStyle('TH', fontSize=8.5,fontName='Helvetica-Bold', alignment=TA_CENTER)
    td_s    = ParagraphStyle('TD', fontSize=8,  fontName='Helvetica',      alignment=TA_CENTER)
    tdl_s   = ParagraphStyle('TL', fontSize=8,  fontName='Helvetica',      alignment=TA_LEFT)

    def h(t):  return Paragraph(t, th_s)
    def c(t):  return Paragraph(str(t), td_s)
    def cl(t): return Paragraph(str(t), tdl_s)

    story.append(Paragraph(f"{st.session_state.report_month} SALES REPORT", title_s))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.black, spaceAfter=5))

    meta = [
        [Paragraph("<b>Consultant:</b>", bold_s),
         Paragraph(f"<u>{st.session_state.consultant or '______________'}</u>", norm_s),
         Paragraph("<b>Date:</b>", bold_s),
         Paragraph(f"<u>{st.session_state.report_date.strftime('%d-%m-%Y')}</u>", norm_s),
         Paragraph("<b>Target:</b>", bold_s),
         Paragraph(f"<u>{st.session_state.target:,.0f}</u>", norm_s)],
        [Paragraph("<b>Achieved:</b>", bold_s),
         Paragraph(f"<u>{st.session_state.achieved:,.0f}</u>", norm_s),
         Paragraph("<b>Deficit:</b>", bold_s),
         Paragraph(f"<u>{abs(deficit):,.0f}</u>", norm_s),
         Paragraph("", norm_s), Paragraph("", norm_s)],
    ]
    mt = Table(meta, colWidths=[26*mm,38*mm,18*mm,34*mm,18*mm,34*mm])
    mt.setStyle(TableStyle([
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)
    ]))
    story.append(mt)
    story.append(Spacer(1, 6*mm))

    cw = [9*mm,23*mm,29*mm,26*mm,22*mm,20*mm,22*mm,21*mm,28*mm]
    td_data = [[h("No"), h("Name of\nClient"), h("Services"), h("Company\nName"),
                h("Total\nProposal"), h("Services\nFee"), h("Service Fee\nCollected"),
                h("Services Fee\nRemaining"), h("Remarks")]]

    for i, row in enumerate(st.session_state.rows):
        rem = row["service_fee"] - row["fee_collected"]
        td_data.append([
            c(i+1), cl(row["name"]), cl(row["services"]), cl(row["company"]),
            c(f"{row['total_proposal']:,.0f}" if row['total_proposal'] else ""),
            c(f"{row['service_fee']:,.0f}"    if row['service_fee']    else ""),
            c(f"{row['fee_collected']:,.0f}"  if row['fee_collected']  else ""),
            c(f"{rem:,.0f}" if (row['service_fee'] or row['fee_collected']) else ""),
            cl(row["remarks"]),
        ])

    td_data.append([c(""), c(""), h("<b>TOTAL</b>"), c(""),
        h(f"<b>{tp:,.0f}</b>"), h(f"<b>{tsf:,.0f}</b>"),
        h(f"<b>{tc:,.0f}</b>"), h(f"<b>{tr:,.0f}</b>"), c("")])

    tbl = Table(td_data, colWidths=cw, repeatRows=1)
    tbl.setStyle(TableStyle([
        ('GRID',          (0,0),(-1,-1), 0.6, colors.black),
        ('VALIGN',        (0,0),(-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0),(-1,-1), 5),
        ('BOTTOMPADDING', (0,0),(-1,-1), 5),
        ('FONTNAME',      (0,0),(-1, 0), 'Helvetica-Bold'),
        ('FONTNAME',      (0,-1),(-1,-1),'Helvetica-Bold'),
        ('BACKGROUND',    (0,-1),(-1,-1), colors.Color(0.93,0.93,0.93)),
        ('ROWBACKGROUNDS',(0,1),(-1,-2), [colors.white, colors.Color(0.97,0.97,0.97)]),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 14*mm))

    sig = [[
        Paragraph("Consultant/Associate sign  ________________________",
                  ParagraphStyle('s1', fontSize=10, fontName='Helvetica')),
        Paragraph("Checked by  ________________________",
                  ParagraphStyle('s2', fontSize=10, fontName='Helvetica', alignment=TA_RIGHT)),
    ]]
    story.append(Table(sig, colWidths=[95*mm, 80*mm]))
    doc.build(story)
    buf.seek(0)
    return buf

# ── Export card ───────────────────────────────────────────────────────────────
st.markdown(f'<div class="card"><div class="card-title">📤 Export</div>', unsafe_allow_html=True)
_, ec, _ = st.columns([2, 2, 2])
with ec:
    if st.button("📄  Generate PDF", use_container_width=True, key="export"):
        pdf = generate_pdf()
        slug = st.session_state.report_month.replace(" ","_")
        st.download_button(
            label="⬇️  Download PDF",
            data=pdf,
            file_name=f"Sales_Report_{slug}.pdf",
            mime="application/pdf",
            use_container_width=True,
            key="dl"
        )
st.markdown('</div>', unsafe_allow_html=True)
