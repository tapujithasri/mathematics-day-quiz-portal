import streamlit as st
from src.config import (
    APP_SUBTITLE,
    APP_TITLE,
    DEPARTMENTS,
    EVENT_ANNOUNCEMENT,
    QUESTIONS_PATH,
)
from src.data_loader import load_json_data
from src.quiz_engine import (
    calculate_results,
    init_session_state,
    reset_round_state,
    split_questions_by_round,
)
from src.ui_components import render_results_dashboard

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📐",
    layout="centered",
)

all_questions = load_json_data(QUESTIONS_PATH)
rounds = split_questions_by_round(all_questions)
init_session_state()

# --- Header & Official Event Announcement ---
st.title(f"📐 {APP_TITLE}")
st.caption(APP_SUBTITLE)

with st.expander(EVENT_ANNOUNCEMENT["title"], expanded=True):
    st.markdown(EVENT_ANNOUNCEMENT["intro"])
    for activity in EVENT_ANNOUNCEMENT["activities"]:
        st.markdown(f"- {activity}")
    st.markdown(EVENT_ANNOUNCEMENT["closing"])

st.divider()


def render_quiz_round(round_key: str, round_title: str, questions: list[dict]) -> None:
    st.subheader(round_title)
    idx_key = f"{round_key}_idx"
    ans_key = f"{round_key}_answers"
    sub_key = f"{round_key}_submitted"
    hint_key = f"{round_key}_hint"

    if not st.session_state[sub_key]:
        idx = st.session_state[idx_key]
        q = questions[idx]

        progress = (idx + 1) / len(questions)
        st.progress(
            progress,
            text=f"Question {idx + 1} of {len(questions)} | Domain: {q['category']} ({q['difficulty']})",
        )

        st.markdown(f"#### {q['question']}")

        if st.button("💡 Show Clue", key=f"btn_hint_{round_key}_{q['id']}"):
            st.session_state[hint_key] = not st.session_state[hint_key]

        if st.session_state[hint_key]:
            st.info(f"**Clue:** {q['hint']}")

        saved_choice = st.session_state[ans_key].get(q["id"])
        choice_index = q["options"].index(saved_choice) if saved_choice in q["options"] else None

        selected = st.radio(
            "Choose the correct option:",
            q["options"],
            index=choice_index,
            key=f"radio_{round_key}_{q['id']}",
        )

        if selected:
            st.session_state[ans_key][q["id"]] = selected

        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if idx > 0 and st.button("⬅️ Previous", key=f"prev_{round_key}", use_container_width=True):
                st.session_state[idx_key] -= 1
                st.session_state[hint_key] = False
                st.rerun()

        with col3:
            if idx < len(questions) - 1:
                if st.button("Next ➡️", key=f"next_{round_key}", use_container_width=True, disabled=(selected is None)):
                    st.session_state[idx_key] += 1
                    st.session_state[hint_key] = False
                    st.rerun()
            else:
                if st.button(
                    f"Submit {round_title.split(':')[0]} ✅",
                    key=f"submit_{round_key}",
                    type="primary",
                    use_container_width=True,
                    disabled=(selected is None),
                ):
                    st.session_state[sub_key] = True
                    st.rerun()
    else:
        results = calculate_results(questions, st.session_state[ans_key])
        render_results_dashboard(
            results,
            f"{st.session_state.user_name} — {round_title}",
            st.session_state.department,
        )

        if st.button(f"🔄 Retake {round_title.split(':')[0]}", key=f"retake_{round_key}"):
            reset_round_state(round_key)
            st.rerun()


# --- Student Registration Gate ---
if not st.session_state.user_name:
    with st.form("student_registration"):
        st.subheader("Student Registration")
        name = st.text_input("Full Name & Roll Number * (e.g., Ananya Sharma - 23CS104)")
        dept = st.selectbox("Academic Year / Stream", DEPARTMENTS)
        submitted = st.form_submit_button("Enter Quiz Portal 🚀", use_container_width=True)

        if submitted and name.strip():
            st.session_state.user_name = name.strip()
            st.session_state.department = dept
            st.rerun()
        elif submitted:
            st.error("Please enter your Full Name and Roll Number to begin.")
    st.stop()

# --- 3 Quiz Tabs ---
tab1, tab2, tab3 = st.tabs([
    "📝 Quiz 1: Preliminary Quiz",
    "🗺️ Quiz 2: Treasure Hunt",
    "📊 Quiz 3: Model Presentations",
])

with tab1:
    render_quiz_round("quiz_1", "Quiz 1: Preliminary Quiz Competition", rounds["quiz_1"])

with tab2:
    render_quiz_round("quiz_2", "Quiz 2: Mathematics-Themed Treasure Hunt", rounds["quiz_2"])

with tab3:
    render_quiz_round("quiz_3", "Quiz 3: Mathematical Model Presentations", rounds["quiz_3"])
