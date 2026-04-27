import os
import re

import requests


def parse_multiple_flashcards(text: str) -> list[dict]:
    """Parse Q:/A: style flashcards with optional numbered tags and difficulty."""
    flashcards = []
    blocks = re.split(r"(?:^|\n)Q(?:[\d]+)?\s*:", text)

    card_id = 1
    for block in blocks:
        if not block.strip():
            continue

        a_match = re.split(r"(?:^|\n)A(?:[\d]+)?\s*:", block)
        if len(a_match) < 2:
            continue

        question = a_match[0].strip()
        ans_part = a_match[1]

        diff_match = re.split(r"(?:^|\n)Difficulty\s*:", ans_part, flags=re.IGNORECASE)
        answer = diff_match[0].strip()

        difficulty = "Medium"
        if len(diff_match) > 1:
            diff_str = diff_match[1].strip().split()[0].title()
            if diff_str in ["Easy", "Medium", "Hard"]:
                difficulty = diff_str

        if question and answer:
            flashcards.append({
                "id": card_id,
                "question": question,
                "answer": answer,
                "type": "qa",
                "difficulty": difficulty,
            })
            card_id += 1

    return flashcards


def _normalize_question(question: str) -> str:
    return re.sub(r"\s+", " ", question.strip().lower())


def _build_api_prompt(text: str, count: int) -> str:
    return f"""Create {count} high-quality study flashcards from the text below.

Rules:
- Cover the most important concepts.
- Do not repeat questions.
- Keep answers short: 1-2 lines.
- Return only flashcards in this exact format:

Q: <question>
A: <answer>
Difficulty: <Easy|Medium|Hard>

Text:
{text}
"""


def _run_openai_compatible_api(prompt: str) -> str:
    """Call any OpenAI-compatible chat completions API using env vars."""
    api_key = os.environ.get("LLM_API_KEY", "").strip()
    base_url = os.environ.get("LLM_API_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("LLM_MODEL", "gpt-4o-mini").strip()

    if not api_key:
        return ""

    response = requests.post(
        f"{base_url}/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": "You create concise, accurate educational flashcards.",
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 900,
        },
        timeout=25,
    )
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


def _sentence_chunks(text: str) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return [sentence.strip() for sentence in sentences if len(sentence.strip()) > 25]


def _heuristic_card_from_sentence(sentence: str):
    cleaned = sentence.strip().rstrip(".")
    patterns = [
        (r"^(.+?) is the process by which (.+)$", "What is the process by which {0}?", "{1}."),
        (r"^(.+?) is (.+)$", "What is {0}?", "{1}."),
        (r"^(.+?) are (.+)$", "What are {0}?", "{1}."),
        (r"^(.+?) uses (.+?) to (.+)$", "What does {0} use?", "{1} to {2}."),
        (r"^(.+?) use (.+?) to (.+)$", "What do {0} use?", "{1} to {2}."),
        (r"^(.+?) produces (.+)$", "What does {0} produce?", "{1}."),
        (r"^(.+?) produce (.+)$", "What do {0} produce?", "{1}."),
        (r"^(.+?) occurs in (.+)$", "Where does {0} occur?", "{1}."),
        (r"^(.+?) happen in (.+)$", "Where do {0} happen?", "{1}."),
        (r"^(.+?) happens in (.+)$", "Where does {0} happen?", "{1}."),
    ]

    for pattern, q_template, a_template in patterns:
        match = re.match(pattern, cleaned, flags=re.IGNORECASE)
        if match:
            groups = [part.strip() for part in match.groups()]
            return q_template.format(*groups), a_template.format(*groups)

    words = cleaned.split()
    if len(words) < 6:
        return None

    topic = " ".join(words[: min(5, len(words))])
    return f"What is a key idea about {topic}?", cleaned + "."


def _heuristic_flashcards_from_text(
    text: str,
    desired_count: int,
    existing_questions: list[str] | None = None,
) -> list[dict]:
    flashcards = []
    seen_questions = {_normalize_question(question) for question in (existing_questions or [])}

    for sentence in _sentence_chunks(text):
        card = _heuristic_card_from_sentence(sentence)
        if not card:
            continue

        question, answer = card
        normalized_question = _normalize_question(question)
        if normalized_question in seen_questions:
            continue

        seen_questions.add(normalized_question)
        flashcards.append({
            "id": len(flashcards) + 1,
            "question": question,
            "answer": answer[:180],
            "type": "qa",
            "difficulty": "Medium",
        })

        if len(flashcards) >= desired_count:
            break

    return flashcards


def _renumber_cards(cards: list[dict], question_types: list[str]) -> list[dict]:
    for i, card in enumerate(cards):
        card["id"] = i + 1
        card["type"] = question_types[i % len(question_types)]
        card.setdefault("difficulty", "Medium")
    return cards


def generate_flashcards(
    text: str,
    num_cards: int = 10,
    question_types: list[str] | None = None,
    model_name: str = "",
) -> list[dict]:
    """Generate flashcards without requiring a local ML model on Render."""
    if question_types is None:
        question_types = ["qa"]

    truncated_text = text[:4500]
    target_cards = min(max(5, num_cards), 12)
    backend = os.environ.get("LLM_BACKEND", "heuristic").strip().lower()

    flashcards = []

    if backend == "api":
        try:
            prompt = _build_api_prompt(truncated_text, target_cards)
            api_result = _run_openai_compatible_api(prompt)
            flashcards = parse_multiple_flashcards(api_result)
        except Exception:
            # Keep the app usable even if the API key, quota, or provider has an issue.
            flashcards = []

    if len(flashcards) < target_cards:
        heuristic_cards = _heuristic_flashcards_from_text(
            truncated_text,
            desired_count=target_cards - len(flashcards),
            existing_questions=[card["question"] for card in flashcards],
        )
        flashcards.extend(heuristic_cards)

    if not flashcards:
        flashcards.append({
            "id": 1,
            "question": "What is the key idea in this material?",
            "answer": truncated_text[:180] or "No usable study text was provided.",
            "type": "qa",
            "difficulty": "Medium",
        })

    return _renumber_cards(flashcards[:target_cards], question_types)
