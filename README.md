README.md
# 🌡️ Temperature Monitoring Parser (Freezer & Fridge UI)

A Streamlit app that converts raw temperature messages from fridges and freezers into structured JSON, stores them in SQLite, and shows a live dashboard. Powered by OpenAI for accurate parsing.

---

## **Demo**

Once deployed on Streamlit Cloud, you can access your app via a public URL.

---

## **Features**

- Paste raw messages like:


Fridge 1: 4°C, Fridge 2: 6.2°C, Freezer 1: -19°C, Freezer 2: -20°C, minor issues

- AI extracts structured JSON:
- Fridges and freezers temperatures
- Status: `OK` / `ALERT` / `UNKNOWN`
- Optional notes
- Saves records in **SQLite**
- Live dashboard to view all submissions
- Secure handling of **OpenAI API key** using Streamlit secrets

---

### Output
<img width="551" height="561" alt="Screenshot 2026-02-17 at 5 38 51 PM" src="https://github.com/user-attachments/assets/58febe1f-f8c1-4ab4-af6f-1c573ee01558" />

--- 
## **Installation / Local Development**

1. **Clone the repo**
```bash
git clone https://github.com/kalyani234/temperature-freezer-ui.git
cd temperature-freezer-ui
```

Create a virtual environment
```
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate      # Windows
```

Install dependencies
```
pip install -r requirements.txt
```

Set OpenAI API key locally
Create .streamlit/secrets.toml:

```OPENAI_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxx"```


Add .streamlit/secrets.toml and venv/ to .gitignore so the key is never pushed to GitHub.

Run the app

```streamlit run app.py```

### Usage Examples
Raw Input	Parsed JSON
* Fridge 1 is 5°C, freezer 1 minus 18°C, all good	{"fridges":{"fridge_1":5},"freezers":{"freezer_1":-18},"status":"OK","notes":""}
* Fridge 2 is 6°C, freezer main -20°C, minor alert	{"fridges":{"fridge_2":6},"freezers":{"freezer_1":-20},"status":"ALERT","notes":"Minor alert"}
* All equipment running normally	{"fridges":{},"freezers":{},"status":"UNKNOWN","notes":"No temperature data detected"}
Deployment on Streamlit Cloud

### Push your repo to GitHub.

 * Go to Streamlit Cloud
 → New app.

* Select repository, branch (main), and file (app.py).

Add OpenAI API key in Settings → Secrets:

```OPENAI_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxx"```


Click Deploy.

Folder Structure
```
temperature-parser-app/
├─ app.py
├─ requirements.txt
├─ records.db            # SQLite database (optional)
├─ .streamlit/
│  └─ secrets.toml       # contains OPENAI_API_KEY
├─ .gitignore
└─ venv/                 # virtual environment (ignored)
```

### Dependencies

* Python 3.11+
* Streamlit
* OpenAI Python SDK
* SQLite (built-in)

### Security Notes

* Never commit your OpenAI key to GitHub.
* Use Streamlit Secrets (.streamlit/secrets.toml) locally and Cloud Secrets for deployment.

### License

MIT License
