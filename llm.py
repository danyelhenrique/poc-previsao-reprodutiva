"""Qualquer API compatível com OpenAI: OpenAI, Gemini, Ollama, LM Studio, vLLM."""
import json
import os
import urllib.request


def llm_on() -> bool:
    return bool(os.getenv("LLM_BASE_URL"))


def llm(system: str, user: str) -> str:
    body = {
        "model": os.getenv("LLM_MODEL", "llama3.1"),
        "temperature": 0,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
    }
    req = urllib.request.Request(
        os.environ["LLM_BASE_URL"] + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"content-type": "application/json", "authorization": "Bearer " + os.getenv("LLM_API_KEY", "local"),
                 **({"Ocp-Apim-Subscription-Key": os.environ["APIM_SUBSCRIPTION_KEY"]} if os.getenv("APIM_SUBSCRIPTION_KEY") else {})},
    )
    with urllib.request.urlopen(req, timeout=60) as res:
        return json.load(res)["choices"][0]["message"]["content"].strip()
