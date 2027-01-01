# main.py
from fastapi import FastAPI
from pydantic import BaseModel
from graph.reviewer_graph import graph
from graph.states import AgentState

app = FastAPI(title="Code Review Agent")

class ReviewRequest(BaseModel):
    repo: str
    pr_num: int

@app.post("/review")
async def review_pr(request: ReviewRequest):
    """Trigger code review for a PR."""
    initial_state = AgentState(repo=request.repo, pr_num=request.pr_num)
    result = await graph.ainvoke(initial_state)
    return {
        "completed": result["completed"],
        "issues": len(result["issues"]),
        "comment_ids": result["comment_ids"]
    }

@app.get("/")
async def health_check():
    return {"status": "ready"}
