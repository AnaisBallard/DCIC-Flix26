import re
from dataclasses import dataclass


@dataclass(frozen=True)
class InferredRating:
    rating: int | None
    confidence: float
    reason: str


_POSITIVE_WORDS = {
    "excellent", "excelente", "great", "greatest", "good", "buena", "bueno",
    "wonderful", "maravillosa", "maravilloso", "amazing", "increible",
    "love", "lovely", "adoro", "favorite", "favorita", "perfect", "perfecta",
    "best", "mejor", "fun", "divertida", "divertido", "enjoy", "disfrute",
}
_NEGATIVE_WORDS = {
    "awful", "bad", "boring", "terrible", "horrible", "hate", "worst",
    "mala", "malo", "aburrida", "aburrido", "pésima", "pesima", "odio",
    "basura", "desastre", "decepcionante", "decepcion", "lamentable", "lenta", "lento",
}
_WORD_PATTERN = re.compile(r"[a-záéíóúüñ]+", re.IGNORECASE)
_EMAIL_PATTERN = re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
_PHONE_PATTERN = re.compile(r"(?<!\w)\+?[\d(][\d\s().-]{7,}\d(?!\w)")
_URL_PATTERN = re.compile(r"\bhttps?://\S+", re.IGNORECASE)


def infer_ratings(comments: list[str]) -> list[InferredRating]:
    results: list[InferredRating] = []
    for comment in comments:
        words = _WORD_PATTERN.findall(comment.casefold())
        positive = sum(word in _POSITIVE_WORDS for word in words)
        negative = sum(word in _NEGATIVE_WORDS for word in words)
        score = positive - negative

        if score > 0:
            rating = min(5, 3 + score)
        elif score < 0:
            rating = max(1, 3 + score)
        else:
            rating = None

        evidence_count = positive + negative
        confidence = 0.0 if evidence_count == 0 else abs(score) / evidence_count
        if rating is None:
            reason = "No clear positive or negative sentiment words were found."
        else:
            tone = "positive" if score > 0 else "negative"
            reason = f"Simple lexicon result: {positive} positive and {negative} negative {tone} words."

        results.append(InferredRating(rating=rating, confidence=confidence, reason=reason))
    return results


def redact_comment(comment: str, *, max_length: int | None = None) -> str:
    redacted = _EMAIL_PATTERN.sub("[redacted email]", comment)
    redacted = _PHONE_PATTERN.sub("[redacted phone]", redacted)
    redacted = _URL_PATTERN.sub("[redacted URL]", redacted)
    return redacted if max_length is None else redacted[:max_length]
