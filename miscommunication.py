# miscommunication.py
from typing import Dict, Any
from agents import (
    agent_miscommunication,
    agent_sentiment,
    agent_grammar,
    agent_context,
    agent_suggested_reply,
)

def analyze_message(text: str) -> Dict[str, Any]:
    """
    Run all agents and return a structured dict + a human-friendly report.
    """
    # Run agents
    miscomm = agent_miscommunication(text)
    sentiment = agent_sentiment(text)
    grammar = agent_grammar(text)
    context = agent_context(text)
    reply = agent_suggested_reply(text)

    # Supervisor: merge into a single readable report (Markdown)
    report = f"""
<h3>Summary</h3>
<div>{miscomm.split("**Possible Misunderstandings:**")[0].strip()}</div>

<h3>Possible Misunderstandings</h3>
<div>{extract_section(miscomm, "Possible Misunderstandings", "Emotional Tone")}</div>

<h3>Emotional Tone</h3>
<div>{extract_section(miscomm, "Emotional Tone", "Improved Clear Version")}</div>

<h3>Improved Clear Version</h3>
<div>{extract_section(miscomm, "Improved Clear Version", end=None)}</div>

<hr style="opacity:0.3;margin:16px 0" />

<h3>Grammar & Writing Quality</h3>
<div style="white-space:pre-wrap">{grammar}</div>

<h3>Missing Context & Clarifications</h3>
<div style="white-space:pre-wrap">{context}</div>

<h3>Suggested Reply</h3>
<pre style="white-space:pre-wrap">{reply}</pre>
""".strip()

    return {
        "result": report,                 # for backward-compat with your current frontend
        "sentiment": sentiment,           # for charts
        "sections": {
            "miscommunication": miscomm,
            "grammar": grammar,
            "context": context,
            "suggested_reply": reply,
        }
    }

def extract_section(text: str, start_key: str, end: str | None):
    # naive extractor based on headings like **Title:**
    import re
    def h(name): return rf"\*\*{re.escape(name)}:\*\*"
    start = re.search(h(start_key), text)
    if not start:
        return ""
    start_idx = start.end()
    if end:
        end_m = re.search(h(end), text[start_idx:])
        end_idx = start_idx + end_m.start() if end_m else len(text)
    else:
        end_idx = len(text)
    return text[start_idx:end_idx].strip()
