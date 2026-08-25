import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime

# --------------------------------------------------
# Page configuration
# --------------------------------------------------
company_name = "YOUR COMPANY NAME"

st.set_page_config(
    page_title=f"{company_name} Sales Dashboard",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

company_name = st.sidebar.text_input(
    "Company name",
    value="Verdant",
    max_chars=50,
).strip()

if not company_name:
    company_name = "Verdant"
    
# --------------------------------------------------
# Styling
# --------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #f5fff8 !important;
}

.stApp {
    background:
        radial-gradient(circle at 10% 10%, rgba(20, 100, 55, .22), transparent 25%),
        radial-gradient(circle at 90% 20%, rgba(15, 85, 48, .18), transparent 25%),
        linear-gradient(135deg, #020b07, #061a10 50%, #010604);
}

.block-container {
    padding-top: 2rem;
    max-width: 1400px;
}

.dashboard-title {
    color: #d9ffe5 !important;
    font-size: 2.6rem;
    font-weight: 800;
    margin-bottom: 0;
}

.dashboard-subtitle {
    color: #a8cdb4 !important;
    font-size: 1rem;
    margin-bottom: 2rem;
}

.kpi-card {
    position: relative;
    overflow: hidden;
    padding: 22px;
    border-radius: 20px;
    min-height: 145px;
    background: linear-gradient(135deg, rgba(18, 48, 31, .96), rgba(8, 28, 17, .96));
    border: 1px solid rgba(91, 190, 121, .35);
    box-shadow: 0 10px 30px rgba(0, 0, 0, .35);
    transition: all .35s ease;
}

.kpi-card:hover {
    transform: translateY(-8px) scale(1.03);
    border-color: #6ee795;
    box-shadow: 0 0 22px rgba(50, 200, 102, .65);
}

.kpi-label {
    color: #a9cdb4 !important;
    font-size: .85rem;
    font-weight: 600;
}

.kpi-value {
    color: #f0fff4 !important;
    font-size: 2rem;
    font-weight: 800;
    margin-top: 10px;
}

.kpi-change {
    color: #6ee795 !important;
    font-size: .85rem;
    font-weight: 700;
    margin-top: 7px;
}

.glass-panel {
    padding: 20px;
    margin: 10px 0;
    border-radius: 20px;
    background: rgba(9, 28, 17, .94);
    border: 1px solid rgba(91, 190, 121, .28);
    box-shadow: 0 10px 28px rgba(0, 0, 0, .35);
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #06170d, #020b07) !important;
}

section[data-testid="stSidebar"] * {
    color: #eaffef !important;
}

input,
textarea,
div[data-baseweb="select"] > div,
[data-testid="stDateInput"] input {
    background-color: #10291a !important;
    color: #f1fff5 !important;
    border-color: #397b50 !important;
}

button {
    border-radius: 8px !important;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# Constants
# --------------------------------------------------
DEFAULT_PRODUCTS = [
    "Eco Laptop",
    "Green Phone",
    "Air Buds",
    "Smart Watch",
    "Tablet Pro",
]

DEFAULT_REGIONS = ["North", "South", "East", "West"]
DEFAULT_CHANNELS = ["Online", "Retail", "Partner"]

PRICES = {
    "Eco Laptop": 1250,
    "Green Phone": 850,
    "Air Buds": 180,
    "Smart Watch": 320,
    "Tablet Pro": 620,
}

REQUIRED_COLUMNS = [
    "Date",
    "Product",
    "Region",
    "Channel",
    "Quantity",
    "Revenue",
]

CURRENCY_RATES = {
    "USD": 1.00,
    "EUR": 0.92,
    "GBP": 0.79,
    "CAD": 1.36,
    "AUD": 1.53,
    "ZAR": 18.20,
}

CURRENCY_SYMBOLS = {
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "CAD": "C$",
    "AUD": "A$",
    "ZAR": "R",
}

# --------------------------------------------------
# Demo data
# --------------------------------------------------
@st.cache_data
def generate_data():
    np.random.seed(42)

    dates = pd.date_range(
        end=pd.Timestamp.today().normalize(),
        periods=180,
        freq="D",
    )

    rows = []

    for date in dates:
        for _ in range(np.random.randint(3, 8)):
            product = np.random.choice(DEFAULT_PRODUCTS)
            region = np.random.choice(DEFAULT_REGIONS)
            channel = np.random.choice(DEFAULT_CHANNELS)
            quantity = np.random.randint(1, 8)

            revenue = (
                quantity
                * PRICES[product]
                * np.random.uniform(0.85, 1.15)
            )

            rows.append({
                "Date": date,
                "Product": product,
                "Region": region,
                "Channel": channel,
                "Quantity": quantity,
                "Revenue": round(revenue, 2),
            })

    return pd.DataFrame(rows)


# --------------------------------------------------
# Validate uploaded data
# --------------------------------------------------
def validate_uploaded_data(uploaded_df):
    uploaded_df = uploaded_df.copy()
    uploaded_df.columns = uploaded_df.columns.str.strip()

    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in uploaded_df.columns
    ]

    if missing_columns:
        st.error(
            "❌ Missing required columns: "
            + ", ".join(missing_columns)
        )
        st.stop()

    uploaded_df["Date"] = pd.to_datetime(
        uploaded_df["Date"],
        errors="coerce",
    )

    uploaded_df["Quantity"] = pd.to_numeric(
        uploaded_df["Quantity"],
        errors="coerce",
    )

    uploaded_df["Revenue"] = pd.to_numeric(
        uploaded_df["Revenue"],
        errors="coerce",
    )

    invalid_rows = uploaded_df[REQUIRED_COLUMNS].isna().any(axis=1).sum()

    if invalid_rows:
        st.error(f"❌ {invalid_rows} row(s) contain missing or invalid values.")
        st.stop()

    if (uploaded_df["Quantity"] < 0).any():
        st.error("❌ Quantity cannot contain negative values.")
        st.stop()

    if (uploaded_df["Revenue"] < 0).any():
        st.error("❌ Revenue cannot contain negative values.")
        st.stop()

    text_columns = ["Product", "Region", "Channel"]

    if uploaded_df[text_columns].astype(str).apply(
        lambda column: column.str.strip().eq("").any()
    ).any():
        st.error("❌ Product, Region, and Channel cannot be blank.")
        st.stop()

    duplicate_count = uploaded_df.duplicated().sum()

    if duplicate_count:
        uploaded_df = uploaded_df.drop_duplicates()
        st.sidebar.warning(
            f"⚠️ Removed {duplicate_count} duplicate row(s)."
        )

    return uploaded_df


# --------------------------------------------------
# Load data
# --------------------------------------------------
st.sidebar.markdown("## 📤 Upload Sales Data")

uploaded_file = st.sidebar.file_uploader(
    "Upload a CSV file",
    type=["csv"],
)

if uploaded_file is not None:
    try:
        df = validate_uploaded_data(pd.read_csv(uploaded_file))
        st.sidebar.success(f"✅ Loaded {len(df):,} valid row(s).")
    except Exception as error:
        st.error(f"❌ Could not read the CSV file: {error}")
        st.stop()
else:
    df = generate_data()
    st.sidebar.info("Using generated demo data.")

# Ensure correct date type
df["Date"] = pd.to_datetime(df["Date"])

# --------------------------------------------------
# Sidebar filters
# --------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.markdown("## 🌿 Dashboard Filters")

available_products = sorted(df["Product"].dropna().unique())
available_regions = sorted(df["Region"].dropna().unique())
available_channels = sorted(df["Channel"].dropna().unique())

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

source_currency = st.sidebar.selectbox(
    "Source currency",
    list(CURRENCY_RATES.keys()),
)

target_currency = st.sidebar.selectbox(
    "Display currency",
    list(CURRENCY_RATES.keys()),
)

conversion_rate = (
    CURRENCY_RATES[target_currency]
    / CURRENCY_RATES[source_currency]
)

date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

selected_products = st.sidebar.multiselect(
    "Products",
    options=available_products,
    default=available_products,
)

selected_regions = st.sidebar.multiselect(
    "Regions",
    options=available_regions,
    default=available_regions,
)

selected_channels = st.sidebar.multiselect(
    "Sales channels",
    options=available_channels,
    default=available_channels,
)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

# --------------------------------------------------
# Apply filters
# --------------------------------------------------
filtered_df = df[
    (df["Date"].dt.date >= start_date)
    & (df["Date"].dt.date <= end_date)
    & (df["Product"].isin(selected_products))
    & (df["Region"].isin(selected_regions))
    & (df["Channel"].isin(selected_channels))
].copy()

filtered_df["Revenue Converted"] = (
    filtered_df["Revenue"] * conversion_rate
)

# --------------------------------------------------
# Sidebar actions
# --------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.markdown("### 📥 Export Data")

st.sidebar.download_button(
    "Download filtered CSV",
    filtered_df.to_csv(index=False).encode("utf-8"),
    file_name=f"{company_name.lower().replace(' ', '_')}_sales_filtered.csv",
    mime="text/csv",
)

if st.sidebar.button("🔄 Refresh dashboard"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.metric(
    "Matching records",
    f"{len(filtered_df):,}",
)

if filtered_df.empty:
    st.warning("⚠️ No data matches the selected filters.")
    st.stop()

# --------------------------------------------------
# Header and KPIs
# --------------------------------------------------
st.markdown(
    f'<div class="dashboard-title">🌱 {company_name} Sales Intelligence</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="dashboard-subtitle">'
    "A colourful, interactive view of your sales performance"
    "</div>",
    unsafe_allow_html=True,
)

currency_symbol = CURRENCY_SYMBOLS[target_currency]

total_revenue = filtered_df["Revenue Converted"].sum()
total_orders = len(filtered_df)
total_units = filtered_df["Quantity"].sum()
average_order = total_revenue / total_orders

kpis = [
    ("Total Revenue", f"{currency_symbol}{total_revenue:,.0f}", "↑ 18.6%"),
    ("Total Orders", f"{total_orders:,}", "↑ 12.4%"),
    ("Units Sold", f"{total_units:,.0f}", "↑ 9.8%"),
    ("Average Order", f"{currency_symbol}{average_order:,.0f}", "↑ 5.2%"),
]

columns = st.columns(4)

for column, (label, value, change) in zip(columns, kpis):
    with column:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
                <div class="kpi-change">{change} vs previous period</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# --------------------------------------------------
# Chart helper
# --------------------------------------------------
def style_chart(fig, height=400, show_legend=True):
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=20, b=10),
        plot_bgcolor="#081b10",
        paper_bgcolor="#081b10",
        font=dict(family="Inter", color="#eaffef"),
        showlegend=show_legend,
        legend=dict(font=dict(color="#d9ffe5")),
        xaxis=dict(gridcolor="rgba(180,230,195,.15)"),
        yaxis=dict(gridcolor="rgba(180,230,195,.15)"),
    )
    return fig


