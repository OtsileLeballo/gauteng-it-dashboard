import streamlit as st
import pandas as pd
from datetime import datetime, date

# ============================================
# PAGE CONFIG
# ============================================

st.set_page_config(
    page_title="Gauteng IT Opportunity Dashboard",
    page_icon="📊",
    layout="wide"
)

# ============================================
# LOAD DATA
# ============================================

@st.cache_data
def load_data():
    df = pd.read_csv("listings.csv")

    def parse_closing(val):
        if str(val).strip().lower() == "open until filled":
            return None
        try:
            return pd.to_datetime(val).date()
        except:
            return None

    df["closing_parsed"] = df["closing_date"].apply(parse_closing)
    df["days_left"] = df["closing_parsed"].apply(
        lambda d: (d - date.today()).days if d else None
    )

    def get_status(row):
        if row["days_left"] is None:
            return "Open until filled"
        if row["days_left"] < 0:
            return "Closed"
        if row["days_left"] <= 7:
            return "Closing soon"
        return "Open"

    df["status"] = df.apply(get_status, axis=1)
    return df

df = load_data()

# ============================================
# HEADER
# ============================================

st.title("📊 Gauteng IT Opportunity Dashboard")
st.markdown("Real learnerships, internships, and junior roles for IT graduates across Gauteng. Updated weekly.")

st.divider()

# ============================================
# TOP METRICS
# ============================================

open_count = len(df[df["status"] != "Closed"])
closing_soon = len(df[df["status"] == "Closing soon"])
total = len(df)

col1, col2, col3 = st.columns(3)
col1.metric("Total listings", total)
col2.metric("Still open", open_count)
col3.metric("Closing in 7 days", closing_soon)

st.divider()

# ============================================
# CHARTS
# ============================================

col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Listings by company")
    st.bar_chart(df["company"].value_counts())

with col_right:
    st.subheader("Listings by role type")
    st.bar_chart(df["role_type"].value_counts())

st.subheader("Listings by location in Gauteng")
st.bar_chart(df["location"].value_counts())

st.divider()

# ============================================
# URGENT LISTINGS TABLE
# ============================================

st.subheader("⏰ Closing soon (next 7 days)")

urgent = df[df["status"] == "Closing soon"][["company", "role", "closing_date", "days_left"]]
if len(urgent) == 0:
    st.info("No listings closing in the next 7 days.")
else:
    st.dataframe(urgent, use_container_width=True, hide_index=True)

st.divider()

# ============================================
# ALL LISTINGS TABLE
# ============================================

st.subheader("📋 All listings")

display_df = df[["company", "role", "role_type", "closing_date", "location", "status"]].copy()
st.dataframe(display_df, use_container_width=True, hide_index=True)

st.divider()

# ============================================
# APPLY LINKS (clickable)
# ============================================

st.subheader("🔗 Apply to listings")

for _, row in df.iterrows():
    col1, col2, col3 = st.columns([3, 2, 1])
    with col1:
        st.write(f"**{row['company']}** — {row['role']}")
    with col2:
        st.write(f"Closing: {row['closing_date']} · {row['location']}")
    with col3:
        link = str(row["link"]).strip()
        if link.startswith("mailto:"):
            st.markdown(f"[📧 Email]({link})")
        elif link.startswith("http"):
            st.markdown(f"[🔗 Apply]({link})")
        else:
            st.write("—")

# ============================================
# FOOTER
# ============================================

st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
