"""Run with python -m streamlit run ai_app/app.py"""
import json
from html import escape
from datetime import datetime

import streamlit as st
import plotly.graph_objects as go
from groq import Groq
from ai_engine import get_monthly_report_data, format_financials

st.set_page_config(page_title="RevenueIQ", page_icon="📊", layout="wide")
st.html("""
<style>
[data-testid="stHeader"], footer {display:none;}
.block-container {padding: 1rem 4% 1rem;}
[data-testid="stVerticalBlock"] {gap: 12px;}
.stButton button[kind="primary"], [data-testid="stBaseButton-primary"] {background:#2563EB;border-color:#2563EB;}
.brand {line-height:26px;background:#102a43; color:white; padding:0 14px;display:flex;align-items:center;height:40px;
        border-radius:10px; font-size:21px; font-weight:bold;}
.brand small {color:#cce1f5; font-size:14px; font-weight:400; margin-left:14px;}
 .kpi {border:1px solid #dae3ed; padding:8px 14px;line-height:1.4; border-radius:10px;
       background:white; color:#42566c; font-size:14px;}
.kpi strong {display:block; font-size:24px; margin-top:2px;}
table.figures {border-collapse:collapse; margin:0; width:100%; font-size:14px; background:white; color:#102a43;}
table.figures th, table.figures td {padding:5px 8px;line-height:1.4; text-align:right; border:1px solid #dae3ed;}
table.figures th {background:#eff4fa; color:#42566c;}
table.figures :is(th,td):first-child {text-align:left;}

[data-testid="stMarkdownContainer"] li p {margin:0;}
@media (max-width: 1150px) {.brand small {display:none;}}
@media (max-height: 740px) {
    [data-testid="stVerticalBlock"] {gap:8px;}
    table.figures th, table.figures td {padding:3px 6px;}
    .block-container {padding: 6px 3%;}
    .kpi {padding: 2px 12px;}
    [data-testid="stMarkdownContainer"] li p {font-size:14px; line-height:1.35;}
}
</style>
""")


def money(value):
    if value is None:
        return "N/A"
    return ("-" if value < 0 else "") + f"₹{abs(value):,.0f}"


@st.cache_data(ttl=300)
def load_month(month):
    return get_monthly_report_data(month)


def color(value):
    if value is None or value == 0:
        return "#42566C"
    return "#08796C" if value > 0 else "#C42D36"


def get_advice(data):
    # The model chooses checks. Only our own wording reaches the report.
    options = {}
    for row in data["category_comparison"]:
        name = row["category"]
        options[name] = [
            "Compare units sold and average selling price by subcategory.",
            "Rank states by revenue to see where sales are concentrated.",
            "Compare profit margins across subcategories to identify low-margin sales."
        ]
        if row["profit"] < 0:
            options[name].append("Identify the products responsible for the largest losses.")
        if (row["revenue_change"] or 0) < 0:
            options[name].append("Check whether fewer orders or smaller baskets explain the decline.")

    result = Groq().chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": (
                "Rank categories by urgency for a retail analyst. Prioritise losses and sales declines. "
                "Pick a different relevant check for each category. Return only a JSON object in priority order "
                "mapping every category name to its zero-based option index. Null means unavailable."
            )},
            {"role": "user", "content": json.dumps({"metrics": data, "options": options}, default=str)}
        ]
    )
    choices = json.loads(result.choices[0].message.content)
    if not isinstance(choices, dict) or choices.keys() != options.keys():
        raise ValueError("Invalid category selection")
    lines = []
    used = set()
    for number, (name, index) in enumerate(choices.items(), 1):
        if type(index) is not int or not 0 <= index < len(options[name]):
            raise ValueError("Invalid recommendation")
        # Keep the first choice and replace repeated checks with unused ones.
        check = options[name][index]
        if check in used:
            check = next(item for item in options[name] if item not in used)
        used.add(check)
        lines.append(f"{number}. **{name}** — {check}")
    return "\n".join(lines)

# Header and month selector for the project's financial year
title, selector, generate, download = st.columns([4, 1.6, 1.5, 1.5], vertical_alignment="center")
title.html('<div class="brand">RevenueIQ <small>AI-powered revenue &amp; profitability analytics</small></div>')
months = [f"2018-{m:02}" for m in range(4, 13)] + ["2019-01", "2019-02", "2019-03"]
month = selector.selectbox("Reporting month", months, index=10, label_visibility="collapsed",
                           format_func=lambda m: datetime.strptime(m, "%Y-%m").strftime("%B %Y"))

try:
    data = load_month(month)
except Exception:
    st.error("Could not load this month. Check MySQL and your .env settings.")
    st.stop()

sales = data["monthly_performance"]
rows = data["category_comparison"]
growth = sales["mom_growth_pct"]

# Margin is unavailable when revenue is zero.
margin = 100 * sales["profit"] / sales["revenue"] if sales["revenue"] else None
margin_text = f"{margin:.2f}%" if margin is not None else "N/A"
growth_text = f"{growth:+.2f}%" if growth is not None else "N/A"
cards = [
    ("Revenue", money(sales["revenue"]), "#2563EB"),
    ("Profit", money(sales["profit"]), color(sales["profit"])),
    ("Profit margin", margin_text, color(margin)),
    ("Revenue change", money(sales["revenue_change"]), color(sales["revenue_change"])),
    ("Monthly growth", growth_text, color(growth))
]
for column, (label, value, shade) in zip(st.columns(5), cards):
    column.html(f'<div class="kpi">{label}<strong style="color:{shade}">{value}</strong></div>')

# Two charts for the selected month
names = [r["category"] for r in rows]
left, right = st.columns([55, 45])

