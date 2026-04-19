import anthropic
import os
import json

def evaluator(state: dict) -> dict:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        messages=[{
            "role": "user",
            "content": (
                "Evaluate the following summary against the source research. "
                "Respond ONLY with valid JSON using exactly these keys:\n"
                '{"completeness_score": <0-10>, "completeness_reason": "<one sentence>", '
                '"confidence_score": <0-10>, "confidence_reason": "<one sentence>", '
                '"hallucination_risk": "<Low|Medium|High>", "hallucination_reason": "<one sentence>"}\n\n'
                f"TOPIC: {state['topic']}\n\nSOURCE RESEARCH:\n{state['raw_research']}\n\nSUMMARY:\n{state['summary']}"
            )
        }]
    )
    raw = message.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    evaluation = json.loads(raw.strip())
    return {**state, "evaluation": evaluation}
