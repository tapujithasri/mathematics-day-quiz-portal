import pandas as pd
import streamlit as st
from src.config import TREASURE_HUNT_CLUE


def render_bio_directory(mathematicians: list[dict]) -> None:
    st.subheader("Encyclopedia of Indian Mathematicians")
    st.write("Review key milestones and theorems before taking the preliminary quiz.")

    domains = ["All Domains"] + sorted({m["domain"] for m in mathematicians})
    selected_domain = st.selectbox("Filter by Mathematical Domain", domains)

    filtered = (
        mathematicians
        if selected_domain == "All Domains"
        else [m for m in mathematicians if m["domain"] == selected_domain]
    )

    for person in filtered:
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"### {person['name']}")
                st.caption(f"**Domain:** {person['domain']} | **Signature Work:** *{person['signature_work']}*")
            with col2:
                st.markdown(f"**Era:** `{person['era']}`")

            st.markdown("**Key Contributions:**")
            for item in person["breakthroughs"]:
                st.markdown(f"- {item}")

            st.info(f"**Assessment Clue:** {person['quiz_cue']}")


def render_results_dashboard(results: dict, user_name: str, department: str) -> None:
    st.success(f"Preliminary Quiz Completed — **{user_name}** ({department})")

    c1, c2, c3 = st.columns(3)
    c1.metric("Final Score", f"{results['correct']} / {results['total']}")
    c2.metric("Accuracy", f"{results['accuracy']}%")
    c3.metric("Status", "Qualified ✅" if results["passed"] else "Participated")

    if results["passed"]:
        st.warning(TREASURE_HUNT_CLUE)

    st.divider()
    st.subheader("Question-by-Question Review")

    for row in results["breakdown"]:
        icon = "✅" if row["Status"] == "Correct" else "❌"
        with st.expander(f"{icon} {row['ID']} ({row['Category']}) — {row['Question']}"):
            st.write(f"**Your Answer:** {row['Your Answer']}")
            st.write(f"**Correct Answer:** {row['Correct Answer']}")
            st.info(f"**Explanation:** {row['Explanation']}")

    df = pd.DataFrame(results["breakdown"]).drop(columns=["Explanation"])
    csv_bytes = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Official Participation Certificate & Report (CSV)",
        data=csv_bytes,
        file_name=f"{user_name.lower().replace(' ', '_')}_math_day_report.csv",
        mime="text/csv",
        use_container_width=True,
    )
