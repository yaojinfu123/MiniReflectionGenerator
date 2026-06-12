import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


DASHSCOPE_BASE = "https://dashscope.aliyuncs.com/compatible-mode/v1"

MODEL_REGISTRY = [
    {"name": "qwen-plus",            "base": DASHSCOPE_BASE},
    {"name": "qwen-long",            "base": DASHSCOPE_BASE},
    {"name": "qwen-vl-plus",         "base": DASHSCOPE_BASE},
    {"name": "qwen-flash",           "base": DASHSCOPE_BASE},
    {"name": "deepseek-v3.1",        "base": DASHSCOPE_BASE},
    {"name": "qwen3.6-max-preview",  "base": DASHSCOPE_BASE},
    {"name": "qwen-plus-latest",     "base": DASHSCOPE_BASE},
]

MODEL_CALL_TIMEOUT = 30


class ReflectRequest(BaseModel):
    text: str


def get_client(api_key, base_url=None):
    kwargs = {"api_key": api_key}
    if base_url:
        kwargs["base_url"] = base_url
    return OpenAI(**kwargs)


PROMPT_TEMPLATE = """You are a gentle reflection assistant. The user will share a journal entry or personal feeling. Your job is to respond in JSON format.

Rules:
- The response language MUST match the input language (Chinese input -> Chinese output, English input -> English output)
- Return ONLY a valid JSON object with no extra text, no markdown, no code fences

IMPORTANT - Input Quality Check:
If the user's input lacks emotional content or personal expression (e.g., pure factual statements like "today I ate rice", "hello", "1+1=2", random words, or text with no discernible feeling), you MUST return this JSON instead:
{{"needs_more_emotion": true, "hint": "A gentle, warm suggestion in the user's language asking them to share more about their feelings or personal experience, with specific guidance on what they could add."}}

If the input contains sufficient emotional or personal content, return exactly these keys:
{{"summary": "...", "key_emotion": "...", "gentle_next_step": "..."}}

Definitions:
- "summary": A concise 1-2 sentence summary of what the user expressed and how they felt
- "key_emotion": A short phrase identifying the core emotion (e.g. "self-doubt", "anxiety", "relief")
- "gentle_next_step": A warm, actionable, and gentle suggestion for what the user could do next (1-2 sentences)

User input:
{text}

Respond with JSON only:"""


def strip_code_fences(text):
    """Safely remove markdown code fences from model output."""
    text = text.strip()
    if text.startswith("```"):
        first_newline = text.find("\n")
        if first_newline != -1:
            text = text[first_newline + 1:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
    return text


def call_model(api_key, model_cfg, prompt):
    """Call a single model. Returns (result_dict, error_string). error_string is None on success."""
    try:
        response = get_client(api_key, model_cfg["base"]).chat.completions.create(
            model=model_cfg["name"],
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=500,
            timeout=MODEL_CALL_TIMEOUT,
        )
    except Exception as e:
        error_msg = str(e).lower()
        if "authentication" in error_msg or "api key" in error_msg:
            return None, "API Key invalid"
        if "rate limit" in error_msg:
            return None, "Rate limit exceeded"
        if "quota" in error_msg:
            return None, "Quota exceeded"
        if "timeout" in error_msg or "timed out" in error_msg:
            return None, "Request timeout"
        if "does not exist" in error_msg or ("model" in error_msg and "not" in error_msg):
            return None, f"Model {model_cfg['name']} unavailable"
        return None, f"Service error: {e}"

    raw_content = response.choices[0].message.content
    if not raw_content:
        return None, "Empty response from model"

    content = strip_code_fences(raw_content)

    try:
        result = json.loads(content)
    except json.JSONDecodeError:
        return None, "Invalid JSON response"

    if result.get("needs_more_emotion"):
        return {"needs_more_emotion": True, "hint": result.get("hint", "\u8bf7\u8bd5\u7740\u591a\u5206\u4eab\u4e00\u4e9b\u4f60\u7684\u611f\u53d7")}, None

    required_keys = {"summary", "key_emotion", "gentle_next_step"}
    if not required_keys.issubset(result.keys()):
        return None, "Missing required fields"

    return result, None


@app.post("/api/reflect")
async def reflect(req: ReflectRequest):
    if not req.text or not req.text.strip():
        raise HTTPException(status_code=400, detail="\u8bf7\u8f93\u5165\u5185\u5bb9")
    if len(req.text) > 2000:
        raise HTTPException(status_code=400, detail="\u8f93\u5165\u5185\u5bb9\u8fc7\u957f\uff0c\u8bf7\u63a7\u5236\u57282000\u5b57\u7b26\u4ee5\u5185")

    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key or api_key == "sk-your-api-key-here":
        raise HTTPException(status_code=500, detail="API Key \u672a\u914d\u7f6e\uff0c\u8bf7\u5728\u540e\u7aef .env \u6587\u4ef6\u4e2d\u8bbe\u7f6e OPENAI_API_KEY")

    prompt = PROMPT_TEMPLATE.format(text=req.text)

    last_error = None
    for model_cfg in MODEL_REGISTRY:
        result, error = call_model(api_key, model_cfg, prompt)
        if error is None:
            return result
        last_error = error
        print(f"[Model Fallback] {model_cfg['name']} failed: {error}, trying next model...")

    error_map = {
        "API Key invalid": "API Key \u65e0\u6548\uff0c\u8bf7\u68c0\u67e5\u914d\u7f6e",
        "Rate limit exceeded": "\u6240\u6709\u6a21\u578b\u8c03\u7528\u9891\u7387\u5747\u5df2\u8d85\u9650\uff0c\u8bf7\u7a0d\u540e\u91cd\u8bd5",
        "Quota exceeded": "API \u989d\u5ea6\u4e0d\u8db3\uff0c\u8bf7\u68c0\u67e5\u8d26\u6237",
        "Request timeout": "\u6240\u6709\u6a21\u578b\u54cd\u5e94\u8d85\u65f6\uff0c\u8bf7\u7a0d\u540e\u91cd\u8bd5",
        "Invalid JSON response": "\u751f\u6210\u7ed3\u679c\u5f02\u5e38\uff0c\u8bf7\u91cd\u8bd5",
        "Missing required fields": "\u751f\u6210\u7ed3\u679c\u5f02\u5e38\uff0c\u8bf7\u91cd\u8bd5",
        "Empty response from model": "\u6a21\u578b\u8fd4\u56de\u7a7a\u5185\u5bb9\uff0c\u8bf7\u91cd\u8bd5",
    }
    detail = error_map.get(last_error, f"AI \u670d\u52a1\u6682\u65f6\u4e0d\u53ef\u7528\uff0c\u8bf7\u7a0d\u540e\u91cd\u8bd5 ({last_error})")
    raise HTTPException(status_code=500, detail=detail)