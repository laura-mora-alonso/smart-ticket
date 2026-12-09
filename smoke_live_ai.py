"""Opt-in live provider smoke test; requires user-supplied local environment.
Makes one potentially billable request using fictional text, never logs secrets.
"""
import os
from app import classify_with_source
if __name__ == "__main__":
    if not os.getenv("OPENAI_API_KEY") or not os.getenv("SMARTTICKET_AI_MODEL"):
        raise SystemExit("Set OPENAI_API_KEY and SMARTTICKET_AI_MODEL in your local environment.")
    os.environ["SMARTTICKET_AI_ENABLED"]="1"
    os.environ.pop("SMARTTICKET_CLASSIFIER",None)
    category,priority,source=classify_with_source("VPN outage","Fictional test: office VPN unavailable.")
    if source!="llm":
        raise SystemExit("Live provider call failed or returned invalid output; rule fallback was used.")
    print(f"Live model responded: category={category}, priority={priority}, source={source}")