def show_chart(column, chart, title):
    chart.update_layout(
        title=dict(text=f"<b>{title}</b>", font_size=15, x=0, xref="container", xanchor="left", pad=dict(l=0,t=10), y=1, yanchor="top"),
        height=178, margin=dict(l=95 if column is right else 65, r=22, t=43, b=30),
        paper_bgcolor="white", plot_bgcolor="white", font_color="#102A43",
        legend=dict(orientation="h", x=1, xanchor="right", y=1.28, yanchor="top"),
        hoverlabel=dict(bgcolor="white", font_color="#102A43")
    )
    column.plotly_chart(chart, theme=None, config={"displayModeBar": False})

revenue = go.Figure()
if sales["previous_month_revenue"] is not None:
    revenue.add_bar(name="Previous", x=names, y=[r["previous_revenue"] for r in rows],
                    marker_color="#94A3B8")
revenue.add_bar(name="Selected", x=names, y=[r["revenue"] for r in rows],
                marker_color="#2563EB")
revenue.update_traces(hovertemplate="%{x} · ₹%{y:,.0f}")
revenue.update_layout(barmode="group", bargap=0.35)
revenue.update_yaxes(tickprefix="₹", gridcolor="#E2E8F0", rangemode="tozero")
show_chart(left, revenue, "Category revenue")

profits = [r["profit"] for r in rows]
colors = ["#0D9488" if value >= 0 else "#DC2626" for value in profits]
profit = go.Figure()
profit.add_bar(y=names, x=profits, orientation="h", marker_color=colors,
               text=[money(p) for p in profits], textposition="outside",
               cliponaxis=False, hovertemplate="%{y} · %{text}<extra></extra>")
limit = max([abs(float(p)) for p in profits] + [1]) * 1.35
profit.update_xaxes(range=[-limit if min(profits, default=0)<0 else 0,
                           limit if max(profits, default=0)>0 else 0.15*limit],
                    visible=False)
profit.update_yaxes(autorange="reversed")
profit.update_layout(bargap=0.48, showlegend=False)
show_chart(right, profit, "Category profit / loss")

# Exact figures for the same categories shown in the charts
table, summary = st.columns([55, 45])
table.markdown("**Category performance**")
html = """<table class="figures"><thead><tr><th>Category</th><th>Previous revenue</th>
<th>Revenue</th><th>Profit</th><th>Revenue change</th></tr></thead><tbody>"""
for row in rows:
    html += f"<tr><td>{escape(row['category'])}</td>"
    for field in ["previous_revenue", "revenue", "profit", "revenue_change"]:
        value = row[field]
        shade = color(value) if field in ("profit", "revenue_change") else "#102A43"
        html += f'<td style="color:{shade}">{money(value)}</td>'
    html += "</tr>"
table.html(html + "</tbody></table>")

summary.markdown("**Key findings**")
findings = []
if rows:
    top = max(rows, key=lambda r: r["revenue"])
    findings.append(f"{top['category']} led sales with {money(top['revenue'])}.")
    best = max(rows, key=lambda r: r["profit"])
    worst = min(rows, key=lambda r: r["profit"])
    if best["profit"] < 0:
        findings.append(f"All categories lost money. {best['category']} had the smallest loss ({money(-best['profit'])}).")
        share = 100 * worst["profit"] / sum(profits)
        findings.append(f"{worst['category']} accounted for {share:.1f}% of total losses.")
    elif worst["profit"] < 0:
        findings.append(f"{worst['category']} had the largest loss ({money(-worst['profit'])}).")
    elif best["profit"] > 0:
        findings.append(f"{best['category']} led profit with {money(best['profit'])}.")
    else:
        findings.append("All categories broke even.")

changes = [r for r in rows if r["revenue_change"] is not None]
if changes and len(findings) < 3:
    driver = max(changes, key=lambda r: abs(r["revenue_change"]))
    total_change = sales["revenue_change"]
    if total_change and total_change < 0 and all(r["revenue_change"] <= 0 for r in changes) and sum(r["revenue_change"] for r in changes) == total_change:
        share = 100 * driver["revenue_change"] / total_change
        findings.append(f"{driver['category']} accounted for {share:.1f}% of the revenue decline.")
    else:
        findings.append(f"Largest revenue change was {money(driver['revenue_change'])} in {driver['category']}.")
elif not changes and len(findings) < 3:
    findings.append("No previous month available for comparison.")
notes = "\n".join("- " + line for line in findings)
summary.markdown(notes)

output = st.container()
# Only call AI when the user clicks. Keep the result when downloading.
report_key = "unique-checks:" + json.dumps(data, default=str, sort_keys=True)
if generate.button("Generate AI report", type="primary", width="stretch"):
    st.session_state.pop(report_key, None)
    try:
        with st.spinner("Preparing recommendations…"):
            st.session_state[report_key] = get_advice(data)
    except (ValueError, TypeError):
        output.warning("AI selection failed validation. Try generating again.")
    except Exception:
        output.error("Could not reach Groq. Check your API key and connection.")

advice = st.session_state.get(report_key)
output.markdown("**AI-prioritised checks**")
if advice:
    for column, line in zip(output.columns(3), advice.splitlines()):
        column.markdown(line.split(". ", 1)[-1])
    report = (f"# RevenueIQ · {month}\n\n" + format_financials(data) + f"\n\nProfit margin: {margin_text}"
              + "\n\n## Key findings\n" + notes + "\n\n## AI recommendations\n" + advice)
    download.download_button("Download report", report, f"RevenueIQ-{month}.md", "text/markdown", width="stretch")
else:
    download.button("Download report", disabled=True, width="stretch")
    output.caption("Select Generate AI report for three checks based on this month's figures.")
