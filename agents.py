# agents.py
import os
from typing import Dict, Any
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

SUPPORTED_MODEL = "llama-3.3-70b-versatile"

def get_llm(temperature: float = 0.3) -> ChatGroq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set.")
    return ChatGroq(api_key=api_key, model=SUPPORTED_MODEL, temperature=temperature)

def _invoke(prompt: str, temperature: float = 0.3):
    llm = get_llm(temperature=temperature)
    return llm.invoke(prompt).content.strip()

# ---------------- Agents ---------------- #

def agent_miscommunication(text: str) -> str:
    prompt = f"""
You are an expert in communication psychology.

Analyze the message and identify:
1) Tone issues (frustration, sarcasm, uncertainty, passive-aggression)
2) Ambiguities / unclear wording
3) What could be misunderstood
4) Missing context
5) A clearer rewritten version

Message:
\"\"\"{text}\"\"\"

Respond in this format:

**Summary:**
...

**Possible Misunderstandings:**
- ...
- ...
- ...

**Emotional Tone:**
...

**Improved Clear Version:**
...
"""
    return _invoke(prompt, temperature=0.4)

def agent_sentiment(text: str) -> Dict[str, Any]:
    """
    Returns graph-friendly JSON: overall sentiment + scores for common emotions [0..1].
    """
    prompt = f"""
You are an emotion/sentiment rater. Rate the message and output STRICT JSON only.

Rules:
- sentiment_label in ["positive","neutral","negative"]
- sentiment_score is a float 0..1 (how strongly it matches the label)
- emotion_scores keys: anger, joy, sadness, fear, frustration, confidence, surprise (each 0..1)
- No extra text. JSON only.

Message:
\"\"\"{text}\"\"\"
Output JSON with this schema:
{{
  "sentiment_label": "...",
  "sentiment_score": 0.0,
  "emotion_scores": {{
    "anger": 0.0,
    "joy": 0.0,
    "sadness": 0.0,
    "fear": 0.0,
    "frustration": 0.0,
    "confidence": 0.0,
    "surprise": 0.0
  }}
}}
"""
    import json
    raw = _invoke(prompt, temperature=0.0)
    try:
        data = json.loads(raw)
    except Exception:
        # Fallback if the model added stray text
        start = raw.find("{")
        end = raw.rfind("}")
        data = json.loads(raw[start:end+1]) if start != -1 and end != -1 else {
            "sentiment_label": "neutral",
            "sentiment_score": 0.5,
            "emotion_scores": {k: 0.0 for k in ["anger","joy","sadness","fear","frustration","confidence","surprise"]}
        }
    # Clamp values
    def clamp(v): 
        try: 
            return max(0.0, min(1.0, float(v)))
        except: 
            return 0.0
    scores = {k: clamp(data.get("emotion_scores", {}).get(k, 0.0)) for k in ["anger","joy","sadness","fear","frustration","confidence","surprise"]}
    return {
        "sentiment_label": data.get("sentiment_label","neutral"),
        "sentiment_score": clamp(data.get("sentiment_score", 0.5)),
        "emotion_scores": scores
    }

def agent_grammar(text: str) -> str:
    prompt = f"""
You are a precise editor.

Check the message for:
- Grammar/spelling issues
- Clarity & concision problems
- Redundancy / rambling
- Weak word choices

Return:
**Issues:**
- ...

**Corrections:**
- "original" → "better"

**Polished Version:**
...
Message:
\"\"\"{text}\"\"\"
"""
    return _invoke(prompt, temperature=0.4)

def agent_context(text: str) -> str:
    prompt = f"""
You infer missing context and assumptions.

For the message, list:
1) Likely intent
2) Hidden assumptions
3) Critical missing info to clarify (as bullet list of questions)

Message:
\"\"\"{text}\"\"\"

Return:
**Likely Intent:** ...
**Assumptions:** 
- ...
**Ask to Clarify:**
- ...
"""
    return _invoke(prompt, temperature=0.4)

def agent_suggested_reply(text: str) -> str:
    prompt = f"""
Write a reply that is:
- Clear, neutral, professional
- Resolves ambiguities by asking concise questions
- Avoids blame or emotion escalation
- Uses simple sentences

Message to reply to:
\"\"\"{text}\"\"\"

Return only the reply text.
"""
    return _invoke(prompt, temperature=0.5)
