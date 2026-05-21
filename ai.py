import base64
from openai import AsyncOpenAI
from config import OPENAI_API_KEY, OPENAI_BASE_URL, AI_MODEL, MAX_TEXT_CHARS
from prompts import PROMPTS

client = AsyncOpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)


def _truncate(text: str) -> str:
    return text[:MAX_TEXT_CHARS] if len(text) > MAX_TEXT_CHARS else text


def _clean_mermaid(raw: str) -> str:
    """Strip markdown fences if the model wraps its output."""
    code = raw.strip()
    if "```mermaid" in code:
        code = code.split("```mermaid", 1)[1].split("```", 1)[0].strip()
    elif code.startswith("```"):
        code = code.split("```", 1)[1].split("```", 1)[0].strip()
    return code


async def _ask(prompt: str, max_tokens: int = 2000) -> str:
    response = await client.chat.completions.create(
        model=AI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content.strip()


async def get_summary(text: str, lang: str) -> str:
    prompt = PROMPTS["summary"][lang].format(text=_truncate(text))
    return await _ask(prompt, max_tokens=2000)


async def get_mindmap(text: str, lang: str) -> str:
    prompt = PROMPTS["mindmap"][lang].format(text=_truncate(text))
    raw = await _ask(prompt, max_tokens=800)
    return _clean_mermaid(raw)


async def get_questions(text: str, lang: str) -> str:
    prompt = PROMPTS["questions"][lang].format(text=_truncate(text))
    return await _ask(prompt, max_tokens=2000)


def mermaid_to_img_url(mermaid_code: str) -> str:
    encoded = base64.urlsafe_b64encode(mermaid_code.encode("utf-8")).decode()
    return f"https://mermaid.ink/img/{encoded}"
