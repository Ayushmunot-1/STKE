"""Quick test of NLP extraction with multiple text samples."""
from app.nlp_engine import extract_tasks_and_decisions


def test(label, text):
    print(f"\n{'=' * 60}")
    print(f"TEST: {label}")
    print(f"{'=' * 60}")
    tasks, decisions = extract_tasks_and_decisions(text)
    print(f"TASKS: {len(tasks)}")
    for i, t in enumerate(tasks, 1):
        print(f"  {i}. {t['title']}")
        print(f"     Owner: {t.get('owner')} | Deadline: {t.get('deadline')} | Priority: {t['priority']} | Urgency: {t['urgency']}")
    print(f"DECISIONS: {len(decisions)}")
    for d in decisions:
        print(f"  - {d['decision_text']}")


# Test 1: Professor email
test("Professor Email", """Dear Students,

Your interview for the internship opportunity is scheduled for Friday, 6 February 2026.
The interview link will be shared in the morning.

Prepare accordingly.

--
Thanks and Regards,
Mr. Dhananjay Bhagat
Assistant Professor
Department of CSE(AI), VIT Pune""")


# Test 2: Meeting notes with tasks + decisions + dependencies
test("Meeting Notes", """John will prepare the PPT by tomorrow 6 PM. After preparing the PPT, send it to Sarah. We decided to use PostgreSQL. Sarah needs to review the contract by Friday. Once the contract is reviewed, submit it to legal team. The team agreed to extend the deadline.""")


# Test 3: Technical task assignment
test("Technical Email", """Deploy the backend to AWS by next week. After deployment, notify the QA team. We finalized the testing approach. Please create the API documentation before the review meeting.""")
