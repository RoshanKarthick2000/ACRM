# ==============================================================
# 📶 Airtel AI CRM Streamlit App
# CRM Live Project | Phase 3 | Author: Roshan Karthick
# ==============================================================

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

st.set_page_config(page_title="Airtel AI CRM Agent", layout="wide")

# ==============================================================
# 1️⃣ App Header
# ==============================================================

st.title("🤖 Airtel AI CRM Agent – Churn Risk & Engagement Analyzer")
st.markdown("Upload your Airtel customer data Excel file to get instant AI-driven insights.")

st.sidebar.header("📂 Upload Section")
uploaded_file = st.sidebar.file_uploader("Upload Airtel CRM Excel File", type=["xlsx"])

# ==============================================================
# 2️⃣ Define AI Logic
# ==============================================================

def ai_churn_score(row):
    score, notes = 0, []

    # Recharge amount
    if row["Recharge_Amount_Last_Month"] >= 500:
        score += 25; notes.append("High-value plan user.")
    elif 300 <= row["Recharge_Amount_Last_Month"] < 500:
        score += 15; notes.append("Moderate-value plan.")
    elif 100 <= row["Recharge_Amount_Last_Month"] < 300:
        score += 10; notes.append("Low-value plan.")
    else:
        notes.append("No recharge; inactive user.")

    # Days since last recharge
    if row["Days_Since_Last_Recharge"] <= 10:
        score += 25; notes.append("Recently active user.")
    elif row["Days_Since_Last_Recharge"] <= 30:
        score += 15; notes.append("Moderately active.")
    else:
        notes.append("Long inactivity period detected.")

    # Complaints
    if row["Complaints_Last_3_Months"] == 0:
        score += 20; notes.append("No complaints; satisfied user.")
    elif row["Complaints_Last_3_Months"] == 1:
        score += 10; notes.append("Minor issue reported.")
    elif row["Complaints_Last_3_Months"] == 2:
        notes.append("Moderate dissatisfaction.")
    else:
        score -= 10; notes.append("Multiple complaints; churn risk.")

    # Data usage
    if row["Data_Usage_GB"] >= 20:
        score += 20; notes.append("Heavy data usage; high engagement.")
    elif row["Data_Usage_GB"] >= 10:
        score += 10; notes.append("Moderate engagement.")
    else:
        notes.append("Low data usage; low engagement.")

    # Referral
    if row["Referral"] == "Yes":
        score += 10; notes.append("Referral customer; potential loyalty.")

    # Classification
    if score >= 70:
        category, action = "🟢 Loyal / Low Churn Risk", "Reward or upsell."
    elif 40 <= score < 70:
        category, action = "🟡 Moderate Churn Risk", "Send personalized retention offer."
    else:
        category, action = "🔴 High Churn Risk", "Call back or offer discount plan."

    return pd.Series({
        "Engagement_Score": score,
        "Customer_Category": category,
        "Recommended_Action": action,
        "AI_Reasoning": " | ".join(notes)
    })

# ==============================================================
# 3️⃣ Run Analysis if File Uploaded
# ==============================================================

if uploaded_file is not None:
    df = pd.read_excel(uploaded_file)
    st.success("✅ Data loaded successfully!")
    st.dataframe(df.head())

    st.divider()
    st.subheader("⚙️ Running AI CRM Scoring Engine...")
    with st.spinner("Analyzing customer engagement..."):
        scored_df = pd.concat([df, df.apply(ai_churn_score, axis=1)], axis=1)
        scored_df["Timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    st.success("✅ AI Scoring Completed!")
    st.dataframe(scored_df.head())

    # ==========================================================
    # 4️⃣ Dashboard Visualization
    # ==========================================================
    st.divider()
    st.subheader("📊 Airtel AI CRM Dashboard")

    fig = px.bar(
        scored_df, 
        x="Customer_Name", 
        y="Engagement_Score", 
        color="Customer_Category", 
        text="Engagement_Score",
        title="Airtel CRM Churn Risk Classification",
        color_discrete_sequence=["red","orange","green"]
    )
    fig.update_layout(yaxis_title="Engagement Score", xaxis_tickangle=-45, template="plotly_white")
    st.plotly_chart(fig, use_container_width=True)

    # ==========================================================
    # 5️⃣ High-Risk Segment
    # ==========================================================
    high_risk = scored_df[scored_df["Customer_Category"] == "🔴 High Churn Risk"]
    st.divider()
    st.subheader("⚠️ High-Risk Customers (Immediate Action Needed)")
    if not high_risk.empty:
        st.dataframe(high_risk[["Customer_Name","Customer_ID","Days_Since_Last_Recharge","Complaints_Last_3_Months","Data_Usage_GB","Recommended_Action"]])
    else:
        st.info("✅ No high-risk customers detected.")

    # ==========================================================
    # 6️⃣ AI Summary Report
    # ==========================================================
    st.divider()
    st.subheader("🧠 AI Agent Summary")

    summary = scored_df["Customer_Category"].value_counts()
    total = len(scored_df)
    loyal = summary.get("🟢 Loyal / Low Churn Risk", 0)
    moderate = summary.get("🟡 Moderate Churn Risk", 0)
    high = summary.get("🔴 High Churn Risk", 0)

    loyal_pct = round((loyal/total)*100, 2)
    moderate_pct = round((moderate/total)*100, 2)
    high_pct = round((high/total)*100, 2)

    st.markdown(f"""
    **Customer Engagement Health Summary:**
    - Total Customers Analyzed: **{total}**
    - Loyal Users: **{loyal} ({loyal_pct}%)**
    - Moderate Risk Users: **{moderate} ({moderate_pct}%)**
    - High Risk Users: **{high} ({high_pct}%)**

    **Insight:** Airtel’s current CRM engagement appears stable, 
    with most customers in low to moderate churn risk zones. 
    AI recommends **targeted campaigns for {high} high-risk profiles** 
    who show inactivity or complaint patterns.
    """)

    # ==========================================================
    # 7️⃣ Export Option
    # ==========================================================
    st.divider()
    st.download_button(
        label="📁 Download Full AI CRM Log",
        data=scored_df.to_csv(index=False).encode('utf-8'),
        file_name="Airtel_AI_CRM_Report.csv",
        mime="text/csv"
    )

else:
    st.info("⬆️ Upload your Airtel CRM Excel file to begin analysis.")
