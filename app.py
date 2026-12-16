from html import escape
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from ucimlrepo import fetch_ucirepo

st.set_page_config(page_title="Bank Marketing Conversion Dashboard", layout="wide")

# ---------------- Theme ----------------
BG, CARD, LINE = "#0E1320", "#151C2E", "#2A3450"
TEXT, MUTED = "#E8ECF4", "#8F9BB5"
AMBER, TEAL, CORAL, SLATE = "#F2B33D", "#3CB4A0", "#E0674F", "#4B5878"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=Inter:wght@400;500;600&display=swap');

.stApp { background: #0E1320; color: #E8ECF4; font-family: 'Inter', 'Segoe UI', sans-serif; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.4rem; max-width: 1320px; }

[data-testid="stSidebar"] { background: #0A0E19; border-right: 1px solid #2A3450; }
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] label, [data-testid="stSidebar"] p { color: #E8ECF4 !important; }
[data-testid="stSidebar"] [data-baseweb="select"] > div { background: #151C2E; border: 1px solid #2A3450; border-radius: 8px; }
[data-testid="stSidebar"] span[data-baseweb="tag"] { background-color: #F2B33D !important; color: #0E1320 !important; }
[data-testid="stSidebar"] span[data-baseweb="tag"] svg { fill: #0E1320 !important; }
[data-testid="stSidebar"] [data-baseweb="select"] > div { background-color: #151C2E !important; }
[data-testid="stSidebar"] [data-baseweb="tag"], [data-testid="stSidebar"] [data-baseweb="tag"] > * { background-color: #F2B33D !important; color: #0E1320 !important; }
[data-testid="stSidebar"] [data-baseweb="select"] svg { fill: #8F9BB5; }
[data-testid="stSidebar"] [data-baseweb="tag"] span { color: #0E1320 !important; }

/* Title block */
.top { border-bottom: 1px solid #2A3450; padding-bottom: 22px; margin-bottom: 30px; }
.top .eyebrow { color: #F2B33D; font-size: .78rem; letter-spacing: .16em; text-transform: uppercase; font-weight: 600; }
.top h1 { font-family: 'Fraunces', Georgia, serif; font-weight: 800; font-size: 2.7rem; line-height: 1.08; margin: 8px 0 8px; padding: 0; color: #E8ECF4; }
.top p { color: #8F9BB5; margin: 0; max-width: 760px; line-height: 1.55; }

/* 3D KPI cards */
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 20px; perspective: 1000px; }
.kpi { background: linear-gradient(160deg, #1A2338, #131A2B); border: 1px solid #2A3450; border-top: 3px solid var(--accent);
  border-radius: 14px; padding: 20px 22px; transform-style: preserve-3d;
  box-shadow: 0 14px 28px rgba(0,0,0,.35); transition: transform .3s ease, box-shadow .3s ease; }
.kpi:hover { transform: rotateX(7deg) rotateY(-8deg) translateY(-6px); box-shadow: -12px 22px 38px rgba(0,0,0,.5); }
.kpi .label { color: #8F9BB5; font-size: .8rem; letter-spacing: .06em; text-transform: uppercase; font-weight: 600; }
.kpi .value { font-family: 'Fraunces', Georgia, serif; font-size: 2.4rem; font-weight: 800; margin: 6px 0 4px; color: #E8ECF4; }
.kpi .delta { font-size: .85rem; font-weight: 600; }
.kpi .delta.up { color: #3CB4A0; } .kpi .delta.down { color: #E0674F; } .kpi .delta.flat { color: #8F9BB5; }
.kpi .hint { color: #8F9BB5; font-size: .8rem; margin-top: 2px; }

/* Section heads */
.sec { margin: 46px 0 14px; display: flex; gap: 14px; align-items: baseline; }
.sec .no { font-family: 'Fraunces', Georgia, serif; color: #F2B33D; font-size: 1rem; font-weight: 600; }
.sec h2 { font-family: 'Fraunces', Georgia, serif; font-size: 1.6rem; margin: 0; padding: 0; color: #E8ECF4; }
.sec p { color: #8F9BB5; margin: 2px 0 0; }

/* Chart cards */
[data-testid="stPlotlyChart"] { background: #151C2E; border: 1px solid #2A3450; border-radius: 14px; overflow: hidden;
  box-shadow: 0 12px 26px rgba(0,0,0,.3); transition: transform .25s, box-shadow .25s; }
[data-testid="stPlotlyChart"]:hover { transform: translateY(-4px); box-shadow: 0 20px 34px rgba(0,0,0,.45); }
.read { color: #8F9BB5; font-size: .88rem; line-height: 1.5; margin: 10px 4px 0; padding-left: 12px; border-left: 3px solid #F2B33D; }
.read b { color: #E8ECF4; font-weight: 600; }

/* Takeaway */
.take { margin-top: 40px; background: #151C2E; border: 1px solid #2A3450; border-left: 4px solid #F2B33D; border-radius: 12px; padding: 22px 26px; }
.take h3 { font-family: 'Fraunces', Georgia, serif; margin: 0 0 10px; padding: 0; font-size: 1.25rem; color: #E8ECF4; }
.take ul { margin: 0; padding-left: 20px; color: #C9D1E3; line-height: 1.8; }
.take b { color: #F2B33D; }

/* Table */
.tbl { overflow: auto; background: #151C2E; border: 1px solid #2A3450; border-radius: 14px; }
.tbl table { border-collapse: collapse; width: 100%; font-size: .88rem; border: 0; }
.tbl th, .tbl td { border-left: 0 !important; border-right: 0 !important; border-top: 0 !important; }
.tbl th { background: #0A0E19; color: #8F9BB5; text-align: right; padding: 11px 16px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; font-size: .74rem; }
.tbl td { text-align: right; padding: 10px 16px; border-bottom: 1px solid #222B44; color: #E8ECF4; }
.tbl th:first-child, .tbl td:first-child { text-align: left; }
.tbl tr:hover td { background: #1B2540; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------------- Data ----------------
def build_features(data: pd.DataFrame) -> pd.DataFrame:
    df_out = data.copy()
    for col in ["job", "education", "contact", "poutcome"]:
        if col in df_out.columns:
            df_out[col] = df_out[col].fillna("unknown")

    df_out["age_group"] = pd.cut(
        df_out["age"],
        bins=[17, 25, 35, 45, 55, 65, 120],
        labels=["18-25", "26-35", "36-45", "46-55", "56-65", "65+"],
    )
    df_out["campaign_bucket"] = pd.cut(
        df_out["campaign"],
        bins=[0, 1, 2, 3, 5, 100],
        labels=["1 call", "2 calls", "3 calls", "4-5 calls", "6+ calls"],
    )
    df_out["duration_bucket"] = pd.cut(
        df_out["duration"],
        bins=[-1, 60, 180, 300, 600, 10000],
        labels=["<1 min", "1-3 min", "3-5 min", "5-10 min", "10+ min"],
    )
    df_out["converted"] = (df_out["y"].astype(str).str.lower() == "yes").astype(int)
    return df_out


@st.cache_data
def load_data() -> pd.DataFrame:
    path = Path(__file__).resolve().parent / "bank_marketing_cleaned.csv"
    if path.exists():
        data = pd.read_csv(path)
        if "converted" not in data.columns:
            data["converted"] = (data["y"].astype(str).str.lower() == "yes").astype(int)
        return data

    dataset = fetch_ucirepo(id=222)
    raw_df = pd.concat([dataset.data.features, dataset.data.targets], axis=1)
    return build_features(raw_df)


df = load_data()


# ---------------- Helpers ----------------
def section(no, title, sub):
    st.markdown(
        f'<div class="sec"><span class="no">{no}</span><div><h2>{title}</h2><p>{sub}</p></div></div>',
        unsafe_allow_html=True,
    )


def note(text):
    st.markdown(f'<div class="read">{text}</div>', unsafe_allow_html=True)


def style(fig, title, height=400, legend=False):
    fig.update_layout(
        title=dict(text=title, font=dict(size=17, color=TEXT, family="Fraunces, Georgia, serif"), x=0.03),
        height=height, paper_bgcolor=CARD, plot_bgcolor=CARD,
        font=dict(family="Inter, Segoe UI, sans-serif", color=TEXT),
        margin=dict(l=60, r=40, t=64, b=70), showlegend=legend, coloraxis_showscale=False,
    )
    fig.update_xaxes(gridcolor="#222B44", zeroline=False, automargin=True, title_font=dict(color=MUTED), title_standoff=14)
    fig.update_yaxes(gridcolor="#222B44", zeroline=False, automargin=True, title_font=dict(color=MUTED), title_standoff=10)
    return fig


def show(fig):
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})


def rate_by(data, col, order=None):
    out = data.groupby(col, as_index=False, observed=True)["converted"].agg(
        customers="count", conversions="sum", conv_rate=lambda s: s.mean() * 100
    )
    out["conv_rate"] = out["conv_rate"].round(2)
    if order:
        out[col] = pd.Categorical(out[col], categories=order, ordered=True)
        out = out.sort_values(col)
    return out


def bar_colors(values, hi=AMBER, base=TEAL):
    top = max(values)
    return [hi if v == top else base for v in values]


# ---------------- Sidebar ----------------
st.sidebar.header("Filter Options")
job_opts = sorted(df["job"].dropna().unique().tolist())
contact_opts = sorted(df["contact"].dropna().unique().tolist())
pout_opts = sorted(df["poutcome"].dropna().unique().tolist())

sel_jobs = st.sidebar.multiselect("Job", job_opts, default=job_opts)
sel_contacts = st.sidebar.multiselect("Contact Channel", contact_opts, default=contact_opts)
sel_pout = st.sidebar.multiselect("Previous Outcome", pout_opts, default=pout_opts)

filtered = df[df["job"].isin(sel_jobs) & df["contact"].isin(sel_contacts) & df["poutcome"].isin(sel_pout)]

# ---------------- Title ----------------
st.markdown(
    '<div class="top"><div class="eyebrow">UCI Bank Marketing Dataset</div>'
    "<h1>Bank Marketing Campaign Conversion Analysis</h1>"
    f"<p>Analysis of {len(df):,} customer records to evaluate term-deposit subscription conversion "
    "across occupations, previous campaign outcomes, contact channels, and call effort.</p></div>",
    unsafe_allow_html=True,
)

if filtered.empty:
    st.warning("No records match the selected filters. Adjust filter selections to view results.")
    st.stop()

# ---------------- KPI cards ----------------
total, conv = len(filtered), int(filtered["converted"].sum())
rate, base = filtered["converted"].mean() * 100, df["converted"].mean() * 100
lift = rate - base
cls = "up" if lift > 0.005 else "down" if lift < -0.005 else "flat"
avg_dur = filtered["duration"].mean()

kpis = [
    ("Customers", f"{total:,}", f"{total / len(df):.0%} of dataset", "", AMBER),
    ("Conversions", f"{conv:,}", "subscribed ('yes')", "", TEAL),
    ("Conversion Rate", f"{rate:.2f}%", f"{lift:+.2f}% vs baseline", cls, CORAL),
    ("Avg Call Duration (s)", f"{avg_dur:.1f}", f"approx. {avg_dur / 60:.1f} minutes", "", "#7C8DF0"),
]
cards = ""
for label, value, sub, c, color in kpis:
    sub_html = f'<div class="delta {c}">{sub}</div>' if c else f'<div class="hint">{sub}</div>'
    cards += f'<div class="kpi" style="--accent:{color}"><div class="label">{label}</div><div class="value">{value}</div>{sub_html}</div>'
st.markdown(f'<div class="kpi-grid">{cards}</div>', unsafe_allow_html=True)

# ---------------- 01 Segments ----------------
section("01", "Segment Conversion Performance", "Conversion rates across occupation groups and prior campaign outcomes")
left, right = st.columns(2, gap="large")

with left:
    job_df = rate_by(filtered, "job").sort_values("conv_rate")
    fig = go.Figure(go.Bar(
        x=job_df["conv_rate"], y=job_df["job"], orientation="h",
        marker=dict(color=bar_colors(job_df["conv_rate"]), line=dict(color=BG, width=1)),
        text=[f"{v:.1f}%" for v in job_df["conv_rate"]], textposition="outside", cliponaxis=False,
        customdata=job_df[["customers", "conversions"]],
        hovertemplate="%{y}<br>Rate: %{x:.2f}%<br>Customers: %{customdata[0]:,}<br>Conversions: %{customdata[1]:,}<extra></extra>",
    ))
    fig.update_xaxes(title="Conversion Rate (%)", rangemode="tozero")
    fig.update_yaxes(title=None)
    show(style(fig, "Conversion Rate (%) by Job", height=430))
    top_job = job_df.iloc[-1]
    note(f"Highest-converting occupation in selection: <b>{escape(str(top_job['job']))}</b> ({top_job['conv_rate']:.1f}%).")

with right:
    pout_df = rate_by(filtered, "poutcome").sort_values("conv_rate", ascending=False)
    colors = [AMBER if p == "success" else SLATE for p in pout_df["poutcome"]]
    fig = go.Figure(go.Bar(
        x=pout_df["poutcome"], y=pout_df["conv_rate"], marker=dict(color=colors, line=dict(color=BG, width=1)),
        text=[f"{v:.1f}%" for v in pout_df["conv_rate"]], textposition="outside", cliponaxis=False,
        customdata=pout_df[["customers", "conversions"]],
        hovertemplate="%{x}<br>Rate: %{y:.2f}%<br>Customers: %{customdata[0]:,}<br>Conversions: %{customdata[1]:,}<extra></extra>",
    ))
    fig.update_yaxes(title="Conversion Rate (%)", rangemode="tozero")
    fig.update_xaxes(title="Previous Campaign Outcome", showgrid=False)
    show(style(fig, "Conversion Rate (%) by Previous Outcome", height=430))
    note("Customers with a prior <b>success</b> outcome show substantially higher conversion than other groups.")

# ---------------- 02 Effort ----------------
section("02", "Outreach Effort & Engagement", "Impact of campaign call count and call duration on conversion")
left, right = st.columns(2, gap="large")

with left:
    if "campaign_bucket" in filtered.columns:
        order = ["1 call", "2 calls", "3 calls", "4-5 calls", "6+ calls"]
        camp = rate_by(filtered, "campaign_bucket", order)
        fig = go.Figure(go.Scatter(
            x=camp["campaign_bucket"].astype(str), y=camp["conv_rate"], mode="lines+markers+text",
            line=dict(color=AMBER, width=4, shape="spline", smoothing=0.5),
            marker=dict(size=13, color=BG, line=dict(color=AMBER, width=3)),
            text=[f"{v:.1f}%" for v in camp["conv_rate"]], textposition="top center",
            customdata=camp[["customers"]], hovertemplate="%{x}<br>Rate: %{y:.2f}%<br>Customers: %{customdata[0]:,}<extra></extra>",
        ))
        fig.update_yaxes(title="Conversion Rate (%)", rangemode="tozero")
        fig.update_xaxes(title="Calls per Customer in Campaign", showgrid=False)
        show(style(fig, "Conversion Rate (%) vs Number of Calls"))
        note("Conversion trends downward at higher call counts, indicating <b>diminishing returns</b> from repeated outreach.")

with right:
    if "duration_bucket" in filtered.columns:
        order = ["<1 min", "1-3 min", "3-5 min", "5-10 min", "10+ min"]
        dur = rate_by(filtered, "duration_bucket", order)
        fig = go.Figure(go.Bar(
            x=dur["duration_bucket"].astype(str), y=dur["conv_rate"],
            marker=dict(color=dur["conv_rate"], colorscale=[[0, SLATE], [1, TEAL]], line=dict(color=BG, width=1)),
            text=[f"{v:.1f}%" for v in dur["conv_rate"]], textposition="outside", cliponaxis=False,
            customdata=dur[["customers"]], hovertemplate="%{x}<br>Rate: %{y:.2f}%<br>Customers: %{customdata[0]:,}<extra></extra>",
        ))
        fig.update_yaxes(title="Conversion Rate (%)", rangemode="tozero")
        fig.update_xaxes(title="Call Duration Bucket", showgrid=False)
        show(style(fig, "Conversion Rate (%) by Call Duration"))
        note("Longer calls correlate with higher conversion; duration is <b>observed post-call</b> rather than a pre-call predictor.")

# ---------------- 03 Channel ----------------
section("03", "Channel Breakdown", "Customer volume, conversions, and conversion rate by contact medium")
ch = rate_by(filtered, "contact").sort_values("conv_rate", ascending=False)
left, right = st.columns([3, 2], gap="large")

with left:
    fig = go.Figure(go.Bar(
        x=ch["contact"], y=ch["conv_rate"],
        marker=dict(color=bar_colors(ch["conv_rate"]), line=dict(color=BG, width=1)),
        text=[f"{v:.1f}%" for v in ch["conv_rate"]], textposition="outside", cliponaxis=False,
        customdata=ch[["customers", "conversions"]],
        hovertemplate="%{x}<br>Rate: %{y:.2f}%<br>Customers: %{customdata[0]:,}<br>Conversions: %{customdata[1]:,}<extra></extra>",
    ))
    fig.update_yaxes(title="Conversion Rate (%)", rangemode="tozero")
    fig.update_xaxes(title="Contact Channel", showgrid=False)
    show(style(fig, "Conversion Rate (%) by Contact Channel", height=360))
    note("Highlighted bar marks the top-performing channel; <b>unknown</b> represents unrecorded contact channels.")

with right:
    rows = "".join(
        f"<tr><td>{escape(str(r.contact))}</td><td>{r.customers:,}</td><td>{r.conversions:,}</td><td>{r.conv_rate:.2f}%</td></tr>"
        for r in ch.itertuples()
    )
    st.markdown(
        '<div style="height:12px"></div>'
        f'<div class="tbl"><table><tr><th>Channel</th><th>Customers</th><th>Conversions</th><th>Rate</th></tr>{rows}</table></div>',
        unsafe_allow_html=True,
    )

# ---------------- Takeaways (live numbers) ----------------
points = []
pr = rate_by(filtered, "poutcome").sort_values("conv_rate", ascending=False).iloc[0]
points.append(f"<b>{escape(str(pr['poutcome']))}</b> leads prior outcomes at <b>{pr['conv_rate']:.2f}%</b> conversion.")
jr = rate_by(filtered, "job").sort_values("conv_rate", ascending=False).iloc[0]
points.append(f"Top occupation in current selection is <b>{escape(str(jr['job']))}</b> at <b>{jr['conv_rate']:.2f}%</b>.")
if "campaign_bucket" in filtered.columns:
    cb = rate_by(filtered, "campaign_bucket")
    last = cb[cb["campaign_bucket"].astype(str) == "6+ calls"]
    if not last.empty:
        points.append(f"Outreach at <b>6+ calls</b> drops to <b>{last.iloc[0]['conv_rate']:.2f}%</b> conversion.")
items = "".join(f"<li>{p}</li>" for p in points)
st.markdown(f'<div class="take"><h3>Key Takeaways</h3><ul>{items}</ul></div>', unsafe_allow_html=True)
