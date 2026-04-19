import anthropic
import os

def summarizer(state: dict) -> dict:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": (
                f"Based on the following research, write a structured 3-5 paragraph summary about: {state['topic']}\n\n"
                f"{state['raw_research']}"
            )
        }]
    )
    return {**state, "summary": message.content[0].text}
