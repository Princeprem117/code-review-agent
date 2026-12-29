# nodes/analyze.py
import json
import httpx
from graph.states import AgentState
from config import OPENROUTER_API_KEY, OPENROUTER_MODEL
from prompts.reviewer_prompt import ANALYZE_PROMPT

async def analyse_node(state: AgentState) -> AgentState:
    """Review changed code using OpenRouter / Claude API."""

    if not state.files:
        return state.model_copy(update={"issues": []})

    all_issues = []

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    for file_data in state.files[:5]:
        file_path = file_data.get("path", "unknown")
        content = file_data.get("content", "")
        language = file_data.get("language", "unknown")

        prompt = ANALYZE_PROMPT.format(
            file_path=file_path,
            language=language,
            content=content
        )

        payload = {
            "model": OPENROUTER_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 1000,
            "temperature": 0.2,
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )

                if response.status_code == 200:
                    result = response.json()
                    content_str = result["choices"][0]["message"]["content"]

                    if "```json" in content_str:
                        content_str = content_str.split("```json")[1].split("```")[0].strip()
                    elif "```" in content_str:
                        content_str = content_str.split("```")[1].split("```")[0].strip()

                    parsed = json.loads(content_str)
                    file_issues = parsed.get("issues", [])
                    for issue in file_issues:
                        issue["file"] = file_path
                    all_issues.extend(file_issues)
                else:
                    print(f"API Error for {file_path}: {response.status_code} - {response.text}")
            except Exception as e:
                print(f"Error analyzing {file_path}: {e}")
                all_issues.append({
                    "file": file_path,
                    "line": 1,
                    "type": "error",
                    "message": f"Failed to analyze file: {str(e)}"
                })

    return state.model_copy(update={"issues": all_issues})