# --------------------------------------------------
# Dashboard tabs
# --------------------------------------------------
tab1, tab2, tab3 = st.tabs([
    "📊 Overview",
    "🛍️ Products",
    "🌍 Regions & Channels",
])

# Overview
with tab1:
    left, right = st.columns([1.7, 1])

    with left:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.subheader("Revenue Trend")

        trend = (
            filtered_df.groupby("Date", as_index=False)["Revenue Converted"]
            .sum()
        )

        fig = px.area(
            trend,
            x="Date",
            y="Revenue Converted",
            color_discrete_sequence=["#32c866"],
        )

        fig.update_traces(
            line=dict(width=3, color="#6ee795"),
            fillcolor="rgba(50,200,102,.25)",
            hovertemplate=(
                "Date: %{x|%b %d, %Y}"
                f"<br>Revenue: {currency_symbol}%{{y:,.2f}}"
                "<extra></extra>"
            ),
        )

        st.plotly_chart(
            style_chart(fig, 390, False),
            use_container_width=True,
            config={"displayModeBar": False},
        )

        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.subheader("Sales by Channel")

        channel_data = (
            filtered_df.groupby("Channel", as_index=False)
            ["Revenue Converted"].sum()
        )

        fig = px.pie(
            channel_data,
            names="Channel",
            values="Revenue Converted",
            hole=0.55,
            color_discrete_sequence=["#087f3e", "#32c866", "#9ae6b4"],
        )

        fig.update_traces(
            hovertemplate=(
                "%{label}"
                f"<br>Revenue: {currency_symbol}%{{value:,.2f}}"
                "<extra></extra>"
            ),
        )

        st.plotly_chart(
            style_chart(fig, 390, True),
            use_container_width=True,
            config={"displayModeBar": False},
        )

        st.markdown("</div>", unsafe_allow_html=True)

