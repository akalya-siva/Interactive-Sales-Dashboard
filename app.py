"""Interactive Indian Store Sales Analytics Dashboard (Streamlit + Plotly).

Loads the cleaned dataset from ``data/processed/cleaned_store_sales.csv`` and
provides an executive-style dashboard with 4 KPI cards, 4 interactive Plotly
charts, and working Date and Region filters in a Navy Blue & Teal theme.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
CLEANED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "cleaned_store_sales.csv"

# Brand Palette: Navy Blue & Teal on Light Background
NAVY = "#0B2545"
NAVY_MID = "#134074"
TEAL = "#0D9488"
TEAL_LIGHT = "#5EEAD4"
TEAL_SOFT = "rgba(13, 148, 136, 0.12)"
SLATE = "#475569"
BG_LIGHT = "#F8FAFC"
CARD_BG = "#FFFFFF"
BORDER = "#E2E8F0"


@st.cache_data(show_spinner=False)
def load_sales_data(path: Path = CLEANED_DATA_PATH) -> pd.DataFrame:
    """Load the cleaned store sales CSV and parse Order Date."""
    if not path.exists():
        raise FileNotFoundError(
            f"Cleaned dataset not found at {path}. Run `py scripts/data_cleaning.py` first."
        )
    df = pd.read_csv(path, parse_dates=["Order Date"])
    return df


def filter_sales_data(
    df: pd.DataFrame,
    start_date: date | pd.Timestamp | None = None,
    end_date: date | pd.Timestamp | None = None,
    regions: list[str] | None = None,
) -> pd.DataFrame:
    """Filter the sales DataFrame by Order Date range and Region list."""
    filtered = df.copy()
    if start_date is not None:
        filtered = filtered[filtered["Order Date"] >= pd.Timestamp(start_date)]
    if end_date is not None:
        filtered = filtered[filtered["Order Date"] <= pd.Timestamp(end_date)]
    if regions is not None:
        filtered = filtered[filtered["Region"].isin(regions)]
    return filtered


def _shift_year_safe(ts: pd.Timestamp, years: int) -> pd.Timestamp:
    """Shift a Timestamp by a number of years, handling Feb 29 safely."""
    try:
        return ts.replace(year=ts.year + years)
    except ValueError:
        return ts.replace(year=ts.year + years, day=28)


def calculate_kpis(
    filtered_df: pd.DataFrame,
    region_df: pd.DataFrame | None = None,
    start_date: date | pd.Timestamp | None = None,
    end_date: date | pd.Timestamp | None = None,
) -> dict[str, object]:
    """Calculate the 4 KPIs (Total Sales, Total Profit, Total Orders, Sales Growth %)."""
    if filtered_df.empty:
        return {
            "total_sales": 0.0,
            "total_profit": 0.0,
            "total_orders": 0,
            "profit_margin_pct": 0.0,
            "sales_growth_pct": None,
            "growth_context": "No matching records",
        }

    total_sales = float(filtered_df["Sales"].sum())
    total_profit = float(filtered_df["Profit"].sum())
    total_orders = int(filtered_df["Order ID"].nunique())
    profit_margin_pct = (total_profit / total_sales * 100.0) if total_sales > 0 else 0.0

    # Sales Growth %:
    # - Multi-year selection: compare latest year vs prior year in selection.
    # - Single-year / sub-year selection: compare exact selected period against same period 1 year prior.
    years_present = sorted(filtered_df["Order Year"].unique().tolist())
    sales_growth_pct: float | None = None
    growth_context = "No prior-year baseline"

    if len(years_present) >= 2:
        yearly = filtered_df.groupby("Order Year")["Sales"].sum().sort_index()
        latest_year = int(yearly.index[-1])
        prev_year = int(yearly.index[-2])
        latest_sales = float(yearly.iloc[-1])
        prev_sales = float(yearly.iloc[-2])
        if prev_sales > 0:
            sales_growth_pct = ((latest_sales - prev_sales) / prev_sales) * 100.0
            growth_context = f"{latest_year} vs {prev_year} (YoY)"
    elif region_df is not None and start_date is not None and end_date is not None:
        prev_start = _shift_year_safe(pd.Timestamp(start_date), -1)
        prev_end = _shift_year_safe(pd.Timestamp(end_date), -1)
        prior_period = region_df[
            (region_df["Order Date"] >= prev_start)
            & (region_df["Order Date"] <= prev_end)
        ]
        prior_sales = float(prior_period["Sales"].sum())
        if prior_sales > 0:
            sales_growth_pct = ((total_sales - prior_sales) / prior_sales) * 100.0
            growth_context = (
                f"vs {prev_start.strftime('%b %Y')}–{prev_end.strftime('%b %Y')}"
            )
        else:
            growth_context = f"No prior-year data ({years_present[0]} baseline)"

    return {
        "total_sales": total_sales,
        "total_profit": total_profit,
        "total_orders": total_orders,
        "profit_margin_pct": profit_margin_pct,
        "sales_growth_pct": sales_growth_pct,
        "growth_context": growth_context,
    }


def _apply_common_chart_layout(fig: go.Figure, title: str, height: int = 360) -> go.Figure:
    """Apply consistent Navy Blue & Teal layout styling to every Plotly figure."""
    fig.update_layout(
        title=dict(
            text=f"<b>{title}</b>",
            font=dict(size=15, color=NAVY, family="Segoe UI, Arial, sans-serif"),
            x=0.01,
            xanchor="left",
        ),
        height=height,
        margin=dict(l=16, r=24, t=48, b=24),
        paper_bgcolor=CARD_BG,
        plot_bgcolor=CARD_BG,
        font=dict(color=NAVY, family="Segoe UI, Arial, sans-serif", size=12),
        hoverlabel=dict(bgcolor=NAVY, font_color="white", font_size=12),
        showlegend=False,
    )
    return fig


def build_monthly_sales_chart(df: pd.DataFrame) -> go.Figure:
    """Chart 1: Monthly Sales Trend - Interactive Line Chart."""
    monthly = (
        df.groupby("Order Year-Month", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
        )
        .sort_values("Order Year-Month")
    )

    fig = go.Figure(
        go.Scatter(
            x=monthly["Order Year-Month"],
            y=monthly["Sales"],
            mode="lines+markers",
            line=dict(color=NAVY, width=2.6),
            marker=dict(color=TEAL, size=6, line=dict(color=NAVY, width=1)),
            fill="tozeroy",
            fillcolor=TEAL_SOFT,
            customdata=monthly[["Profit", "Orders"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Sales: ₹%{y:,.0f}<br>"
                "Profit: ₹%{customdata[0]:,.2f}<br>"
                "Orders: %{customdata[1]:,}<extra></extra>"
            ),
        )
    )
    fig.update_xaxes(
        showgrid=False,
        tickangle=-30,
        nticks=10,
        linecolor=BORDER,
        tickfont=dict(color=SLATE, size=11),
    )
    fig.update_yaxes(
        gridcolor="#EDF2F7",
        tickprefix="₹",
        tickformat="~s",
        tickfont=dict(color=SLATE, size=11),
    )
    return _apply_common_chart_layout(fig, "Monthly Sales Trend")


def build_category_sales_chart(df: pd.DataFrame) -> go.Figure:
    """Chart 2: Sales by Category - Horizontal Bar Chart."""
    cat = (
        df.groupby("Category", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
        )
        .sort_values("Sales", ascending=True)
    )
    colors = [TEAL if i < len(cat) - 1 else NAVY for i in range(len(cat))]
    labels = [
        f"₹{v / 1e6:.2f}M" if v >= 1e6 else f"₹{v / 1e3:.1f}K"
        for v in cat["Sales"]
    ]

    fig = go.Figure(
        go.Bar(
            x=cat["Sales"],
            y=cat["Category"],
            orientation="h",
            marker=dict(color=colors, cornerradius=4),
            text=labels,
            textposition="outside",
            textfont=dict(color=NAVY, size=11),
            cliponaxis=False,
            customdata=cat[["Profit", "Orders"]],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Sales: ₹%{x:,.0f}<br>"
                "Profit: ₹%{customdata[0]:,.2f}<br>"
                "Orders: %{customdata[1]:,}<extra></extra>"
            ),
        )
    )
    max_val = float(cat["Sales"].max()) if not cat.empty else 1.0
    fig.update_xaxes(
        range=[0, max_val * 1.22],
        gridcolor="#EDF2F7",
        tickprefix="₹",
        tickformat="~s",
        tickfont=dict(color=SLATE, size=11),
    )
    fig.update_yaxes(showgrid=False, tickfont=dict(color=NAVY, size=11))
    return _apply_common_chart_layout(fig, "Sales by Category")


def build_region_sales_chart(df: pd.DataFrame) -> go.Figure:
    """Chart 3: Regional Sales Performance - Horizontal Bar Chart."""
    reg = (
        df.groupby("Region", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
        )
        .sort_values("Sales", ascending=True)
    )
    total = float(reg["Sales"].sum()) or 1.0
    reg["Share %"] = (reg["Sales"] / total) * 100.0
    colors = [TEAL if i < len(reg) - 1 else NAVY for i in range(len(reg))]
    labels = [
        f"₹{v / 1e6:.2f}M ({s:.1f}%)" if v >= 1e6 else f"₹{v:,.0f} ({s:.2f}%)"
        for v, s in zip(reg["Sales"], reg["Share %"])
    ]

    fig = go.Figure(
        go.Bar(
            x=reg["Sales"],
            y=reg["Region"],
            orientation="h",
            marker=dict(color=colors, cornerradius=4),
            text=labels,
            textposition="outside",
            textfont=dict(color=NAVY, size=11),
            cliponaxis=False,
            customdata=reg[["Profit", "Orders", "Share %"]],
            hovertemplate=(
                "<b>%{y} Region</b><br>"
                "Sales: ₹%{x:,.0f} (%{customdata[2]:.2f}%)<br>"
                "Profit: ₹%{customdata[0]:,.2f}<br>"
                "Orders: %{customdata[1]:,}<extra></extra>"
            ),
        )
    )
    max_val = float(reg["Sales"].max()) if not reg.empty else 1.0
    fig.update_xaxes(
        range=[0, max_val * 1.28],
        gridcolor="#EDF2F7",
        tickprefix="₹",
        tickformat="~s",
        tickfont=dict(color=SLATE, size=11),
    )
    fig.update_yaxes(showgrid=False, tickfont=dict(color=NAVY, size=11))
    return _apply_common_chart_layout(fig, "Regional Sales Performance")


def build_profit_analysis_chart(df: pd.DataFrame) -> go.Figure:
    """Chart 4: Profit Analysis by Category - Column Chart."""
    prof = (
        df.groupby("Category", as_index=False)
        .agg(
            Profit=("Profit", "sum"),
            Sales=("Sales", "sum"),
            Orders=("Order ID", "nunique"),
        )
        .sort_values("Profit", ascending=False)
    )
    prof["Margin %"] = (prof["Profit"] / prof["Sales"]) * 100.0
    colors = [NAVY if i == 0 else TEAL for i in range(len(prof))]
    labels = [
        f"₹{p / 1e3:.0f}K<br>({m:.1f}%)"
        for p, m in zip(prof["Profit"], prof["Margin %"])
    ]

    fig = go.Figure(
        go.Bar(
            x=prof["Category"],
            y=prof["Profit"],
            marker=dict(color=colors, cornerradius=4),
            text=labels,
            textposition="outside",
            textfont=dict(color=NAVY, size=10.5),
            cliponaxis=False,
            customdata=prof[["Sales", "Margin %", "Orders"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Profit: ₹%{y:,.2f}<br>"
                "Margin: %{customdata[1]:.2f}%<br>"
                "Sales: ₹%{customdata[0]:,.0f}<br>"
                "Orders: %{customdata[2]:,}<extra></extra>"
            ),
        )
    )
    max_val = float(prof["Profit"].max()) if not prof.empty else 1.0
    fig.update_xaxes(
        showgrid=False,
        tickangle=-18,
        tickfont=dict(color=NAVY, size=11),
    )
    fig.update_yaxes(
        range=[0, max_val * 1.22],
        gridcolor="#EDF2F7",
        tickprefix="₹",
        tickformat="~s",
        tickfont=dict(color=SLATE, size=11),
    )
    return _apply_common_chart_layout(fig, "Profit Analysis by Category (Profit & Margin %)")


def inject_custom_css() -> None:
    """Apply clean light background, Navy Blue header, and card styling."""
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {BG_LIGHT};
        }}
        .block-container {{
            padding-top: 3.1rem;
            padding-bottom: 2rem;
            max-width: 1400px;
        }}
        section[data-testid="stSidebar"] {{
            background-color: #FFFFFF;
            border-right: 1px solid {BORDER};
        }}
        div[data-testid="stExpander"] {{
            background-color: {CARD_BG};
            border: 1px solid {BORDER};
            border-radius: 10px;
        }}
        div[data-testid="stExpander"] summary, div[data-testid="stExpander"] summary p {{
            color: {NAVY} !important;
            font-weight: 600;
        }}
        .dashboard-banner {{
            background: linear-gradient(135deg, {NAVY} 0%, {NAVY_MID} 100%);
            padding: 1.25rem 1.6rem;
            border-radius: 12px;
            margin-bottom: 1.15rem;
            box-shadow: 0 4px 14px rgba(11, 37, 69, 0.12);
        }}
        .dashboard-title {{
            color: #FFFFFF;
            font-size: 1.65rem;
            font-weight: 800;
            letter-spacing: 0.4px;
            margin: 0;
        }}
        .dashboard-subtitle {{
            color: {TEAL_LIGHT};
            font-size: 0.95rem;
            font-weight: 500;
            margin-top: 0.3rem;
            margin-bottom: 0;
        }}
        .kpi-card {{
            background-color: {CARD_BG};
            border: 1px solid {BORDER};
            border-radius: 10px;
            padding: 1rem 1.15rem;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
            margin-bottom: 0.75rem;
        }}
        .kpi-accent-navy {{
            border-top: 5px solid {NAVY};
        }}
        .kpi-accent-teal {{
            border-top: 5px solid {TEAL};
        }}
        .kpi-label {{
            color: {SLATE};
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.6px;
            text-transform: uppercase;
            margin-bottom: 0.35rem;
        }}
        .kpi-value {{
            color: {NAVY};
            font-size: 1.75rem;
            font-weight: 800;
            line-height: 1.15;
            margin-bottom: 0.25rem;
        }}
        .kpi-sub {{
            color: {TEAL};
            font-size: 0.82rem;
            font-weight: 600;
        }}
        div[data-testid="stPlotlyChart"] {{
            background-color: {CARD_BG};
            border: 1px solid {BORDER};
            border-radius: 10px;
            padding: 0.35rem 0.5rem 0.15rem 0.5rem;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, subtext: str, accent: str = "navy") -> None:
    """Render a styled KPI card."""
    accent_cls = "kpi-accent-navy" if accent == "navy" else "kpi-accent-teal"
    st.markdown(
        f"""
        <div class="kpi-card {accent_cls}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{subtext}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def format_inr_compact(amount: float) -> str:
    """Format INR currency compactly (M / K) for KPI cards."""
    if amount >= 1e6:
        return f"₹{amount / 1e6:.2f}M"
    if amount >= 1e3:
        return f"₹{amount / 1e3:.1f}K"
    return f"₹{amount:,.0f}"


