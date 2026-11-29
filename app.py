import streamlit as st
import pandas as pd
import re
import os
import io
import random
import time as pytime
from datetime import datetime, timedelta
import qrcode
from fpdf import FPDF
import gspread
from google.oauth2.service_account import Credentials

# ---------------------------------------------------------
# 1. PAGE CONFIG & CRISP WHITE CONTRAST THEME + ANIMATIONS
# ---------------------------------------------------------
st.set_page_config(
    page_title="WashWave | Freshness In Every Wave",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .stApp {
        background-color: #FFFFFF;
        color: #0F172A;
    }
    section[data-testid="stSidebar"] {
        background-color: #F8FAFC;
        border-right: 1px solid #E2E8F0;
    }
    .brand-title {
        font-size: 3.0rem;
        font-weight: 800;
        margin-bottom: 0px;
        line-height: 1.05;
    }
    .brand-wash { color: #0A2E52; }
    .brand-wave { color: #18B4C4; }
    .brand-tagline {
        font-size: 1.1rem;
        font-weight: 700;
        letter-spacing: 2.5px;
        color: #0A2E52;
        margin-top: 6px;
    }
    .welcome-banner {
        background: linear-gradient(90deg, #F0F9FF 0%, #E0F2FE 100%);
        border-left: 5px solid #18B4C4;
        padding: 12px 18px;
        border-radius: 10px;
        margin-bottom: 16px;
        color: #0A2E52;
        font-size: 1.05rem;
        font-weight: 600;
    }
    .service-card {
        background-color: #FFFFFF;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #18B4C4;
        box-shadow: 0 4px 14px rgba(10, 46, 82, 0.06);
        height: 100%;
    }
    .how-card {
        background-color: #F8FAFC;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        text-align: center;
    }
    .price-box {
        background-color: #F8FAFC;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
    }
    .sketch-thumb {
        width: 82px;
        height: 82px;
        border-radius: 12px;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 4px;
    }
    .row-cat-title {
        font-size: 17px;
        font-weight: 800;
        color: #0A2E52;
        margin-bottom: 2px;
    }
    .row-cat-desc {
        font-size: 13px;
        color: #64748B;
        margin-bottom: 4px;
    }
    .row-cat-rate {
        font-size: 14px;
        font-weight: 700;
        color: #18B4C4;
    }

    /* Animated Washing Machine Widget */
    .wm-container {
        display: flex;
        align-items: center;
        gap: 14px;
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        padding: 10px 16px;
        border-radius: 12px;
        width: fit-content;
        margin-bottom: 12px;
    }
    .wm-body {
        width: 44px;
        height: 52px;
        background: #FFFFFF;
        border: 2.5px solid #0A2E52;
        border-radius: 8px;
        position: relative;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        box-shadow: 0 2px 6px rgba(10,46,82,0.12);
    }
    .wm-top-bar {
        width: 100%;
        height: 10px;
        border-bottom: 2px solid #0A2E52;
        display: flex;
        align-items: center;
        justify-content: flex-end;
        padding-right: 4px;
        gap: 2px;
        position: absolute;
        top: 0;
    }
    .wm-dot {
        width: 3px;
        height: 3px;
        background: #18B4C4;
        border-radius: 50%;
    }
    .wm-drum {
        width: 28px;
        height: 28px;
        border: 2.5px solid #18B4C4;
        border-radius: 50%;
        margin-top: 8px;
        position: relative;
        overflow: hidden;
        background: #E0F7FA;
        animation: spinDrum 1.8s linear infinite;
    }
    .wm-clothes {
        width: 14px;
        height: 10px;
        background: #8CE051;
        border-radius: 4px;
        position: absolute;
        top: 4px;
        left: 5px;
    }
    .wm-clothes-2 {
        width: 10px;
        height: 8px;
        background: #0A2E52;
        border-radius: 3px;
        position: absolute;
        bottom: 4px;
        right: 4px;
    }
    @keyframes spinDrum {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }

    /* Horizontal Timeline for 5 Delivery Stages */
    .timeline-wrap {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin: 24px 0;
        position: relative;
        gap: 8px;
    }
    .timeline-step {
        flex: 1;
        text-align: center;
        position: relative;
    }
    .t-circle-done {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background-color: #16A34A;
        color: white;
        font-weight: bold;
        line-height: 38px;
        margin: 0 auto 8px auto;
        box-shadow: 0 2px 6px rgba(22,163,74,0.3);
    }
    .t-circle-active {
        width: 42px;
        height: 42px;
        border-radius: 50%;
        background-color: #18B4C4;
        color: white;
        font-weight: bold;
        line-height: 42px;
        margin: 0 auto 8px auto;
        border: 3px solid #0A2E52;
        box-shadow: 0 0 12px rgba(24,180,196,0.5);
    }
    .t-circle-pending {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background-color: #E2E8F0;
        color: #64748B;
        font-weight: bold;
        line-height: 38px;
        margin: 0 auto 8px auto;
    }
    .t-label {
        font-size: 13px;
        font-weight: 700;
        color: #0F172A;
    }

    /* Animated Success Checkmark */
    .success-card {
        background: #F0FDF4;
        border: 2px solid #22C55E;
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        margin: 16px 0;
    }
    .checkmark-circle {
        width: 64px;
        height: 64px;
        border-radius: 50%;
        background: #22C55E;
        color: white;
        font-size: 36px;
        line-height: 64px;
        margin: 0 auto 12px auto;
        animation: popIn 0.5s ease-out;
    }
    @keyframes popIn {
        0% { transform: scale(0.2); opacity: 0; }
        80% { transform: scale(1.15); opacity: 1; }
        100% { transform: scale(1); }
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. CONFIGURATION, CATALOGUE & GOOGLE SHEETS DATABASE ENGINE
# ---------------------------------------------------------
EXCEL_FALLBACK_FILE = "washwave_database.xlsx"
LOGO_FILE = "logo.png"
MERCHANT_UPI_ID = "washwave.laundry@okaxis"
MERCHANT_NAME = "WashWave Laundry Services"

SERVICEABLE_AREAS = [
    "kalol", "ahmedabad", "gandhinagar", "navrangpura", "sg highway",
    "bopal", "satellite", "prahlad nagar", "chandkheda", "motera", "gota",
    "382721", "380009", "380015", "380054", "382424", "380005", "382481"
]

CATEGORY_CATALOG = {
    "Ethnic Wear": {
        "desc": "Sarees, Sherwanis, Lehengas, Kurtas",
        "base_rate": 180.0,
        "cost_per_kg": 85.0,
        "sketch_svg": '<svg viewBox="0 0 160 160" width="72" height="72" xmlns="http://www.w3.org/2000/svg"><path d="M44 16 C44 11, 50 11, 50 16 C50 19, 47 21, 47 24 L26 33 L68 33 L47 24" fill="none" stroke="#0F1E36" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M35 33 L33 48 Q45 54 57 48 L55 33 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.4" stroke-linejoin="round"/><path d="M56 33 L34 62 Q30 85 36 112 L28 142 L64 142 L68 116 L76 110 L62 33 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.5" stroke-linejoin="round"/><path d="M56 33 L68 116 M34 62 L58 84 M33 78 L60 98" fill="none" stroke="#0F1E36" stroke-width="1.8" stroke-linecap="round"/><path d="M111 16 C111 11, 117 11, 117 16 C117 19, 114 21, 114 24 L96 32 L132 32 L114 24" fill="none" stroke="#0F1E36" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M105 28 L123 28 L125 34 L103 34 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.2"/><path d="M103 34 L88 42 L84 96 L92 98 L96 58 L94 134 Q114 138 134 134 L132 58 L136 98 L144 96 L140 42 L125 34 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.5" stroke-linejoin="round"/><line x1="114" y1="34" x2="114" y2="136" stroke="#0F1E36" stroke-width="2.2"/><circle cx="117" cy="48" r="2" fill="#0F1E36"/><circle cx="117" cy="62" r="2" fill="#0F1E36"/><circle cx="117" cy="76" r="2" fill="#0F1E36"/></svg>'
    },
    "Daily Wear": {
        "desc": "Everyday T-Shirts, Shirts, Jeans & Tops",
        "base_rate": 110.0,
        "cost_per_kg": 52.0,
        "sketch_svg": '<svg viewBox="0 0 160 160" width="72" height="72" xmlns="http://www.w3.org/2000/svg"><path d="M14 58 L26 50 Q34 56 42 50 L54 58 L60 72 L51 77 L48 70 L48 112 L20 112 L20 70 L17 77 L8 72 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.3" stroke-linejoin="round"/><path d="M64 48 L74 43 Q82 49 90 43 L100 48 L108 98 L101 100 L97 66 L97 114 Q82 118 67 114 L67 66 L63 100 L56 98 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.4" stroke-linejoin="round"/><line x1="82" y1="48" x2="82" y2="115" stroke="#0F1E36" stroke-width="1.9"/><path d="M122 44 L142 46 L146 96 L138 96 L136 74 L126 114 L144 114 L144 120 L118 120 L124 80 L116 68 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.3" stroke-linejoin="round"/></svg>'
    },
    "Bags": {
        "desc": "Backpacks, Handbags, Duffel & Laptop Bags",
        "base_rate": 160.0,
        "cost_per_kg": 75.0,
        "sketch_svg": '<svg viewBox="0 0 160 160" width="72" height="72" xmlns="http://www.w3.org/2000/svg"><path d="M36 42 C36 30, 52 30, 52 42" fill="none" stroke="#0F1E36" stroke-width="2.4"/><path d="M22 58 C22 38, 66 38, 66 58 L70 118 Q44 124 18 118 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.5" stroke-linejoin="round"/><rect x="26" y="76" width="36" height="36" rx="5" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.2"/><path d="M100 66 C102 28, 124 28, 134 68" fill="none" stroke="#0F1E36" stroke-width="2.4"/><path d="M90 66 Q114 78 138 66 L146 112 Q116 124 84 112 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.5" stroke-linejoin="round"/></svg>'
    },
    "Shoes": {
        "desc": "Sneakers, Leather Shoes, Sports Footwear",
        "base_rate": 140.0,
        "cost_per_kg": 65.0,
        "sketch_svg": '<svg viewBox="0 0 160 160" width="72" height="72" xmlns="http://www.w3.org/2000/svg"><path d="M26 78 L34 62 L52 68 L74 82 Q78 86 76 92 L26 92 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.1" stroke-linejoin="round"/><path d="M12 86 L20 70 L38 76 L62 90 Q66 94 64 102 L12 102 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.4" stroke-linejoin="round"/><path d="M98 78 L108 62 L124 68 L146 80 Q150 84 148 90 L98 90 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.1" stroke-linejoin="round"/><path d="M84 88 L94 70 L112 76 L136 88 Q140 92 138 100 L96 100 L96 96 L84 96 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.4" stroke-linejoin="round"/></svg>'
    },
    "Soft Toys": {
        "desc": "Plushies, Stuffed Animals & Cushions",
        "base_rate": 110.0,
        "cost_per_kg": 50.0,
        "sketch_svg": '<svg viewBox="0 0 160 160" width="72" height="72" xmlns="http://www.w3.org/2000/svg"><circle cx="52" cy="36" r="13" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.5"/><circle cx="108" cy="36" r="13" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.5"/><circle cx="80" cy="56" r="26" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.6"/><ellipse cx="80" cy="102" rx="28" ry="26" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.6"/><ellipse cx="44" cy="92" rx="11" ry="18" transform="rotate(30 44 92)" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.4"/><ellipse cx="116" cy="92" rx="11" ry="18" transform="rotate(-30 116 92)" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.4"/><ellipse cx="56" cy="124" rx="13" ry="16" transform="rotate(-15 56 124)" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.4"/><ellipse cx="104" cy="124" rx="13" ry="16" transform="rotate(15 104 124)" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.4"/><circle cx="71" cy="52" r="3" fill="#0F1E36"/><circle cx="89" cy="52" r="3" fill="#0F1E36"/></svg>'
    },
    "Curtains": {
        "desc": "Window Drapes, Carpets & Heavy Curtains",
        "base_rate": 130.0,
        "cost_per_kg": 60.0,
        "sketch_svg": '<svg viewBox="0 0 160 160" width="72" height="72" xmlns="http://www.w3.org/2000/svg"><line x1="22" y1="24" x2="138" y2="24" stroke="#0F1E36" stroke-width="3"/><path d="M28 24 L68 24 Q64 62 46 86 L56 136 Q38 142 22 136 L32 86 Q28 56 28 24 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.5" stroke-linejoin="round"/><rect x="30" y="83" width="18" height="6" rx="2" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.2"/><path d="M92 24 L132 24 Q132 56 128 86 L138 136 Q122 142 104 136 L114 86 Q96 62 92 24 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.5" stroke-linejoin="round"/><rect x="112" y="83" width="18" height="6" rx="2" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.2"/></svg>'
    },
    "Bedding": {
        "desc": "Bedsheets, Comforters, Duvets & Blankets",
        "base_rate": 140.0,
        "cost_per_kg": 68.0,
        "sketch_svg": '<svg viewBox="0 0 160 160" width="72" height="72" xmlns="http://www.w3.org/2000/svg"><path d="M36 42 Q80 28 124 42 Q128 48 122 54 Q80 64 38 54 Q32 48 36 42 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.5"/><path d="M34 58 Q80 68 126 58 Q130 64 122 70 Q80 80 38 70 Q30 64 34 58 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.5"/><path d="M32 72 L128 72 Q134 78 128 86 L32 86 Q26 78 32 72 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.5"/><path d="M22 88 L138 88 Q146 104 138 122 L22 122 Q14 104 22 88 Z" fill="#FFFFFF" stroke="#0F1E36" stroke-width="2.6"/></svg>'
    },
    "Institutional Laundry": {
        "desc": "Hotels, Towels, Clinics & Salons Bulk Load",
        "base_rate": 75.0,
        "cost_per_kg": 38.0,
        "sketch_svg": '<svg viewBox="0 0 160 160" width="72" height="72" xmlns="http://www.w3.org/2000/svg"><g stroke="#0F1E36" stroke-width="2.5" fill="#FFFFFF"><rect x="28" y="30" width="104" height="24" rx="10"/><rect x="28" y="54" width="104" height="24" rx="10"/><rect x="28" y="78" width="104" height="24" rx="10"/><rect x="28" y="102" width="104" height="24" rx="10"/></g><g stroke="#0F1E36" stroke-width="2"><line x1="46" y1="30" x2="46" y2="126"/><line x1="55" y1="30" x2="55" y2="126"/><line x1="64" y1="30" x2="64" y2="126"/></g></svg>'
    }
}

SERVICE_MULTIPLIERS = {
    "Wash & Fold": 1.0,
    "Wash & Iron": 1.25,
    "Ironing": 0.65,
    "Steam Ironing": 0.85,
    "Dry Cleaning": 1.55
}

COUPONS = {
    "WAVEFIRST": {"desc": "First Order 20% Off", "pct": 20, "min_order": 200, "limit": 1},
    "TWODAY15": {"desc": "2-Day Flash Special 15% Off", "pct": 15, "min_order": 150, "limit": 2},
    "FAMILY10": {"desc": "Family Load 10% Off", "pct": 10, "min_order": 300, "limit": 3},
    "WEEKEND25": {"desc": "Weekend Special 25% Off", "pct": 25, "min_order": 500, "limit": 2},
}

TRACKING_STAGES = [
    "Order confirmed",
    "Pickup executive assigned",
    "In progress",
    "Out for delivery",
    "Delivered"
]

ORDERS_COLUMNS = [
    "OrderID", "OrderDate", "CustomerID", "ServiceName", "Category",
    "Area", "Quantity_KG", "Price_Per_KG", "Discount_%", "Cost_Per_KG",
    "OrderAmount", "VariableCost", "GrossProfit", "OrderStatus",
    "PickupType", "OfferApplied", "DeliveryDate", "PaymentStatus"
]

USERS_COLUMNS = ["CustomerID", "Name", "Mobile", "Email", "Address", "Area", "CreatedAt"]
TRACKING_META_COLUMNS = ["OrderID", "CustomerID", "ItemsJSON", "PickupSlot", "StageIndex", "DeliveryOTP", "PaymentMethod"]
FEEDBACK_COLUMNS = ["TicketID", "OrderID", "CustomerID", "Type", "Rating", "Comments", "Status", "CreatedAt"]

SCHEMA_MAP = {
    "Orders": ORDERS_COLUMNS,
    "Users": USERS_COLUMNS,
    "OrderMeta": TRACKING_META_COLUMNS,
    "Feedback_Support": FEEDBACK_COLUMNS
}

# ---------------------------------------------------------
# GOOGLE SHEETS CONNECTION & STORAGE ADAPTER (WITH FALLBACK)
# ---------------------------------------------------------
@st.cache_resource(ttl=300)
def get_gsheet_spreadsheet():
    """Connects to Google Sheets via st.secrets if configured, otherwise returns None."""
    try:
        if "gcp_service_account" in st.secrets and "gsheets" in st.secrets:
            scopes = [
                "https://www.googleapis.com/auth/spreadsheets",
                "https://www.googleapis.com/auth/drive"
            ]
            creds = Credentials.from_service_account_info(
                dict(st.secrets["gcp_service_account"]),
                scopes=scopes
            )
            client = gspread.authorize(creds)
            sheet_url = st.secrets["gsheets"]["spreadsheet_url"]
            return client.open_by_url(sheet_url)
    except Exception as e:
        pass
        #st.warning(f"Google Sheets connection notice: {e}")
    return None

def ensure_worksheet(spreadsheet, sheet_name):
    cols = SCHEMA_MAP[sheet_name]
    try:
        ws = spreadsheet.worksheet(sheet_name)
    except gspread.WorksheetNotFound:
        ws = spreadsheet.add_worksheet(title=sheet_name, rows=1000, cols=len(cols))
        ws.append_row(cols, value_input_option="USER_ENTERED")
        return ws

    existing_headers = ws.row_values(1)
    if not existing_headers:
        ws.append_row(cols, value_input_option="USER_ENTERED")
    return ws

def init_local_excel():
    if not os.path.exists(EXCEL_FALLBACK_FILE):
        with pd.ExcelWriter(EXCEL_FALLBACK_FILE, engine="openpyxl") as writer:
            for s_name, cols in SCHEMA_MAP.items():
                pd.DataFrame(columns=cols).to_excel(writer, sheet_name=s_name, index=False)

def load_sheet(sheet_name):
    cols = SCHEMA_MAP[sheet_name]
    spreadsheet = get_gsheet_spreadsheet()
    if spreadsheet is not None:
        try:
            ws = ensure_worksheet(spreadsheet, sheet_name)
            records = ws.get_all_values()
            if len(records) <= 1:
                return pd.DataFrame(columns=cols)
            headers = records[0]
            rows = records[1:]
            df = pd.DataFrame(rows, columns=headers).fillna("")
            for c in cols:
                if c not in df.columns:
                    df[c] = ""
            return df[cols].astype(str)
        except Exception as e:
            st.error(f"Error reading Google Sheet '{sheet_name}': {e}")
            return pd.DataFrame(columns=cols)

    # Local Excel fallback if Secrets are not set up yet
    init_local_excel()
    try:
        return pd.read_excel(EXCEL_FALLBACK_FILE, sheet_name=sheet_name, dtype=str).fillna("")
    except Exception:
        return pd.DataFrame(columns=cols)

def save_sheet(df, sheet_name):
    cols = SCHEMA_MAP[sheet_name]
    clean_df = df.copy()
    for c in cols:
        if c not in clean_df.columns:
            clean_df[c] = ""
    clean_df = clean_df[cols].fillna("").astype(str)

    spreadsheet = get_gsheet_spreadsheet()
    if spreadsheet is not None:
        try:
            ws = ensure_worksheet(spreadsheet, sheet_name)
            ws.clear()
            payload = [cols] + clean_df.values.tolist()
            ws.update(payload, value_input_option="USER_ENTERED")
            return True
        except Exception as e:
            st.error(f"Error updating Google Sheet '{sheet_name}': {e}")
            st.stop()

    # Local Excel fallback
    init_local_excel()
    all_data = {s: load_sheet(s) for s in SCHEMA_MAP}
    all_data[sheet_name] = clean_df
    for _ in range(5):
        try:
            with pd.ExcelWriter(EXCEL_FALLBACK_FILE, engine="openpyxl") as writer:
                for s_name, s_df in all_data.items():
                    s_df.to_excel(writer, sheet_name=s_name, index=False)
            return True
        except PermissionError:
            pytime.sleep(0.5)
    st.error("⚠️ Local Excel file is open. Please close Excel and retry.")
    st.stop()

def append_row(sheet_name, row_dict):
    cols = SCHEMA_MAP[sheet_name]
    spreadsheet = get_gsheet_spreadsheet()
    if spreadsheet is not None:
        try:
            ws = ensure_worksheet(spreadsheet, sheet_name)
            row_values = [str(row_dict.get(c, "")) for c in cols]
            ws.append_row(row_values, value_input_option="USER_ENTERED")
            return True
        except Exception as e:
            st.error(f"Error saving to Google Sheet '{sheet_name}': {e}")
            st.stop()

    df = load_sheet(sheet_name)
    updated = pd.concat([df, pd.DataFrame([row_dict])], ignore_index=True)
    save_sheet(updated, sheet_name)

def parse_safe_stage_index(raw_val):
    try:
        idx = int(float(str(raw_val).strip()))
    except (ValueError, TypeError):
        idx = 0
    return min(max(0, idx), len(TRACKING_STAGES) - 1)

# ---------------------------------------------------------
# 3. GREETING, ANIMATED WASHING MACHINE, QR & PDF HELPERS
# ---------------------------------------------------------
def get_time_greeting(user_name=None):
    hour = datetime.now().hour
    if 5 <= hour < 12:
        prefix = "Good Morning"
    elif 12 <= hour < 17:
        prefix = "Good Afternoon"
    else:
        prefix = "Good Evening"

    if user_name:
        return f"{prefix}, {user_name}! Your clothes are ready for some care."
    return f"{prefix}! Your clothes are ready for some care."

def render_washing_machine_loader():
    st.markdown('<div class="wm-container"><div class="wm-body"><div class="wm-top-bar"><div class="wm-dot"></div><div class="wm-dot"></div></div><div class="wm-drum"><div class="wm-clothes"></div><div class="wm-clothes-2"></div></div></div><div><div style="font-weight:700; color:#0A2E52; font-size:14px;">WashWave Freshness Engine Active</div><div style="color:#64748B; font-size:12px;">Spinning up clean, crisp fabric care...</div></div></div>', unsafe_allow_html=True)

def validate_mobile(mobile):
    return bool(re.match(r"^(?:\+91|0)?[6-9]\d{9}$", mobile.strip()))

def validate_email(email):
    return bool(re.match(r"^[\w\.-]+@[\w\.-]+\.\w{2,6}$", email.strip()))

def generate_upi_qr(amount_inr, note_ref):
    locked_amount = f"{float(amount_inr):.2f}"
    upi_uri = (
        f"upi://pay?pa={MERCHANT_UPI_ID}"
        f"&pn={MERCHANT_NAME.replace(' ', '%20')}"
        f"&am={locked_amount}"
        f"&cu=INR"
        f"&tn={note_ref}"
    )
    qr = qrcode.QRCode(version=1, box_size=7, border=2)
    qr.add_data(upi_uri)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0A2E52", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

def generate_pdf_invoice(order_row, user_row, items_summary):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    pdf.set_fill_color(10, 46, 82)
    pdf.rect(10, 10, 190, 26, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_xy(15, 14)
    pdf.cell(100, 10, "WashWave", ln=False)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_xy(15, 24)
    pdf.cell(100, 8, "FRESHNESS IN EVERY WAVE", ln=False)

    pdf.set_font("Helvetica", "B", 14)
    pdf.set_xy(130, 16)
    pdf.cell(65, 10, "TAX INVOICE", align="R", ln=True)

    pdf.set_text_color(15, 23, 42)
    pdf.set_xy(10, 44)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(95, 7, f"Order ID: {order_row['OrderID']}", ln=False)
    pdf.cell(95, 7, f"Order Date: {order_row['OrderDate']}", align="R", ln=True)

    pdf.set_font("Helvetica", "", 10)
    pdf.cell(95, 6, f"Customer: {user_row['Name']} ({user_row['CustomerID']})", ln=False)
    pdf.cell(95, 6, f"Delivery Date: {order_row['DeliveryDate']} (Next-Day)", align="R", ln=True)

    pdf.cell(95, 6, f"Mobile: {user_row['Mobile']} | Email: {user_row['Email']}", ln=False)
    pdf.cell(95, 6, f"Payment Status: {order_row['PaymentStatus']}", align="R", ln=True)

    pdf.multi_cell(190, 6, f"Pickup & Delivery Address: {user_row['Address']} ({order_row['Area']})")
    pdf.ln(5)

    pdf.set_fill_color(24, 180, 196)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(50, 9, "Category", border=1, fill=True)
    pdf.cell(45, 9, "Service Type", border=1, fill=True)
    pdf.cell(30, 9, "Qty (KG)", border=1, align="C", fill=True)
    pdf.cell(30, 9, "Rate/KG", border=1, align="R", fill=True)
    pdf.cell(35, 9, "Amount (INR)", border=1, align="R", fill=True, ln=True)

    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Helvetica", "", 10)
    for item in items_summary.split(" | "):
        parts = item.split("::")
        if len(parts) == 5:
            cat_n, srv_n, q_v, r_v, amt_v = parts
            pdf.cell(50, 8, cat_n[:24], border=1)
            pdf.cell(45, 8, srv_n[:22], border=1)
            pdf.cell(30, 8, f"{q_v} kg", border=1, align="C")
            pdf.cell(30, 8, f"Rs. {r_v}", border=1, align="R")
            pdf.cell(35, 8, f"Rs. {amt_v}", border=1, align="R", ln=True)

    pdf.ln(5)
    raw_clean = order_row["OrderAmount"].replace("₹", "").replace(",", "")
    grand_num = float(raw_clean)
    disc_pct = float(order_row["Discount_%"])
    taxable = round(grand_num / 1.18, 2)
    subtotal_val = round(taxable / (1 - (disc_pct / 100.0)), 2) if disc_pct < 100 else taxable
    disc_amt = round(subtotal_val - taxable, 2)
    cgst = round(taxable * 0.09, 2)
    sgst = round(taxable * 0.09, 2)

    totals = [
        ("Item Subtotal:", f"Rs. {subtotal_val:.2f}"),
        ("Doorstep Pickup & Delivery:", "FREE (Rs. 0.00)"),
        (f"Offer Discount ({order_row['OfferApplied']} - {int(disc_pct)}%):", f"- Rs. {disc_amt:.2f}"),
        ("CGST (9%):", f"Rs. {cgst:.2f}"),
        ("SGST (9%):", f"Rs. {sgst:.2f}"),
    ]
    for label, val in totals:
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(145, 7, label, align="R")
        pdf.cell(45, 7, val, align="R", ln=True)

    pdf.set_font("Helvetica", "B", 12)
    pdf.set_fill_color(241, 245, 249)
    pdf.cell(145, 10, "Total Payable Amount:", align="R", fill=True)
    pdf.cell(45, 10, f"Rs. {grand_num:,.2f}", align="R", fill=True, ln=True)

    pdf.ln(8)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(190, 6, "Note: Weight-based items undergo final digital scale verification at the WashWave facility.", align="C", ln=True)
    pdf.cell(190, 6, "Thank you for choosing WashWave - Freshness In Every Wave!", align="C", ln=True)

    return bytes(pdf.output())

# ---------------------------------------------------------
# 4. SESSION STATE INITIALIZATION
# ---------------------------------------------------------
defaults = {
    "page": "Home",
    "area_verified": False,
    "verified_area": "",
    "user": None,
    "cart": [],
    "booking_step": "select",
    "pickup_details": {},
    "applied_coupon": None,
    "last_placed_order": None
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

def go_to(page_name):
    st.session_state.page = page_name
    st.rerun()

# ---------------------------------------------------------
# 5. BRAND HEADER (CRISP LARGE LOGO + GREETING + LOADER)
# ---------------------------------------------------------
def render_brand_header(large_home=False):
    render_washing_machine_loader()
    u_name = st.session_state.user["Name"] if st.session_state.user else None
    st.markdown(f'<div class="welcome-banner">👋 {get_time_greeting(u_name)}</div>', unsafe_allow_html=True)

    logo_w = 240 if large_home else 175
    col_logo, col_text = st.columns([1.6, 4.4])
    with col_logo:
        if os.path.exists(LOGO_FILE):
            st.image(LOGO_FILE, width=logo_w)
        else:
            st.markdown(f'<svg width="{logo_w}" height="{int(logo_w*0.85)}" viewBox="0 0 240 200" xmlns="http://www.w3.org/2000/svg"><circle cx="120" cy="86" r="74" fill="#E0F7FA" stroke="#0A2E52" stroke-width="7"/><path d="M55 100 C78 45, 145 40, 180 85 C155 122, 92 138, 55 100 Z" fill="#18B4C4"/><path d="M92 68 L120 55 L148 68 L138 84 L129 79 L129 108 L111 108 L111 79 L102 84 Z" fill="#8CE051" stroke="#0A2E52" stroke-width="4"/><path d="M120 138 C106 138, 98 148, 120 176 C142 148, 134 138, 120 138 Z" fill="#18B4C4" stroke="#0A2E52" stroke-width="4"/><circle cx="120" cy="150" r="6" fill="#FFFFFF"/></svg>', unsafe_allow_html=True)
    with col_text:
        st.markdown('<div class="brand-title"><span class="brand-wash">Wash</span><span class="brand-wave">Wave</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="brand-tagline">— FRESHNESS IN EVERY WAVE —</div>', unsafe_allow_html=True)
        st.markdown("##### Smart Multi-User Laundry & Fabric Care Dashboard | Free Pickup & Next-Day Delivery")
        if large_home:
            m1, m2, m3 = st.columns(3)
            m1.metric("Delivery Fee", "FREE", "All Orders")
            m2.metric("Turnaround", "Next-Day", "Standard Speed")
            m3.metric("Minimum Order", "1.0 KG", "Transparent Rates")
    st.divider()

with st.sidebar:
    st.markdown("### 🌊 WashWave Menu")
    if st.button("🏠 Home & Area Availability", use_container_width=True):
        go_to("Home")

    if st.session_state.user is None:
        if st.button("🔐 Signup / Login", use_container_width=True):
            go_to("Login")
    else:
        u = st.session_state.user
        st.success(f"👤 **{u['Name']}** (`{u['CustomerID']}`)")
        cart_count = len(st.session_state.cart)
        if st.button(f"🛒 Book Laundry ({cart_count} in Basket)", use_container_width=True):
            go_to("Dashboard")
        if st.button("📍 Order Tracking", use_container_width=True):
            go_to("Tracking")
        if st.button("🧾 PDF Invoices & Payments", use_container_width=True):
            go_to("Invoices")
        if st.button("⭐ Feedback, Rewash & Support", use_container_width=True):
            go_to("Support")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.user = None
            st.session_state.cart = []
            st.session_state.booking_step = "select"
            st.session_state.applied_coupon = None
            st.session_state.last_placed_order = None
            go_to("Home")

    st.divider()
    if st.button("🛠️ Admin Panel", use_container_width=True):
        go_to("Admin")

# ---------------------------------------------------------
# 6. PAGE 1: HOME PAGE
# ---------------------------------------------------------
def page_home():
    render_brand_header(large_home=True)

    tab_services, tab_area = st.tabs([
        "✨ Services Available",
        "📍 Enter Area to Check Availability"
    ])

    with tab_services:
        st.subheader("Our Specialized Fabric Care Services")
        services_info = [
            ("👕 Wash & Fold", "Everyday wear hygienically washed with gentle detergents, tumble-dried, and neatly folded.", "Min 1 kg | Free Delivery"),
            ("👔 Wash & Iron", "Deep wash followed by crisp pressing so your daily outfits arrive wardrobe-ready.", "Min 1 kg | Free Delivery"),
            ("♨️ Ironing", "Precision standard pressing for pre-washed garments with zero scorch guarantee.", "Min 1 kg | Free Delivery"),
            ("💨 Steam Ironing", "High-pressure gentle steam finishing ideal for delicate silk, ethnic, and daily wear.", "Min 1 kg | Free Delivery"),
            ("🧥 Dry Cleaning", "Solvent-based deep stain removal for ethnic wear, daily wear, bags, shoes & bedding.", "Min 1 kg | Free Delivery")
        ]

        cols = st.columns(3)
        for idx, (title, desc, badge) in enumerate(services_info):
            with cols[idx % 3]:
                st.markdown(f'<div class="service-card" style="margin-bottom:16px;"><h4 style="color:#0A2E52; margin-bottom:8px;">{title}</h4><p style="color:#334155; font-size:14px;">{desc}</p><span style="background:#E0F2FE; color:#0A2E52; padding:4px 10px; border-radius:6px; font-weight:700; font-size:12px;">{badge}</span></div>', unsafe_allow_html=True)

        st.divider()
        st.subheader("How WashWave Works in 3 Simple Steps")
        h1, h2, h3 = st.columns(3)
        with h1:
            st.markdown('<div class="how-card"><h3 style="color:#18B4C4;">1. Check Area & Schedule</h3><p style="font-size:14px; color:#334155;">Verify your locality, pick your garment categories, and choose a convenient doorstep pickup slot.</p></div>', unsafe_allow_html=True)
        with h2:
            st.markdown('<div class="how-card"><h3 style="color:#18B4C4;">2. Expert Fabric Care</h3><p style="font-size:14px; color:#334155;">Our specialists weigh, sort, wash, steam-press, and quality-check every item with eco-safe care.</p></div>', unsafe_allow_html=True)
        with h3:
            st.markdown('<div class="how-card"><h3 style="color:#18B4C4;">3. Next-Day Free Delivery</h3><p style="font-size:14px; color:#334155;">Track every stage live and receive crisp, fresh clothes at your doorstep the very next day.</p></div>', unsafe_allow_html=True)

    with tab_area:
        st.subheader("Check Service Availability in Your Area")
        st.write("Enter your locality or PIN code to verify free doorstep pickup & next-day delivery.")

        c1, c2 = st.columns([3, 1])
        with c1:
            area_query = st.text_input("Enter Area or PIN Code", placeholder="e.g., Kalol, Gota, Navrangpura, 382721...")
        with c2:
            st.write("")
            st.write("")
            check_clicked = st.button("Check Availability", type="primary", use_container_width=True)

        if check_clicked:
            clean_area = area_query.strip().lower()
            if not clean_area:
                st.warning("Please enter an area name or PIN code.")
            elif clean_area in SERVICEABLE_AREAS:
                st.session_state.area_verified = True
                st.session_state.verified_area = area_query.strip().title()
                st.success(f"🎉 Great news! WashWave services are available in **{st.session_state.verified_area}** with FREE delivery.")
            else:
                st.session_state.area_verified = False
                st.error(f"😔 Services are not yet active in **{area_query}**. Try Kalol, Gota, Navrangpura, Satellite, or 382721.")

        if st.session_state.area_verified:
            st.info(f"Verified Area: **{st.session_state.verified_area}**")
            if st.button("Proceed to Signup / Login ➡️", type="primary"):
                go_to("Login")

# ---------------------------------------------------------
# 7. PAGE 2: SIGNUP / LOGIN PAGE
# ---------------------------------------------------------
def page_login():
    render_brand_header()
    st.subheader("Customer Signup & Login")

    tab_signup, tab_login = st.tabs(["📝 New Customer Signup", "🔑 Existing Customer Login"])
    users_df = load_sheet("Users")

    with tab_signup:
        with st.form("signup_form"):
            name = st.text_input("Name *", placeholder="Enter your full name")
            mobile = st.text_input("Mobile Number *", placeholder="10-digit mobile number (e.g., 9876543210)")
            email = st.text_input("Email ID *", placeholder="you@example.com")
            address = st.text_area("Full Address *", placeholder="House/Flat No., Society, Landmark, Area, City, PIN")

            submitted = st.form_submit_button("Save & Continue to Booking", type="primary")

            if submitted:
                clean_name = name.strip()
                clean_mob = re.sub(r"^(?:\+91|0)", "", mobile.strip().replace(" ", ""))
                clean_mail = email.strip().lower()
                clean_addr = address.strip()

                if not (clean_name and clean_mob and clean_mail and clean_addr):
                    st.error("All fields (Name, Mobile Number, Email ID, Full Address) are mandatory.")
                elif not validate_mobile(clean_mob):
                    st.error("Invalid Mobile Number! Please enter a standard 10-digit mobile number.")
                elif not validate_email(clean_mail):
                    st.error("Invalid Email ID! Please enter a valid email address.")
                elif not users_df.empty and clean_mob in users_df["Mobile"].astype(str).values:
                    st.error("This Mobile Number is already registered to a previous customer. Please login instead.")
                elif not users_df.empty and clean_mail in users_df["Email"].str.lower().values:
                    st.error("This Email ID is already registered to a previous customer. Please login instead.")
                else:
                    cust_id = f"C{len(users_df) + 21:03d}"
                    new_user = {
                        "CustomerID": cust_id,
                        "Name": clean_name,
                        "Mobile": clean_mob,
                        "Email": clean_mail,
                        "Address": clean_addr,
                        "Area": st.session_state.verified_area or "Gota",
                        "CreatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    append_row("Users", new_user)
                    st.session_state.user = new_user
                    st.session_state.booking_step = "select"
                    go_to("Dashboard")

    with tab_login:
        with st.form("login_form"):
            identifier = st.text_input("Registered Mobile Number or Email ID")
            login_btn = st.form_submit_button("Login", type="primary")

            if login_btn:
                q = re.sub(r"^(?:\+91|0)", "", identifier.strip().lower().replace(" ", ""))
                if users_df.empty:
                    st.error("No customer records found. Please complete Signup first.")
                else:
                    match = users_df[
                        (users_df["Mobile"].astype(str) == q) |
                        (users_df["Email"].str.lower() == identifier.strip().lower())
                    ]
                    if not match.empty:
                        st.session_state.user = match.iloc[0].to_dict()
                        st.session_state.booking_step = "select"
                        go_to("Dashboard")
                    else:
                        st.error("No customer found with those details.")

# ---------------------------------------------------------
# 8. PAGE 3: MAIN INTERFACE (PILL FILTERS + MULTI-CATEGORY ADD + ORDER SUMMARY)
# ---------------------------------------------------------
def page_dashboard():
    render_brand_header()
    user = st.session_state.user
    if not user:
        go_to("Login")
        return

    if st.session_state.booking_step == "select":
        left_catalog, right_summary = st.columns([1.65, 1.0], gap="large")

        with left_catalog:
            st.subheader("1. Select Garment Categories, Service & KG")
            st.caption("🚚 **FREE Doorstep Pickup & Delivery** • ⏱️ **Next-Day Delivery** • ⚖️ **Minimum 1.0 kg per line item**")

            st.markdown("**Service type for adding items**")
            service_options = list(SERVICE_MULTIPLIERS.keys())
            active_service = st.pills(
                "Service type for adding items",
                options=service_options,
                default="Wash & Fold",
                selection_mode="single",
                label_visibility="collapsed",
                key="service_pill_selector"
            )
            if not active_service:
                active_service = "Wash & Fold"

            st.markdown("**Filter categories**")
            all_cat_names = list(CATEGORY_CATALOG.keys())
            filter_options = ["All"] + all_cat_names
            selected_pills = st.pills(
                "Filter categories",
                options=filter_options,
                default=["All"],
                selection_mode="multi",
                label_visibility="collapsed",
                key="category_filter_pills"
            )

            if not selected_pills or ("All" in selected_pills and len(selected_pills) == 1):
                visible_categories = all_cat_names
            else:
                chosen = [c for c in selected_pills if c != "All"]
                visible_categories = chosen if chosen else all_cat_names

            st.write("")
            mult = SERVICE_MULTIPLIERS[active_service]

            for cat_name in visible_categories:
                meta = CATEGORY_CATALOG[cat_name]
                rate_per_kg = round(meta["base_rate"] * mult, 2)
                cost_per_kg = round(meta["cost_per_kg"] * mult, 2)

                with st.container(border=True):
                    c_img, c_info, c_qty, c_add = st.columns([1.1, 2.6, 1.5, 1.1], vertical_alignment="center")
                    with c_img:
                        st.markdown(f'<div class="sketch-thumb">{meta["sketch_svg"]}</div>', unsafe_allow_html=True)
                    with c_info:
                        st.markdown(f'<div class="row-cat-title">{cat_name}</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="row-cat-desc">{meta["desc"]}</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="row-cat-rate">₹{rate_per_kg:.2f}/kg ({active_service})</div>', unsafe_allow_html=True)
                    with c_qty:
                        qty_val = st.number_input(
                            f"KG for {cat_name}",
                            min_value=1.0,
                            max_value=500.0,
                            value=1.0,
                            step=0.5,
                            label_visibility="collapsed",
                            key=f"row_qty_{cat_name}"
                        )
                    with c_add:
                        if st.button("Add", key=f"row_add_{cat_name}", type="primary", use_container_width=True):
                            merged = False
                            for existing in st.session_state.cart:
                                if existing["category"] == cat_name and existing["service"] == active_service:
                                    existing["qty_kg"] = round(existing["qty_kg"] + qty_val, 2)
                                    existing["line_total"] = round(existing["qty_kg"] * existing["rate_per_kg"], 2)
                                    merged = True
                                    break
                            if not merged:
                                st.session_state.cart.append({
                                    "category": cat_name,
                                    "service": active_service,
                                    "qty_kg": qty_val,
                                    "rate_per_kg": rate_per_kg,
                                    "cost_per_kg": cost_per_kg,
                                    "line_total": round(rate_per_kg * qty_val, 2)
                                })
                            st.rerun()

            st.divider()
            st.markdown("#### 2. Confirm Pickup Details")
            saved_p = st.session_state.pickup_details
            default_p_date = saved_p.get("pickup_date", datetime.now().date())
            slots = ["08:00 AM - 10:00 AM", "10:00 AM - 01:00 PM", "02:00 PM - 05:00 PM", "05:00 PM - 08:00 PM"]
            default_slot_idx = slots.index(saved_p["pickup_slot"]) if saved_p.get("pickup_slot") in slots else 0

            p1, p2 = st.columns(2)
            with p1:
                pickup_date = st.date_input("Pickup Date *", min_value=datetime.now().date(), value=default_p_date)
            with p2:
                pickup_slot = st.selectbox("Pickup Time Slot *", slots, index=default_slot_idx)

            next_day_est = (pickup_date + timedelta(days=1)).strftime("%Y-%m-%d")
            st.success(f"🚚 **Free Delivery** | **Next-Day Delivery Date: {next_day_est}**")

        with right_summary:
            st.subheader("Order Summary")
            st.markdown('<div class="price-box">', unsafe_allow_html=True)
            if not st.session_state.cart:
                st.info("Your basket is empty. Click **Add** on any category card to start.")
            else:
                cart_subtotal = 0.0
                total_weight = 0.0
                for i, item in enumerate(st.session_state.cart):
                    c_item, c_del = st.columns([4.2, 0.8], vertical_alignment="center")
                    with c_item:
                        st.markdown(
                            f"**{item['category']}** • *{item['service']}*\n\n"
                            f"{item['qty_kg']} kg × ₹{item['rate_per_kg']:.2f}/kg = **₹{item['line_total']:.2f}**"
                        )
                    with c_del:
                        if st.button("✕", key=f"del_cart_{i}", help="Remove item"):
                            st.session_state.cart.pop(i)
                            st.rerun()
                    cart_subtotal += item["line_total"]
                    total_weight += item["qty_kg"]
                    st.divider()

                st.write(f"**Selected Categories:** {len(st.session_state.cart)} item(s) ({total_weight:.1f} kg)")
                st.write(f"**Subtotal:** ₹{cart_subtotal:.2f}")
                st.write("**Pickup & Next-Day Delivery:** `FREE (₹0.00)`")

                if st.button("Confirm Pickup Details & Proceed ➡️", type="primary", use_container_width=True):
                    st.session_state.pickup_details = {
                        "pickup_date": pickup_date,
                        "pickup_slot": pickup_slot,
                        "delivery_date": next_day_est
                    }
                    st.session_state.last_placed_order = None
                    st.session_state.booking_step = "checkout"
                    st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    # -----------------------------------------------------
    # STEP 2: PROMO CODES, PAYMENT & CELEBRATION ANIMATION
    # -----------------------------------------------------
    elif st.session_state.booking_step == "checkout":
        st.subheader("Step 2: Apply Promo Offer & Complete Payment")

        if st.session_state.last_placed_order:
            placed = st.session_state.last_placed_order
            st.balloons()
            st.markdown(f'<div class="success-card"><div class="checkmark-circle">✓</div><h2 style="color:#166534; margin-bottom:6px;">Your laundry journey has started!</h2><p style="font-size:16px; color:#0F172A; margin-bottom:4px;">Order <b>#{placed["order_id"]}</b> has been confirmed for pickup on <b>{placed["pickup_date"]}</b>.</p><p style="font-size:15px; color:#0A2E52;">Delivery Handover OTP: <span style="background:#DCFCE7; padding:4px 10px; border-radius:6px; font-weight:800;">{placed["otp"]}</span></p></div>', unsafe_allow_html=True)

            c_nav1, c_nav2 = st.columns(2)
            with c_nav1:
                if st.button("📍 Track Order Live", type="primary", use_container_width=True):
                    st.session_state.last_placed_order = None
                    st.session_state.booking_step = "select"
                    go_to("Tracking")
            with c_nav2:
                if st.button("🧺 Book Another Order", use_container_width=True):
                    st.session_state.last_placed_order = None
                    st.session_state.booking_step = "select"
                    st.rerun()
            return

        if st.button("⬅️ Edit Cart Items or Pickup Details"):
            st.session_state.booking_step = "select"
            st.rerun()

        p_info = st.session_state.pickup_details
        cart_items = st.session_state.cart
        if not cart_items:
            st.session_state.booking_step = "select"
            st.rerun()

        left_rev, right_pay = st.columns([1.2, 1.0])

        subtotal = sum(item["line_total"] for item in cart_items)
        total_qty = sum(item["qty_kg"] for item in cart_items)
        total_var_cost = sum(round(item["cost_per_kg"] * item["qty_kg"], 2) for item in cart_items)

        discount_pct = 0.0
        offer_applied = "No Offer"
        if st.session_state.applied_coupon:
            code = st.session_state.applied_coupon
            c_meta = COUPONS[code]
            if subtotal >= c_meta["min_order"]:
                discount_pct = float(c_meta["pct"])
                offer_applied = code

        discount_amt = round(subtotal * (discount_pct / 100.0), 2)
        taxable_amt = max(0.0, subtotal - discount_amt)
        cgst = round(taxable_amt * 0.09, 2)
        sgst = round(taxable_amt * 0.09, 2)
        grand_total = round(taxable_amt + cgst + sgst, 2)
        gross_profit = round(taxable_amt - total_var_cost, 2)

        with left_rev:
            st.markdown("#### 📋 Saved Pickup & Order Summary")
            st.markdown('<div class="price-box">', unsafe_allow_html=True)
            st.write(f"**Customer:** {user['Name']} (`{user['CustomerID']}`) | **Area:** {user['Area']}")
            st.write(f"**Pickup Date & Slot:** {p_info['pickup_date']} ({p_info['pickup_slot']})")
            st.write(f"**Delivery:** Free Next-Day Delivery (**{p_info['delivery_date']}**)")
            st.divider()

            for item in cart_items:
                st.write(f"• **{item['category']}** ({item['service']}): {item['qty_kg']} kg @ ₹{item['rate_per_kg']:.2f}/kg = **₹{item['line_total']:.2f}**")

            st.divider()
            st.write(f"**Subtotal ({total_qty:.1f} kg):** ₹{subtotal:.2f}")
            st.write("**Delivery Fee:** FREE (₹0.00)")
            if discount_pct > 0:
                st.write(f"**Promo Discount ({offer_applied} - {int(discount_pct)}%):** - ₹{discount_amt:.2f}")
            st.write(f"**CGST (9%):** ₹{cgst:.2f}")
            st.write(f"**SGST (9%):** ₹{sgst:.2f}")
            st.markdown(f"### Total Payable Amount: `₹{grand_total:.2f}`")
            st.caption("⚠️ Final weight confirmation will be updated after facility scale inspection.")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown("#### 🎟️ Apply Promo Code")
            with st.expander("View Available Promo Offers"):
                for c_key, c_val in COUPONS.items():
                    st.write(f"**`{c_key}`** — {c_val['desc']} (Min order ₹{c_val['min_order']}, Limit: {c_val['limit']})")

            pc1, pc2 = st.columns([2.5, 1])
            with pc1:
                promo_in = st.text_input("Promo Code", placeholder="e.g., WAVEFIRST")
            with pc2:
                st.write("")
                st.write("")
                if st.button("Apply Offer", use_container_width=True):
                    c_up = promo_in.strip().upper()
                    if c_up not in COUPONS:
                        st.error("Invalid promo code.")
                    elif subtotal < COUPONS[c_up]["min_order"]:
                        st.error(f"Minimum order of ₹{COUPONS[c_up]['min_order']} required.")
                    else:
                        orders_df = load_sheet("Orders")
                        used = 0
                        if not orders_df.empty:
                            used = len(orders_df[(orders_df["CustomerID"] == user["CustomerID"]) & (orders_df["OfferApplied"] == c_up)])
                        if used >= COUPONS[c_up]["limit"]:
                            st.error("Usage limit reached for this promo code.")
                        else:
                            st.session_state.applied_coupon = c_up
                            st.rerun()

        with right_pay:
            st.markdown("#### 💳 Payment Options")
            st.markdown('<div class="price-box">', unsafe_allow_html=True)
            pay_choice = st.radio("Choose Payment Method", [
                "Online Payment via UPI QR Code",
                "Cash on Delivery (COD)"
            ])

            if "UPI" in pay_choice:
                st.write(f"**Bill Amount:** `₹{grand_total:.2f}` | **UPI ID:** `{MERCHANT_UPI_ID}`")
                qr_bytes = generate_upi_qr(grand_total, f"WW-{user['CustomerID']}")
                st.image(qr_bytes, caption="Scan with any UPI app to pay", width=220)
                pay_status = "Paid"
                pay_short = "UPI QR"
            else:
                st.info("Pay via Cash or UPI at your doorstep upon delivery.")
                pay_status = "Pending"
                pay_short = "COD"

            st.divider()
            if st.button("✅ Place Order", type="primary", use_container_width=True):
                orders_df = load_sheet("Orders")
                next_order_num = 1001 + len(orders_df)
                order_id = str(next_order_num)
                otp_code = str(random.randint(1000, 9999))

                primary_service = cart_items[0]["service"] if len(cart_items) == 1 else "Multi-Service (" + ", ".join(sorted(set(i["service"] for i in cart_items))) + ")"
                primary_category = cart_items[0]["category"] if len(cart_items) == 1 else ", ".join(sorted(set(i["category"] for i in cart_items)))
                avg_price_per_kg = round(subtotal / total_qty, 2)
                avg_cost_per_kg = round(total_var_cost / total_qty, 2)

                excel_order_row = {
                    "OrderID": order_id,
                    "OrderDate": str(p_info["pickup_date"]),
                    "CustomerID": user["CustomerID"],
                    "ServiceName": primary_service,
                    "Category": primary_category,
                    "Area": user["Area"],
                    "Quantity_KG": f"{total_qty:.1f}",
                    "Price_Per_KG": f"₹{avg_price_per_kg:.0f}",
                    "Discount_%": f"{int(discount_pct)}",
                    "Cost_Per_KG": f"₹{avg_cost_per_kg:.0f}",
                    "OrderAmount": f"₹{grand_total:,.2f}",
                    "VariableCost": f"₹{total_var_cost:,.0f}",
                    "GrossProfit": f"₹{gross_profit:,.0f}",
                    "OrderStatus": "In Progress",
                    "PickupType": "Doorstep Pickup & Delivery",
                    "OfferApplied": offer_applied,
                    "DeliveryDate": str(p_info["delivery_date"]),
                    "PaymentStatus": pay_status
                }
                append_row("Orders", excel_order_row)

                items_serialized = " | ".join([
                    f"{it['category']}::{it['service']}::{it['qty_kg']}::{it['rate_per_kg']:.2f}::{it['line_total']:.2f}"
                    for it in cart_items
                ])
                append_row("OrderMeta", {
                    "OrderID": order_id,
                    "CustomerID": user["CustomerID"],
                    "ItemsJSON": items_serialized,
                    "PickupSlot": p_info["pickup_slot"],
                    "StageIndex": "0",
                    "DeliveryOTP": otp_code,
                    "PaymentMethod": pay_short
                })

                st.session_state.cart = []
                st.session_state.applied_coupon = None
                st.session_state.last_placed_order = {
                    "order_id": order_id,
                    "pickup_date": str(p_info["pickup_date"]),
                    "otp": otp_code
                }
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# 9. PAGE 4: 5-STAGE TIMELINE ORDER TRACKING
# ---------------------------------------------------------
def page_tracking():
    render_brand_header()
    user = st.session_state.user
    if not user:
        go_to("Login")
        return

    st.subheader("📍 Order Tracking Timeline")
    orders_df = load_sheet("Orders")
    meta_df = load_sheet("OrderMeta")

    my_orders = orders_df[orders_df["CustomerID"] == user["CustomerID"]] if not orders_df.empty else pd.DataFrame()
    if my_orders.empty:
        st.info("No orders placed yet. Book your first laundry pickup from the dashboard!")
        return

    selected_oid = st.selectbox("Select Order ID", my_orders["OrderID"].tolist()[::-1])
    ord_row = my_orders[my_orders["OrderID"] == selected_oid].iloc[0]
    meta_match = meta_df[meta_df["OrderID"] == selected_oid]

    raw_stage = meta_match.iloc[0]["StageIndex"] if not meta_match.empty else "0"
    stage_idx = parse_safe_stage_index(raw_stage)
    otp_val = meta_match.iloc[0]["DeliveryOTP"] if not meta_match.empty else "----"

    c1, c2, c3 = st.columns(3)
    c1.metric("Current Stage", TRACKING_STAGES[stage_idx])
    c2.metric("Next-Day Delivery Date", ord_row["DeliveryDate"])
    c3.metric("Delivery Handover OTP", otp_val)

    st.progress((stage_idx + 1) / len(TRACKING_STAGES))

    timeline_html = '<div class="timeline-wrap">'
    for i, label in enumerate(TRACKING_STAGES):
        if i < stage_idx:
            circle_cls = "t-circle-done"
            icon = "✓"
        elif i == stage_idx:
            circle_cls = "t-circle-active"
            icon = str(i + 1)
        else:
            circle_cls = "t-circle-pending"
            icon = str(i + 1)
        timeline_html += f'<div class="timeline-step"><div class="{circle_cls}">{icon}</div><div class="t-label">{label}</div></div>'
    timeline_html += '</div>'
    st.markdown(timeline_html, unsafe_allow_html=True)

# ---------------------------------------------------------
# 10. PAGE 5: DOWNLOADABLE PDF INVOICES & PAYMENT HISTORY
# ---------------------------------------------------------
def page_invoices():
    render_brand_header()
    user = st.session_state.user
    if not user:
        go_to("Login")
        return

    st.subheader("🧾 PDF Tax Invoices & Payment History")
    orders_df = load_sheet("Orders")
    meta_df = load_sheet("OrderMeta")

    my_orders = orders_df[orders_df["CustomerID"] == user["CustomerID"]] if not orders_df.empty else pd.DataFrame()
    if my_orders.empty:
        st.info("No orders or invoices available yet.")
        return

    inv_oid = st.selectbox("Select Order ID to Download PDF Invoice", my_orders["OrderID"].tolist()[::-1])
    ord_row = my_orders[my_orders["OrderID"] == inv_oid].iloc[0].to_dict()
    meta_match = meta_df[meta_df["OrderID"] == inv_oid]

    items_str = meta_match.iloc[0]["ItemsJSON"] if not meta_match.empty else f"{ord_row['Category']}::{ord_row['ServiceName']}::{ord_row['Quantity_KG']}::{ord_row['Price_Per_KG'].replace('₹','')}::{ord_row['OrderAmount'].replace('₹','')}"
    pdf_bytes = generate_pdf_invoice(ord_row, user, items_str)

    st.download_button(
        label=f"📥 Download Official PDF Invoice (Order #{inv_oid})",
        data=pdf_bytes,
        file_name=f"WashWave_Invoice_{inv_oid}.pdf",
        mime="application/pdf",
        type="primary"
    )

    st.divider()
    st.subheader("Complete Order & Payment History")
    display_cols = ["OrderID", "OrderDate", "ServiceName", "Category", "Quantity_KG", "OrderAmount", "OfferApplied", "DeliveryDate", "PaymentStatus", "OrderStatus"]
    st.dataframe(my_orders[display_cols], use_container_width=True)

# ---------------------------------------------------------
# 11. PAGE 6: POST-DELIVERY FEEDBACK, REWASH & SUPPORT
# ---------------------------------------------------------
def page_support():
    render_brand_header()
    user = st.session_state.user
    if not user:
        go_to("Login")
        return

    st.subheader("⭐ Post-Delivery Feedback, Rewash Requests & Support")
    orders_df = load_sheet("Orders")
    meta_df = load_sheet("OrderMeta")

    my_orders = orders_df[orders_df["CustomerID"] == user["CustomerID"]] if not orders_df.empty else pd.DataFrame()
    delivered_orders = []

    if not my_orders.empty:
        for _, row in my_orders.iterrows():
            oid = row["OrderID"]
            m_row = meta_df[meta_df["OrderID"] == oid]
            s_idx = parse_safe_stage_index(m_row.iloc[0]["StageIndex"]) if not m_row.empty else 0
            if s_idx == len(TRACKING_STAGES) - 1 or row["OrderStatus"] == "Completed":
                delivered_orders.append(oid)

    if not delivered_orders:
        st.warning("🔒 **Post-Delivery Feedback, Rewash Requests & Support** becomes available once your order tracking stage reaches **Delivered**.")
    else:
        with st.form("post_delivery_form"):
            ref_oid = st.selectbox("Select Delivered Order ID *", delivered_orders)
            req_type = st.selectbox("Request Type *", [
                "Post-Delivery Rating & Review",
                "Free Rewash Request",
                "Customer Support Ticket"
            ])
            rating = st.slider("Rate Your WashWave Experience (1 to 5 Stars)", 1, 5, 5)
            comments = st.text_area("Share your review, rewash item details, or support query *")
            submit_fb = st.form_submit_button("Submit Request", type="primary")

            if submit_fb:
                if not comments.strip():
                    st.error("Please enter your comments before submitting.")
                else:
                    fb_df = load_sheet("Feedback_Support")
                    tid = f"TKT-{len(fb_df) + 101}"
                    append_row("Feedback_Support", {
                        "TicketID": tid,
                        "OrderID": ref_oid,
                        "CustomerID": user["CustomerID"],
                        "Type": req_type,
                        "Rating": str(rating),
                        "Comments": comments.strip(),
                        "Status": "Open",
                        "CreatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })
                    st.success(f"Thank you! Your request has been logged under Ticket **{tid}**.")

    fb_df = load_sheet("Feedback_Support")
    my_fb = fb_df[fb_df["CustomerID"] == user["CustomerID"]] if not fb_df.empty else pd.DataFrame()
    if not my_fb.empty:
        st.divider()
        st.subheader("Your Submitted Feedback & Support Tickets")
        st.dataframe(my_fb, use_container_width=True)

# ---------------------------------------------------------
# 12. PAGE 7: ADMIN PANEL (GOOGLE SHEETS LIVE + EXCEL EXPORT)
# ---------------------------------------------------------
def page_admin():
    render_brand_header()
    st.subheader("🛠️ WashWave Admin & Operations Panel")

    pwd = st.text_input("Enter Admin Password", type="password", placeholder="Default: washwave123")
    if pwd != "washwave123":
        if pwd:
            st.error("Incorrect password.")
        return

    if get_gsheet_spreadsheet() is not None:
        st.success("🟢 Connected to Live Google Sheets Cloud Database")
    else:
        pass
        #st.info("🟡 Running on Local Excel Mode (Configure Streamlit Secrets to sync with Google Sheets)")

    orders_df = load_sheet("Orders")
    users_df = load_sheet("Users")
    meta_df = load_sheet("OrderMeta")
    fb_df = load_sheet("Feedback_Support")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Customers", len(users_df))
    m2.metric("Total Orders", len(orders_df))
    m3.metric("Delivered Orders", len(orders_df[orders_df["OrderStatus"] == "Completed"]) if not orders_df.empty else 0)
    m4.metric("Feedback / Support Tickets", len(fb_df))

    export_buf = io.BytesIO()
    with pd.ExcelWriter(export_buf, engine="openpyxl") as writer:
        orders_df[ORDERS_COLUMNS].to_excel(writer, sheet_name="Orders_Export", index=False)
        users_df.to_excel(writer, sheet_name="Customers", index=False)
        fb_df.to_excel(writer, sheet_name="Feedback_Support", index=False)

    st.download_button(
        label="📥 Export Orders Excel (Exact Custom Format)",
        data=export_buf.getvalue(),
        file_name=f"WashWave_Orders_Export_{datetime.now().strftime('%Y%m%d')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary"
    )

    tab_ops, tab_excel, tab_cust, tab_fb = st.tabs([
        "🚚 Update Order Tracking Stage",
        "📊 Master Orders Table (Your Excel Schema)",
        "👥 Customer Directory",
        "🎫 Post-Delivery Feedback & Tickets"
    ])

    with tab_ops:
        if orders_df.empty:
            st.info("No orders available yet.")
        else:
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                sel_oid = st.selectbox("Select OrderID", orders_df["OrderID"].tolist())
            m_idx = meta_df[meta_df["OrderID"] == sel_oid]
            raw_s = m_idx.iloc[0]["StageIndex"] if not m_idx.empty else "0"
            curr_s = parse_safe_stage_index(raw_s)

            curr_pay = orders_df.loc[orders_df["OrderID"] == sel_oid, "PaymentStatus"].iloc[0]
            pay_options = ["Paid", "Pending"]
            pay_idx = pay_options.index(curr_pay) if curr_pay in pay_options else 0

            with c2:
                new_stage_label = st.selectbox("Tracking Stage", TRACKING_STAGES, index=curr_s)
            with c3:
                new_pay = st.selectbox("PaymentStatus", pay_options, index=pay_idx)
            with c4:
                st.write("")
                st.write("")
                if st.button("Save Status", type="primary", use_container_width=True):
                    new_s_idx = TRACKING_STAGES.index(new_stage_label)
                    is_delivered = (new_s_idx == len(TRACKING_STAGES) - 1)
                    ord_stat = "Completed" if is_delivered else "In Progress"

                    orders_df.loc[orders_df["OrderID"] == sel_oid, "OrderStatus"] = ord_stat
                    orders_df.loc[orders_df["OrderID"] == sel_oid, "PaymentStatus"] = new_pay
                    save_sheet(orders_df, "Orders")

                    if not m_idx.empty:
                        meta_df.loc[meta_df["OrderID"] == sel_oid, "StageIndex"] = str(new_s_idx)
                        save_sheet(meta_df, "OrderMeta")
                    else:
                        cust_id_val = orders_df.loc[orders_df["OrderID"] == sel_oid, "CustomerID"].iloc[0]
                        append_row("OrderMeta", {
                            "OrderID": sel_oid,
                            "CustomerID": cust_id_val,
                            "ItemsJSON": "",
                            "PickupSlot": "10:00 AM - 01:00 PM",
                            "StageIndex": str(new_s_idx),
                            "DeliveryOTP": str(random.randint(1000, 9999)),
                            "PaymentMethod": "UPI QR" if new_pay == "Paid" else "COD"
                        })

                    st.success(f"Order #{sel_oid} updated to **{new_stage_label}** (OrderStatus: {ord_stat}).")
                    st.rerun()

    with tab_excel:
        st.dataframe(orders_df[ORDERS_COLUMNS], use_container_width=True)

    with tab_cust:
        st.dataframe(users_df, use_container_width=True)

    with tab_fb:
        st.dataframe(fb_df, use_container_width=True)

# ---------------------------------------------------------
# 13. MAIN ROUTER
# ---------------------------------------------------------
routes = {
    "Home": page_home,
    "Login": page_login,
    "Dashboard": page_dashboard,
    "Tracking": page_tracking,
    "Invoices": page_invoices,
    "Support": page_support,
    "Admin": page_admin
}
routes.get(st.session_state.page, page_home)()
