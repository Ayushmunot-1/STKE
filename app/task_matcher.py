from app.nlp_engine import normalize_task_title
from app.semantic_engine import find_matching_task_by_similarity


def match_task(task_title: str, existing_tasks: list, threshold: float = 0.75):
    """
    Match a task title against existing tasks using semantic similarity.
    Returns (matched_task_id, similarity_score) or (None, 0.0)
    """
    if not task_title or not existing_tasks:
        return None, 0.0

    return find_matching_task_by_similarity(task_title, existing_tasks, threshold)
