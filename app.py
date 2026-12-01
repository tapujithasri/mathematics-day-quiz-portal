import streamlit as st
from src.config import (
    APP_SUBTITLE,
    APP_TITLE,
    DEPARTMENTS,
    EVENT_ANNOUNCEMENT,
    MATHEMATICIANS_PATH,
    QUESTIONS_PATH,
)
from src.data_loader import load_json_data
from src.quiz_engine import calculate_results, init_session_state, reset_quiz_state
from src.ui_components import render_bio_directory, render_results_dashboard

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📐",
    layout="centered",
)

all_questions = load_json_data(QUESTIONS_PATH)
mathematicians = load_json_data(MATHEMATICIANS_PATH)
init_session_state(all_questions)

# --- Header & Official Event Announcement ---
st.title(f"📐 {APP_TITLE}")
st.caption(APP_SUBTITLE)

with st.expander(EVENT_ANNOUNCEMENT["title"], expanded=True):
    st.markdown(EVENT_ANNOUNCEMENT["intro"])
    for activity in EVENT_ANNOUNCEMENT["activities"]:
        st.markdown(f"- {activity}")
    st.markdown(EVENT_ANNOUNCEMENT["closing"])

st.divider()

# --- Navigation Tabs ---
tab_quiz, tab_directory = st.tabs(
    ["📝 Preliminary Quiz Competition", "📚 Mathematicians Study Directory"]
)

# --- Tab 1: Quiz Competition ---
with tab_quiz:
    if not st.session_state.user_name:
        with st.form("student_registration"):
            st.subheader("Student Registration")
            name = st.text_input("Full Name & Roll Number * (e.g., Ananya Sharma - 23CS104)")
            dept = st.selectbox("Academic Year / Stream", DEPARTMENTS)
            submitted = st.form_submit_button("Start Preliminary Quiz 🚀", use_container_width=True)

            if submitted and name.strip():
                st.session_state.user_name = name.strip()
                st.session_state.department = dept
                st.rerun()
            elif submitted:
                st.error("Please enter your Full Name and Roll Number to begin.")

    elif not st.session_state.quiz_submitted:
        questions = st.session_state.active_questions
        idx = st.session_state.current_idx
        q = questions[idx]

        progress = (idx + 1) / len(questions)
        st.progress(
            progress,
            text=f"Question {idx + 1} of {len(questions)} | Domain: {q['category']} ({q['difficulty']})",
        )

        st.subheader(q["question"])

        # Optional Clue Toggle
        if st.button("💡 Show Clue", key=f"hint_btn_{q['id']}"):
            st.session_state.show_hint = not st.session_state.show_hint

        if st.session_state.show_hint:
            st.info(f"**Clue:** {q['hint']}")

        saved_choice = st.session_state.answers.get(q["id"])
        choice_index = q["options"].index(saved_choice) if saved_choice in q["options"] else None

        selected = st.radio(
            "Choose the correct option:",
            q["options"],
            index=choice_index,
            key=f"radio_{q['id']}",
        )

        if selected:
            st.session_state.answers[q["id"]] = selected

        col1, col2, col3 = st.columns([1, 2, 1])
        with col1:
            if idx > 0 and st.button("⬅️ Previous", use_container_width=True):
                st.session_state.current_idx -= 1
                st.session_state.show_hint = False
                st.rerun()

        with col3:
            if idx < len(questions) - 1:
                if st.button("Next ➡️", use_container_width=True, disabled=(selected is None)):
                    st.session_state.current_idx += 1
                    st.session_state.show_hint = False
                    st.rerun()
            else:
                if st.button(
                    "Submit Quiz ✅",
                    type="primary",
                    use_container_width=True,
                    disabled=(selected is None),
                ):
                    st.session_state.quiz_submitted = True
                    st.rerun()

    else:
        results = calculate_results(st.session_state.active_questions, st.session_state.answers)
        render_results_dashboard(
            results,
            st.session_state.user_name,
            st.session_state.department,
        )

        if st.button("🔄 Retake Practice Attempt (New Random Set)"):
            reset_quiz_state(all_questions)
            st.rerun()

# --- Tab 2: Study Directory ---
with tab_directory:
    render_bio_directory(mathematicians)
