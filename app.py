import streamlit as st
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from pathlib import Path
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from graph import run_research

load_dotenv(Path(__file__).parent / "venv" / ".env")

st.set_page_config(page_title="ResearchIQ", layout="wide")
st.title("ResearchIQ")
st.caption("Multi-topic research powered by Tavily + Claude")

topics_input = st.text_area("Enter topics (one per line, max 5):", height=150)
run_btn = st.button("Run Research", type="primary")

if run_btn and topics_input.strip():
    topics = [t.strip() for t in topics_input.strip().splitlines() if t.strip()][:5]

    with st.spinner(f"Researching {len(topics)} topic(s) in parallel..."):
        with ThreadPoolExecutor(max_workers=len(topics)) as executor:
            results = list(executor.map(run_research, topics))

    # ── Stats banner ──────────────────────────────────────────────────────────
    ev_list = [r.get("evaluation", {}) for r in results]
    audit_list = [r.get("audit", {}) for r in results]
    avg_completeness = sum(e.get("completeness_score", 0) for e in ev_list) / len(ev_list)
    avg_confidence = sum(e.get("confidence_score", 0) for e in ev_list) / len(ev_list)
    avg_trust = sum(a.get("trust_score", 0) for a in audit_list) / len(audit_list)
    risk_counts = {"Low": 0, "Medium": 0, "High": 0}
    for e in ev_list:
        risk_counts[e.get("hallucination_risk", "Medium")] += 1
    best = max(results, key=lambda r: r.get("audit", {}).get("trust_score", 0))
    worst = min(results, key=lambda r: r.get("audit", {}).get("trust_score", 0))

    st.subheader("Overall Statistics")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Avg Completeness", f"{avg_completeness:.1f}/10")
    c2.metric("Avg Confidence", f"{avg_confidence:.1f}/10")
    c3.metric("Avg Trust Score", f"{avg_trust:.0f}/100")
    c4.metric("Most Reliable", best["topic"][:25] + ("…" if len(best["topic"]) > 25 else ""))
    c5.metric("Needs Review", worst["topic"][:25] + ("…" if len(worst["topic"]) > 25 else ""))

    # ── Comparison table ──────────────────────────────────────────────────────
    st.subheader("Comparison Summary")
    table_data = []
    for r in results:
        ev = r.get("evaluation", {})
        au = r.get("audit", {})
        table_data.append({
            "Topic": r["topic"],
            "Completeness": ev.get("completeness_score", "N/A"),
            "Confidence": ev.get("confidence_score", "N/A"),
            "Hallucination Risk": ev.get("hallucination_risk", "N/A"),
            "Trust Score": f"{au.get('trust_score', 'N/A')}/100",
        })
    st.dataframe(pd.DataFrame(table_data), use_container_width=True, hide_index=True)

    # ── Charts ────────────────────────────────────────────────────────────────
    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        fig_bar = go.Figure()
        short_labels = [f"T{i+1}" for i in range(len(results))]
        fig_bar.add_trace(go.Bar(name="Completeness", x=short_labels,
                                  y=[r.get("evaluation", {}).get("completeness_score", 0) for r in results],
                                  marker_color="#4C9BE8"))
        fig_bar.add_trace(go.Bar(name="Confidence", x=short_labels,
                                  y=[r.get("evaluation", {}).get("confidence_score", 0) for r in results],
                                  marker_color="#56C596"))
        fig_bar.add_trace(go.Bar(name="Trust Score (/10)", x=short_labels,
                                  y=[r.get("audit", {}).get("trust_score", 0) / 10 for r in results],
                                  marker_color="#F4A261"))
        fig_bar.update_layout(barmode="group", title="Scores by Topic", yaxis_range=[0, 10],
                               legend=dict(orientation="h"), height=350,
                               margin=dict(b=20, t=40))
        st.plotly_chart(fig_bar, use_container_width=True)
        st.markdown("**Topic Key**")
        for i, r in enumerate(results):
            st.markdown(f"- **T{i+1}** — {r['topic']}")

    with col_chart2:
        fig_pie = px.pie(
            names=list(risk_counts.keys()),
            values=list(risk_counts.values()),
            color=list(risk_counts.keys()),
            color_discrete_map={"Low": "#56C596", "Medium": "#F4A261", "High": "#E05C5C"},
            title="Hallucination Risk Distribution"
        )
        fig_pie.update_layout(height=350)
        st.plotly_chart(fig_pie, use_container_width=True)

    # ── Per-topic tabs ─────────────────────────────────────────────────────────
    st.subheader("Topic Details")
    tabs = st.tabs([r["topic"] for r in results])

    for tab, result in zip(tabs, results):
        with tab:
            ev = result.get("evaluation", {})
            au = result.get("audit", {})

            # Evaluation scores
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Completeness", f"{ev.get('completeness_score', 'N/A')}/10")
            col2.metric("Confidence", f"{ev.get('confidence_score', 'N/A')}/10")
            col3.metric("Hallucination Risk", ev.get("hallucination_risk", "N/A"))
            col4.metric("Trust Score", f"{au.get('trust_score', 'N/A')}/100")

            st.markdown(f"**Completeness:** {ev.get('completeness_reason', '')}")
            st.markdown(f"**Confidence:** {ev.get('confidence_reason', '')}")
            st.markdown(f"**Hallucination:** {ev.get('hallucination_reason', '')}")

            st.divider()

            # Summary + Claims side by side
            left, right = st.columns([3, 2])

            with left:
                st.subheader("Summary")
                st.write(result.get("summary", ""))

            with right:
                st.subheader("Claim Verification")
                status_colors = {"verified": "🟢", "partial": "🟡", "unverified": "🔴"}
                for c in au.get("claims", []):
                    icon = status_colors.get(c.get("status", "unverified"), "⚪")
                    url = c.get("source_url") or ""
                    link = f" — [source]({url})" if url and url != "null" else ""
                    st.markdown(f"{icon} {c.get('claim', '')}{link}")

            st.divider()

            # Sources
            st.subheader("Sources & Authenticity")
            auth_colors = {"High": "🟢", "Medium": "🟡", "Low": "🔴"}
            source_rows = []
            for s in au.get("sources", []):
                source_rows.append({
                    "Authenticity": auth_colors.get(s.get("authenticity", ""), "⚪") + " " + s.get("authenticity", ""),
                    "Title": s.get("title", ""),
                    "URL": s.get("url", ""),
                    "Reason": s.get("authenticity_reason", "")
                })
            if source_rows:
                st.dataframe(
                    pd.DataFrame(source_rows),
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "URL": st.column_config.LinkColumn("URL", display_text="Open ↗")
                    }
                )

            st.divider()

            # Real-world applications
            st.subheader("Real-World Applications & Future Use")
            timeline_colors = {"Near-term": "🟢", "Mid-term": "🟡", "Long-term": "🔵"}
            for app in au.get("applications", []):
                icon = timeline_colors.get(app.get("timeline", ""), "⚪")
                st.markdown(f"{icon} **{app.get('domain', '')}** ({app.get('timeline', '')}): {app.get('use_case', '')}")