def main() -> None:
    st.set_page_config(
        page_title="Indian Store Sales Analytics Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_custom_css()

    df = load_sales_data()
    min_date = df["Order Date"].min().date()
    max_date = df["Order Date"].max().date()
    all_regions = sorted(df["Region"].unique().tolist())

    # Sidebar Interactive Filters
    st.sidebar.markdown(f"### Filter Controls")
    date_selection = st.sidebar.date_input(
        "Order Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        help="Select start and end dates to filter KPIs and all charts.",
    )
    if isinstance(date_selection, tuple) and len(date_selection) == 2:
        start_date, end_date = date_selection
    elif isinstance(date_selection, tuple) and len(date_selection) == 1:
        start_date = end_date = date_selection[0]
    else:
        start_date = end_date = date_selection

    if start_date > end_date:
        start_date, end_date = end_date, start_date

    selected_regions = st.sidebar.multiselect(
        "Region",
        options=all_regions,
        default=all_regions,
        help="Select one or more regions to update all visuals.",
    )

    st.sidebar.markdown("---")
    st.sidebar.caption(
        f"**Dataset:** `cleaned_store_sales.csv`  \n"
        f"**Coverage:** {min_date} to {max_date}  \n"
        f"**Location:** Tamil Nadu, India (24 Cities)"
    )

    # Filter data
    region_df = filter_sales_data(df, regions=selected_regions)
    filtered_df = filter_sales_data(
        df, start_date=start_date, end_date=end_date, regions=selected_regions
    )

    # Dashboard Header Banner
    region_label = (
        "All Regions"
        if len(selected_regions) == len(all_regions)
        else (", ".join(selected_regions) if selected_regions else "None")
    )
    st.markdown(
        f"""
        <div class="dashboard-banner">
            <p class="dashboard-title">INDIAN STORE SALES ANALYTICS DASHBOARD</p>
            <p class="dashboard-subtitle">
                Sales Performance &nbsp;|&nbsp; Profitability &nbsp;|&nbsp; Regional Insights
                &nbsp;&bull;&nbsp; Active Filters: {start_date} to {end_date} | Region: {region_label}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered_df.empty:
        st.warning(
            "No records match the selected Date Range and Region filter. "
            "Adjust the sidebar filters to view KPIs and charts."
        )
        return

    # 4 KPI Cards
    kpis = calculate_kpis(
        filtered_df,
        region_df=region_df,
        start_date=start_date,
        end_date=end_date,
    )
    growth_val = (
        f"{kpis['sales_growth_pct']:+.2f}%"
        if kpis["sales_growth_pct"] is not None
        else "N/A"
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Total Sales",
            format_inr_compact(float(kpis["total_sales"])),
            f"Exact: ₹{kpis['total_sales']:,.0f}",
            accent="navy",
        )
    with k2:
        render_kpi_card(
            "Total Profit",
            format_inr_compact(float(kpis["total_profit"])),
            f"Profit Margin: {kpis['profit_margin_pct']:.2f}%",
            accent="teal",
        )
    with k3:
        render_kpi_card(
            "Total Orders",
            f"{kpis['total_orders']:,}",
            f"{filtered_df['City'].nunique()} Cities | {filtered_df['Category'].nunique()} Categories",
            accent="navy",
        )
    with k4:
        render_kpi_card(
            "Sales Growth %",
            growth_val,
            str(kpis["growth_context"]),
            accent="teal",
        )

    # 2x2 Interactive Charts Layout
    row1_left, row1_right = st.columns(2)
    with row1_left:
        st.plotly_chart(build_monthly_sales_chart(filtered_df), width="stretch")
    with row1_right:
        st.plotly_chart(build_category_sales_chart(filtered_df), width="stretch")

    row2_left, row2_right = st.columns(2)
    with row2_left:
        st.plotly_chart(build_region_sales_chart(filtered_df), width="stretch")
    with row2_right:
        st.plotly_chart(build_profit_analysis_chart(filtered_df), width="stretch")

    # Optional Expandable Details & CSV Export
    with st.expander("View Filtered Breakdown & Export Data"):
        tab1, tab2 = st.tabs(["Yearly Summary", "Filtered Orders Preview"])
        with tab1:
            yearly_tbl = (
                filtered_df.groupby("Order Year", as_index=False)
                .agg(
                    Orders=("Order ID", "nunique"),
                    Sales=("Sales", "sum"),
                    Profit=("Profit", "sum"),
                )
                .sort_values("Order Year")
            )
            yearly_tbl["Margin %"] = (
                yearly_tbl["Profit"] / yearly_tbl["Sales"] * 100
            ).round(2)
            st.dataframe(yearly_tbl, width="stretch", hide_index=True)
        with tab2:
            st.dataframe(filtered_df.head(100), width="stretch", hide_index=True)
            csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download Filtered CSV",
                data=csv_bytes,
                file_name="filtered_indian_store_sales.csv",
                mime="text/csv",
            )


if __name__ == "__main__":
    main()
