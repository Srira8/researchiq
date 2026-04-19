import anthropic
import os
import re

AUDIT_TOOL = {
    "name": "submit_audit",
    "description": "Submit the full research audit results",
    "input_schema": {
        "type": "object",
        "properties": {
            "claims": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "claim": {"type": "string"},
                        "status": {"type": "string", "enum": ["verified", "partial", "unverified"]},
                        "source_url": {"type": "string"}
                    },
                    "required": ["claim", "status", "source_url"]
                }
            },
            "trust_score": {"type": "integer", "minimum": 0, "maximum": 100},
            "sources": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "url": {"type": "string"},
                        "authenticity": {"type": "string", "enum": ["High", "Medium", "Low"]},
                        "authenticity_reason": {"type": "string"}
                    },
                    "required": ["title", "url", "authenticity", "authenticity_reason"]
                }
            },
            "applications": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "domain": {"type": "string"},
                        "use_case": {"type": "string"},
                        "timeline": {"type": "string", "enum": ["Near-term", "Mid-term", "Long-term"]}
                    },
                    "required": ["domain", "use_case", "timeline"]
                }
            }
        },
        "required": ["claims", "trust_score", "sources", "applications"]
    }
}


def auditor(state: dict) -> dict:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    urls = re.findall(r'URL: (https?://\S+)', state["raw_research"])
    titles = re.findall(r'Title: (.+)', state["raw_research"])
    sources_list = "\n".join(f"- {t}: {u}" for t, u in zip(titles, urls))

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        tools=[AUDIT_TOOL],
        tool_choice={"type": "tool", "name": "submit_audit"},
        messages=[{
            "role": "user",
            "content": (
                f"Audit this research summary for topic: {state['topic']}\n\n"
                f"SOURCES USED:\n{sources_list}\n\n"
                f"RAW RESEARCH:\n{state['raw_research']}\n\n"
                f"SUMMARY:\n{state['summary']}\n\n"
                "Extract 5-7 key claims and verify each against the source research. "
                "Score overall trust 0-100. Rate each source authenticity "
                "(High=academic/gov/major news, Medium=industry/established org, Low=unknown/blog). "
                "List 4-5 real-world applications with Near-term/Mid-term/Long-term timelines."
            )
        }]
    )

    audit_data = message.content[0].input
    return {**state, "audit": audit_data}
