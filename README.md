
# 📊 ADB Calculator – PDF Statement Analyzer

Upload a bank statement **PDF** and instantly compute:

- Daily closing balances
- Monthly Average Daily Balance (ADB)
- Export as CSV
- Line chart of daily balances

## 🚀 Run Locally

```bash
pip install -r requirements.txt
streamlit run adb_app.py
```

## ☁️ Deploy on Streamlit Cloud

1. Push this folder to **https://github.com/GOGONAGE/adb-calculator**
2. Open https://streamlit.io/cloud → **Create App**
3. Select repo `GOGONAGE/adb-calculator`, file **`adb_app.py`**
4. Deploy. Done!

## Notes
- Works best with text-based PDFs. For scanned PDFs, enable OCR (e.g., Tesseract) and pre-process.
