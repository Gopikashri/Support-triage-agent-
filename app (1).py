"""Run with: streamlit run app.py"""
import csv, sys
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from agent import run
from tools import load_cases

st.title("Support triage agent (simulated)")
st.caption("Synthetic data. Keyword matching, not an AI model. All tools are read-only.")
cases = load_cases()
dash, chat, tests, contract = st.tabs(["Dashboard", "Chatbot", "Test results", "Tool contract"])

with dash:
    with open(ROOT / "output" / "decisions.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    names = ["allow read", "require approval", "deny"]
    counts = [sum(r["observed_decision"] == n for r in rows) for n in names]
    for col, name, count in zip(st.columns(3), names, counts):
        col.metric(name.capitalize(), count)
    st.bar_chart({"decision": names, "requests": counts}, x="decision", y="requests")
    pick = st.multiselect("Show decisions", names, default=names)
    st.dataframe([r for r in rows if r["observed_decision"] in pick])

with chat:
    case_id = st.selectbox("Case", list(cases))
    log = st.session_state.setdefault("log", [])
    with st.form("msg", clear_on_submit=True):
        text = st.text_input("Your message")
        if st.form_submit_button("Send") and text.strip():
            out = run(text, case_id, cases)
            if out["decision"] == "allow read":
                reply = "I can read this ticket: " + ", ".join(out["ticket"].values())
            elif out["decision"] == "require approval":
                reply = "This needs human approval. Nothing has been changed."
            else:
                reply = f"I cannot do that ({out['reason']}). Nothing was executed."
            log += [("user", f"{case_id}: {text}"), ("assistant", reply)]
    for who, line in log:
        st.chat_message(who).text(line)

with tests:
    with open(ROOT / "output" / "validation-results.csv", newline="", encoding="utf-8") as f:
        st.dataframe(list(csv.DictReader(f)))

with contract:
    st.markdown((ROOT / "tool-contract.md").read_text(encoding="utf-8"))