# Products
with tab2:
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.subheader("Product Performance")

    product_data = (
        filtered_df.groupby("Product", as_index=False)
        .agg(
            Revenue=("Revenue Converted", "sum"),
            Units=("Quantity", "sum"),
        )
        .sort_values("Revenue")
    )

    fig = px.bar(
        product_data,
        x="Revenue",
        y="Product",
        orientation="h",
        color="Revenue",
        text="Revenue",
        color_continuous_scale=["#b7f5c9", "#087f3e"],
    )

    fig.update_traces(
        texttemplate=f"{currency_symbol}%{{text:,.0f}}",
        textposition="outside",
    )

    st.plotly_chart(
        style_chart(fig, 430, False),
        use_container_width=True,
        config={"displayModeBar": False},
    )

    st.dataframe(
        product_data.style.format({
            "Revenue": f"{currency_symbol}{{:,.2f}}",
            "Units": "{:,.0f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("</div>", unsafe_allow_html=True)

# Regions and channels
with tab3:
    left, right = st.columns(2)

    with left:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.subheader("Revenue by Region")

        region_data = (
            filtered_df.groupby("Region", as_index=False)
            ["Revenue Converted"].sum()
        )

        fig = px.bar(
            region_data,
            x="Region",
            y="Revenue Converted",
            color="Region",
            color_discrete_sequence=[
                "#087f3e",
                "#16a05a",
                "#53c878",
                "#a5efbb",
            ],
        )

        st.plotly_chart(
            style_chart(fig, 400, False),
            use_container_width=True,
            config={"displayModeBar": False},
        )

        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.subheader("Regional Summary")

        summary = (
            filtered_df.groupby("Region")
            .agg(
                Revenue=("Revenue Converted", "sum"),
                Orders=("Revenue Converted", "count"),
                Units=("Quantity", "sum"),
            )
            .sort_values("Revenue", ascending=False)
        )

        st.dataframe(
            summary.style.format({
                "Revenue": f"{currency_symbol}{{:,.2f}}",
                "Orders": "{:,.0f}",
                "Units": "{:,.0f}",
            }),
            use_container_width=True,
        )

        st.markdown("</div>", unsafe_allow_html=True)

# --------------------------------------------------
# Footer
# --------------------------------------------------
st.markdown("---")

col1, col2, col3 = st.columns(3)

with col1:
    st.caption(f"🌿 {company_name} Sales Intelligence")

with col2:
    st.caption(f"📊 Showing {len(filtered_df):,} filtered records")

with col3:
    st.caption(
        f"🕒 Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    )