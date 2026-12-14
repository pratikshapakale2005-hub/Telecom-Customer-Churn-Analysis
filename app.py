
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIGURATION ----------------
st.set_page_config(
    page_title="Telecom Customer Churn Analytics",
    page_icon="📊",
    layout="wide"
)

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
.main {
    background-color: #F7F9FC;
}
h1, h2, h3 {
    color: #183153;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E5EAF0;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    data = pd.read_csv("cleaned_telco_churn.csv")

    data["TotalCharges"] = pd.to_numeric(
        data["TotalCharges"], errors="coerce"
    )

    data["MonthlyCharges"] = pd.to_numeric(
        data["MonthlyCharges"], errors="coerce"
    )

    data["tenure"] = pd.to_numeric(
        data["tenure"], errors="coerce"
    )

    data = data.dropna(
        subset=["Churn", "MonthlyCharges", "TotalCharges", "tenure"]
    )

    return data

try:
    df = load_data()
except Exception as e:
    st.error(f"Dataset loading error: {e}")
    st.stop()

# ---------------- SIDEBAR ----------------
st.sidebar.title("📊 Telecom Analytics")
st.sidebar.markdown("---")

page = st.sidebar.selectbox(
    "Select Dashboard Page",
    [
        "Executive Overview",
        "Churn Analysis",
        "Customer Risk Analysis",
        "Revenue Analysis"
    ]
)

st.sidebar.markdown("---")
st.sidebar.subheader("Customer Filters")

contracts = st.sidebar.multiselect(
    "Contract Type",
    sorted(df["Contract"].dropna().unique()),
    default=sorted(df["Contract"].dropna().unique())
)

internet = st.sidebar.multiselect(
    "Internet Service",
    sorted(df["InternetService"].dropna().unique()),
    default=sorted(df["InternetService"].dropna().unique())
)

churn_options = st.sidebar.multiselect(
    "Churn Status",
    sorted(df["Churn"].dropna().unique()),
    default=sorted(df["Churn"].dropna().unique())
)

filtered_df = df[
    df["Contract"].isin(contracts)
    & df["InternetService"].isin(internet)
    & df["Churn"].isin(churn_options)
].copy()

# ---------------- COMMON METRICS ----------------
total_customers = len(filtered_df)
churned = (filtered_df["Churn"] == "Yes").sum()
retained = (filtered_df["Churn"] == "No").sum()

churn_rate = (
    churned / total_customers * 100
    if total_customers > 0 else 0
)

total_revenue = filtered_df["TotalCharges"].sum()
avg_monthly = filtered_df["MonthlyCharges"].mean()

# ---------------- HEADER ----------------
st.title("Telecom Customer Churn Analysis")
st.caption(
    "Interactive Business Intelligence Dashboard | "
    "Customer Retention and Revenue Analytics"
)

st.markdown("---")

if filtered_df.empty:
    st.warning("No customers match the selected filters.")
    st.stop()

# ==================================================
# PAGE 1: EXECUTIVE OVERVIEW
# ==================================================

if page == "Executive Overview":

    st.subheader("Executive Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Customers", f"{total_customers:,}")
    c2.metric("Churned Customers", f"{churned:,}")
    c3.metric("Churn Rate", f"{churn_rate:.2f}%")
    c4.metric("Retained Customers", f"{retained:,}")

    st.markdown("---")

    c5, c6 = st.columns(2)

    c5.metric("Total Customer Charges", f"${total_revenue:,.2f}")
    c6.metric("Average Monthly Charges", f"${avg_monthly:,.2f}")

    st.markdown("### Customer Overview")

    col1, col2 = st.columns(2)

    churn_data = filtered_df["Churn"].value_counts().reset_index()
    churn_data.columns = ["Churn", "Customers"]

    fig1 = px.pie(
        churn_data,
        names="Churn",
        values="Customers",
        hole=0.55,
        title="Customer Churn Distribution"
    )

    col1.plotly_chart(fig1, use_container_width=True)

    contract_data = filtered_df.groupby(
        ["Contract", "Churn"]
    ).size().reset_index(name="Customers")

    fig2 = px.bar(
        contract_data,
        x="Contract",
        y="Customers",
        color="Churn",
        barmode="group",
        title="Customer Distribution by Contract"
    )

    col2.plotly_chart(fig2, use_container_width=True)

# ==================================================
# PAGE 2: CHURN ANALYSIS
# ==================================================

elif page == "Churn Analysis":

    st.subheader("Customer Churn Analysis")

    col1, col2 = st.columns(2)

    contract_churn = filtered_df.groupby(
        "Contract"
    )["Churn"].apply(
        lambda x: (x == "Yes").mean() * 100
    ).reset_index(name="Churn Rate")

    fig1 = px.bar(
        contract_churn,
        x="Contract",
        y="Churn Rate",
        title="Churn Rate by Contract Type",
        color="Churn Rate",
        text_auto=".2f"
    )

    col1.plotly_chart(fig1, use_container_width=True)

    payment_churn = filtered_df.groupby(
        "PaymentMethod"
    )["Churn"].apply(
        lambda x: (x == "Yes").mean() * 100
    ).reset_index(name="Churn Rate")

    fig2 = px.bar(
        payment_churn,
        x="PaymentMethod",
        y="Churn Rate",
        title="Churn Rate by Payment Method",
        text_auto=".2f"
    )

    col2.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)

    internet_churn = filtered_df.groupby(
        "InternetService"
    )["Churn"].apply(
        lambda x: (x == "Yes").mean() * 100
    ).reset_index(name="Churn Rate")

    fig3 = px.bar(
        internet_churn,
        x="InternetService",
        y="Churn Rate",
        title="Churn Rate by Internet Service",
        text_auto=".2f"
    )

    col3.plotly_chart(fig3, use_container_width=True)

    fig4 = px.histogram(
        filtered_df,
        x="tenure",
        color="Churn",
        nbins=30,
        title="Customer Tenure Distribution"
    )

    col4.plotly_chart(fig4, use_container_width=True)

    fig5 = px.box(
        filtered_df,
        x="Churn",
        y="MonthlyCharges",
        color="Churn",
        title="Monthly Charges vs Churn"
    )

    st.plotly_chart(fig5, use_container_width=True)

