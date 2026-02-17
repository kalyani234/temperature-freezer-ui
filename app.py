import streamlit as st
import sqlite3
import json
from datetime import datetime
import openai

# ------------------- OpenAI Setup -------------------
# Set your API key in Streamlit secrets (.streamlit/secrets.toml):
# OPENAI_API_KEY="sk-xxxxxxxxxxxxxxxxxx"
openai.api_key = st.secrets["OPENAI_API_KEY"]

# ------------------- Database Setup -------------------
DB_PATH = "records.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                raw_text TEXT NOT NULL,
                structured_json TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)
        conn.commit()

def save_record(raw_text: str, structured: dict):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    structured["timestamp"] = timestamp
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO records (raw_text, structured_json, timestamp) VALUES (?, ?, ?)",
            (raw_text, json.dumps(structured), timestamp)
        )
        conn.commit()

@st.cache_data(ttl=15)
def load_records():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT id, raw_text, structured_json, timestamp FROM records ORDER BY id DESC"
        )
        return cursor.fetchall()

# ------------------- LLM Parsing Function -------------------
def parse_with_llm(text: str) -> dict | None:
    prompt = f"""
You are a precise temperature logger.
Extract all fridge and freezer temperatures and the overall status from the message.

Return **ONLY valid JSON** — no extra text, no markdown, nothing else.

Schema:
{{
  "fridges": {{"fridge_1": number, "fridge_2": number, ...}},
  "freezers": {{"freezer_1": number, "freezer_2": number, ...}},
  "status": "OK" | "ALERT" | "UNKNOWN",
  "notes": "short optional explanation or extra info"
}}

Rules for status:
- If any temperature is above/below safe range OR message mentions 'minor issue', 'alert', 'problem', set status = "ALERT"
- If no temperatures or issues mentioned, set status = "UNKNOWN"
- Otherwise, set status = "OK"

If no temperatures are found:
{{"fridges":{{}}, "freezers":{{}}, "status": "UNKNOWN", "notes": "No temperature data detected"}}

Input text:
{text}
"""
    try:
        response = openai.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800
        )
        content = response.choices[0].message.content.strip()
        parsed = json.loads(content)
        return parsed
    except Exception as e:
        st.error(f"LLM parsing failed: {str(e)}")
        return None

# ------------------- Streamlit UI -------------------
st.set_page_config(page_title="Temperature Parser", page_icon="🌡️", layout="wide")
st.title("🌡️ Temperature Monitoring Parser")
st.caption("Paste raw temperature readings → AI extracts structured data → saved to SQLite")

# Initialize DB
init_db()

# Initialize session state
if "input_text" not in st.session_state:
    st.session_state.input_text = ""

# ------------------- Callback for Button -------------------
def parse_and_save():
    text = st.session_state.input_text.strip()
    if not text:
        st.warning("Please enter some text first.")
        return

    with st.spinner("Extracting with AI..."):
        result = parse_with_llm(text)
        if result:
            save_record(text, result)
            st.success("Parsed and saved successfully!")
            # Clear input safely
            st.session_state.input_text = ""
            # Clear cache to reload records
            st.cache_data.clear()
            # No need to rerun — Streamlit will auto-update the dashboard
        else:
            st.warning("Could not parse the text. Try rephrasing or check API status.")

# ------------------- Input Area -------------------
st.text_area(
    "Paste monitoring message",
    value=st.session_state.input_text,
    placeholder="Examples:\nFridge 1 is 5 degrees, freezer 1 minus 18, all good",
    height=140,
    key="input_text"
)

st.button("Parse & Save", on_click=parse_and_save)

st.divider()
st.header("📋 Stored Records")

records = load_records()
if records:
    for rid, raw, json_str, ts in records:
        with st.expander(f"Record #{rid} — {ts}", expanded=False):
            st.markdown("**Raw input**")
            st.code(raw, language="text")
            try:
                data = json.loads(json_str)
                st.markdown("**Extracted data**")
                st.json(data)
            except json.JSONDecodeError:
                st.error("Stored JSON appears corrupted")
            st.caption(f"Recorded: {ts}")
else:
    st.info("No records yet. Submit your first reading above.")

st.caption("Streamlit + SQLite + OpenAI • Last updated Feb 2026")
