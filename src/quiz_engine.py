import random
import streamlit as st
from src.config import PASSING_THRESHOLD, QUESTIONS_PER_ATTEMPT


def init_session_state(all_questions: list[dict]) -> None:
    if "active_questions" not in st.session_state:
        sample_size = min(QUESTIONS_PER_ATTEMPT, len(all_questions))
        st.session_state.active_questions = random.sample(all_questions, sample_size)

    defaults = {
        "current_idx": 0,
        "answers": {},
        "quiz_submitted": False,
        "user_name": "",
        "department": "",
        "show_hint": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_quiz_state(all_questions: list[dict]) -> None:
    sample_size = min(QUESTIONS_PER_ATTEMPT, len(all_questions))
    st.session_state.active_questions = random.sample(all_questions, sample_size)
    st.session_state.current_idx = 0
    st.session_state.answers = {}
    st.session_state.quiz_submitted = False
    st.session_state.show_hint = False


def calculate_results(questions: list[dict], user_answers: dict) -> dict:
    total = len(questions)
    correct = sum(
        1 for q in questions if user_answers.get(q["id"]) == q["answer"]
    )
    accuracy = round((correct / total) * 100, 1) if total > 0 else 0.0
    passed = accuracy >= PASSING_THRESHOLD

    breakdown = []
    for q in questions:
        chosen = user_answers.get(q["id"], "Unanswered")
        is_correct = chosen == q["answer"]
        breakdown.append(
            {
                "ID": q["id"],
                "Category": q["category"],
                "Difficulty": q["difficulty"],
                "Question": q["question"],
                "Your Answer": chosen,
                "Correct Answer": q["answer"],
                "Status": "Correct" if is_correct else "Incorrect",
                "Explanation": q["explanation"],
            }
        )

    return {
        "total": total,
        "correct": correct,
        "accuracy": accuracy,
        "passed": passed,
        "breakdown": breakdown,
    }