# ==================================================
# PAGE 3: CUSTOMER RISK ANALYSIS
# ==================================================

elif page == "Customer Risk Analysis":

    st.subheader("Customer Risk Segmentation")

    if "RiskCategory" in filtered_df.columns:

        risk_data = filtered_df.groupby(
            "RiskCategory"
        ).agg(
            TotalCustomers=("customerID", "count"),
            ChurnedCustomers=(
                "Churn",
                lambda x: (x == "Yes").sum()
            )
        ).reset_index()

        risk_data["ChurnRate"] = (
            risk_data["ChurnedCustomers"]
            / risk_data["TotalCustomers"] * 100
        )

        c1, c2, c3 = st.columns(3)

        for col, risk in zip(
            [c1, c2, c3],
            ["High Risk", "Medium Risk", "Low Risk"]
        ):
            row = risk_data[risk_data["RiskCategory"] == risk]

            if not row.empty:
                col.metric(
                    risk,
                    f"{int(row['TotalCustomers'].iloc[0]):,}",
                    f"{row['ChurnRate'].iloc[0]:.2f}% churn"
                )

        fig1 = px.bar(
            risk_data,
            x="RiskCategory",
            y="TotalCustomers",
            color="RiskCategory",
            title="Customers by Risk Category",
            text_auto=True
        )

        st.plotly_chart(fig1, use_container_width=True)

        fig2 = px.bar(
            risk_data,
            x="RiskCategory",
            y="ChurnRate",
            color="RiskCategory",
            title="Churn Rate by Risk Category",
            text_auto=".2f"
        )

        st.plotly_chart(fig2, use_container_width=True)

        st.markdown("### Risk Segmentation Details")
        st.dataframe(risk_data, use_container_width=True)

    else:
        st.warning("RiskCategory column is not available in the dataset.")

    st.info(
        "Risk categories are based on preliminary rule-based "
        "segmentation, not a trained prediction model."
    )

    if "customerID" in filtered_df.columns:
        st.markdown("### Customer Details")

        st.dataframe(
            filtered_df[
                ["customerID", "tenure", "Contract",
                 "MonthlyCharges", "Churn"]
            ].head(100),
            use_container_width=True
        )

# ==================================================
# PAGE 4: REVENUE ANALYSIS
# ==================================================

elif page == "Revenue Analysis":

    st.subheader("Revenue and Charges Analysis")

    c1, c2 = st.columns(2)

    c1.metric("Total Charges", f"${total_revenue:,.2f}")
    c2.metric("Average Monthly Charges", f"${avg_monthly:,.2f}")

    col1, col2 = st.columns(2)

    fig1 = px.histogram(
        filtered_df,
        x="MonthlyCharges",
        color="Churn",
        title="Monthly Charges Distribution"
    )

    col1.plotly_chart(fig1, use_container_width=True)

    fig2 = px.scatter(
        filtered_df,
        x="tenure",
        y="TotalCharges",
        color="Churn",
        title="Tenure vs Total Charges",
        opacity=0.6
    )

    col2.plotly_chart(fig2, use_container_width=True)

    fig3 = px.box(
        filtered_df,
        x="Contract",
        y="TotalCharges",
        color="Contract",
        title="Total Charges by Contract Type"
    )

    st.plotly_chart(fig3, use_container_width=True)

    st.markdown("### Customer Revenue Data")

    st.dataframe(
        filtered_df[
            ["customerID", "tenure",
             "MonthlyCharges", "TotalCharges", "Churn"]
        ].head(100),
        use_container_width=True
    )

# ---------------- FOOTER ----------------

st.markdown("---")

st.caption(
    "Telecom Customer Churn Analysis | "
    "Data Analytics Project"
)
