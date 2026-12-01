import streamlit as st
from src.config import PASSING_THRESHOLD


def split_questions_by_round(all_questions: list[dict]) -> dict[str, list[dict]]:
    return {
        "quiz_1": all_questions[0:20],   # Q01 - Q20: Preliminary Quiz Competition
        "quiz_2": all_questions[20:35],  # Q21 - Q35: Mathematics-Themed Treasure Hunt
        "quiz_3": all_questions[35:50],  # Q36 - Q50: Mathematical Model Presentations
    }


def init_session_state() -> None:
    defaults = {
        "user_name": "",
        "department": "",
        "quiz_1_idx": 0,
        "quiz_1_answers": {},
        "quiz_1_submitted": False,
        "quiz_1_hint": False,
        "quiz_2_idx": 0,
        "quiz_2_answers": {},
        "quiz_2_submitted": False,
        "quiz_2_hint": False,
        "quiz_3_idx": 0,
        "quiz_3_answers": {},
        "quiz_3_submitted": False,
        "quiz_3_hint": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_round_state(round_key: str) -> None:
    st.session_state[f"{round_key}_idx"] = 0
    st.session_state[f"{round_key}_answers"] = {}
    st.session_state[f"{round_key}_submitted"] = False
    st.session_state[f"{round_key}_hint"] = False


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
