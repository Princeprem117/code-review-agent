# nodes/chunk_code.py
import re
from graph.states import AgentState

def detect_language(file_path: str) -> str:
    """Detect programming language from file extension."""
    ext = file_path.split('.')[-1].lower()
    languages = {
        'py': 'python',
        'js': 'javascript',
        'ts': 'typescript',
        'java': 'java',
        'go': 'go',
        'rb': 'ruby',
        'rs': 'rust',
        'cpp': 'cpp',
        'c': 'c',
        'cs': 'csharp',
        'php': 'php',
    }
    return languages.get(ext, 'unknown')

async def chunk_code_node(state: AgentState) -> AgentState:
    """Parse diff into individual files.
    
    Input: AgentState with fetch_diff populated
    Output: AgentState with files populated
    """
    
    if not state.fetch_diff:
        return state.model_copy(update={"files": []})
    
    files = []
    lines = state.fetch_diff.split('\n')
    
    current_path = ""
    current_lines = []
    
    # Parse unified diff format
    for line in lines:
        # New file hunk starts with diff --git
        if line.startswith('diff --git'):
            # Save previous file
            if current_path and current_lines:
                files.append({
                    'path': current_path,
                    'content': '\n'.join(current_lines),
                    'language': detect_language(current_path)
                })
            # Extract new file path
            parts = line.split(' b/')
            if len(parts) > 1:
                current_path = parts[1]
            else:
                current_path = "unknown"
            current_lines = []
        
        elif current_path:
            # Skip diff markers (keep content only)
            if line.startswith('+++ ') or line.startswith('--- '):
                continue
            if line.startswith('@@'):
                continue
            if line.startswith('+') or line.startswith('-') or line.startswith(' '):
                # Keep the actual code line (remove leading char)
                current_lines.append(line[1:] if len(line) > 1 else line)
    
    # Don't forget the last file
    if current_path and current_lines:
        files.append({
            'path': current_path,
            'content': '\n'.join(current_lines),
            'language': detect_language(current_path)
        })
    
    # Detect primary language
    primary_lang = 'unknown'
    if files:
        lang_counts = {}
        for f in files:
            lang = f.get('language', 'unknown')
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
        primary_lang = max(lang_counts, key=lang_counts.get)
    
    # Return updated state
    return state.model_copy(update={
        "files": files,
    })