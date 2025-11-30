
# crew_setup.py
from miscommunication import analyze_message

def run_miscommunication(text: str):
    """
    Kept name for backward-compat with app.py.
    Now returns a dict with:
      - result (HTML string)
      - sentiment (dict)
      - sections (dict)
    """
    return analyze_message(text)
