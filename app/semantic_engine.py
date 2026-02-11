from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")

def get_embedding(text: str):
    return model.encode([text])[0]

def is_duplicate_task(new_normalized_title: str, existing_normalized_titles: list, threshold: float = 0.92):
    """
    Compare new task normalized title with existing normalized titles using cosine similarity.
    Returns (is_duplicate, matching_title, similarity_score)
    """
    if not existing_normalized_titles or not new_normalized_title:
        return False, None, 0.0

    new_vec = get_embedding(new_normalized_title)
    existing_vecs = model.encode(existing_normalized_titles)

    sims = cosine_similarity([new_vec], existing_vecs)[0]
    best_idx = int(np.argmax(sims))
    best_score = float(sims[best_idx])

    if best_score >= threshold:
        return True, existing_normalized_titles[best_idx], best_score

    return False, None, best_score

def find_matching_task_by_similarity(task_title: str, existing_tasks: list, threshold: float = 0.75):
    """
    Find matching task from existing tasks using semantic similarity
    Returns (matching_task_id, similarity_score) or (None, 0.0)
    """
    if not existing_tasks or not task_title:
        return None, 0.0
    
    # Extract normalized titles and IDs
    normalized_titles = []
    task_ids = []
    
    for task in existing_tasks:
        if hasattr(task, 'normalized_title') and task.normalized_title:
            normalized_titles.append(task.normalized_title)
            task_ids.append(task.id)
    
    if not normalized_titles:
        return None, 0.0
    
    # Use the task title directly for comparison (will be normalized internally)
    from app.nlp_engine import normalize_task_title
    normalized_input = normalize_task_title(task_title)
    
    is_dup, matching_title, score = is_duplicate_task(normalized_input, normalized_titles, threshold)
    
    if is_dup:
        # Find the task ID for the matching title
        for i, title in enumerate(normalized_titles):
            if title == matching_title:
                return task_ids[i], score
    
    return None, score
