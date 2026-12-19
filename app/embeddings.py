
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def compute_semantic_similarity(
    resume_text: str,
    jd_text: str
) -> float:

    if not resume_text.strip() or not jd_text.strip():
        raise ValueError(
            "Resume and job description cannot be empty."
        )

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    try:
        embeddings = vectorizer.fit_transform(
            [resume_text, jd_text]
        )
    except ValueError as exc:
        raise ValueError(
            "Unable to compare the documents. "
            "Please provide meaningful text."
        ) from exc

    score = float(
        cosine_similarity(
            embeddings[0],
            embeddings[1]
        )[0][0]
    )

    return round(
        max(0.0, min(100.0, score * 100.0)),
        2
    )
