from typing import Annotated, TypedDict, List, Dict
import operator

class ProjectState(TypedDict):
    # 'Annotated' with 'operator.add' lets us append new files 
    # from different agents without deleting previous ones.
    topic: str
    difficulty: str
    research_paper: str
    code_files: Annotated[List[Dict[str, str]], operator.add]
    test_logs: str
    qa_kit: List[Dict[str, str]]
    status: str