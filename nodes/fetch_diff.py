import httpx
from graph.states import AgentState

async def fetch_diff_node(state : AgentState) -> AgentState :
    """ fetch PR differnece from github.
    Input : AgentState with repo and pr-num
    Output : AgentState with fetch_diff populated 
    """
    GITHUB_TOKEN = ""

    url = f"https://api.github.com/repos/{state.repo}/pulls/{state.pr_num}"

    headers = {
        "Authorization" : f"Bearer {GITHUB_TOKEN}",
        "Accept" : "application/vnd.github.v3+json",
    }

    async with httpx.AsyncClient() as client :
        response = await client.get(url , headers=headers)
        response.raise_for_status()
        pr_data = response.json()

    diff_url = f"https://api.github.com/repos/{state.repo}/compare/{pr_data['base']['sha']}...{pr_data['head']['sha']}"

    async with httpx.AsyncClient() as client:
        diff_response = await client.get(diff_url, headers=headers)
        diff_response.raise_for_status()
        diff_data = diff_response.json()

    patches = []
    for file in diff_data.get("files", []):
        if "patch" in file:
            patches.append(file["patch"])
    
    new_diff = "\n".join(patches)

    return state.model_copy(update={"fetch_diff": new_diff})