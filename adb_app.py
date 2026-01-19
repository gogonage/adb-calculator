import streamlit as st
import pdfplumber
import re
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="ADB Calculator", page_icon="📊", layout="wide")
st.title("📊 ADB Calculator – PDF Upload Tool")
st.write("Upload your bank statement PDF to automatically calculate Daily & Monthly ADB.")

uploaded = st.file_uploader("Upload PDF Statement", type=["pdf"]) 

DATE_PATTERNS = ["%d/%m/%y", "%d/%m/%Y"]

@st.cache_data(show_spinner=False)
def extract_balances(pdf_bytes: bytes):
    balances = {}
    current_date = None
    with pdfplumber.open(pdf_bytes) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            for line in text.split("\n"):
                m = re.match(r"(\d{2}/\d{2}/\d{2,4})", line)
                if m:
                    raw_date = m.group(1)
                    parsed = None
                    for fmt in DATE_PATTERNS:
                        try:
                            parsed = datetime.strptime(raw_date, fmt)
                            break
                        except ValueError:
                            continue
                    if parsed:
                        current_date = parsed
                    else:
                        continue
                nums = re.findall(r"\d{1,3}(?:,\d{3})*(?:\.\d+)?", line)
                if nums and current_date:
                    bal = float(nums[-1].replace(",", ""))
                    balances[current_date] = bal  # last occurrence per date becomes closing
    return dict(sorted(balances.items()))

@st.cache_data(show_spinner=False)
def fill_daily_series(balances: dict):
    if not balances:
        return {}
    dates = sorted(balances.keys())
    start, end = dates[0], dates[-1]
    daily = {}
    last = None
    d = start
    while d <= end:
        if d in balances:
            last = balances[d]
        if last is not None:
            daily[d] = last
        d += timedelta(days=1)
    return daily

if uploaded:
    st.info("Processing your PDF… This may take a few seconds.")
    balances = extract_balances(uploaded)
    daily = fill_daily_series(balances)

    if not daily:
        st.error("No usable balance data found in the PDF.")
        st.stop()

    df = pd.DataFrame({"Date": list(daily.keys()), "Closing Balance": list(daily.values())})
    df["Month"] = df["Date"].dt.to_period("M")

    monthly_adb = df.groupby("Month", as_index=True)["Closing Balance"].mean().round(2)

    col1, col2 = st.columns([1,1])
    with col1:
        st.subheader("📅 Monthly ADB")
        st.dataframe(monthly_adb)
    with col2:
        st.subheader("📈 Daily Balance (Line Chart)")
        st.line_chart(df.set_index("Date")["Closing Balance"]) 

    st.subheader("📋 Daily Closing Balance Table")
    st.dataframe(df)

    st.download_button(
        "⬇️ Download Daily Balances (CSV)",
        df.to_csv(index=False).encode("utf-8"),
        "daily_balances.csv",
        "text/csv"
    )

    st.download_button(
        "⬇️ Download Monthly ADB (CSV)",
        monthly_adb.to_csv().encode("utf-8"),
        "monthly_adb.csv",
        "text/csv"
    )
else:
    st.caption("Tip: Works best with digital PDFs that contain selectable text (not scanned images). For scanned statements, add OCR support.")
