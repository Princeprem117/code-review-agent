from pydantic import BaseModel
from typing import List

class AgentState(BaseModel):
    repo: str
    pr_num: int = 0
    fetch_diff: str = ""
    files: List[dict] = []
    issues: List[dict] = []
    summary: str = ""
    comment_ids: List[int] = []
    completed: bool = False