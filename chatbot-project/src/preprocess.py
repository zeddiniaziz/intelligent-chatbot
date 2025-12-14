import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import string

# Load stopwords once
stop_words = set(stopwords.words("english"))
punct = set(string.punctuation)

def clean_text(text: str) -> str:
    """
    Clean and normalize text:
    - lowercase
    - remove punctuation
    - remove stopwords
    """

    text = text.lower()

    # Tokenize
    tokens = word_tokenize(text)

    # Filter tokens
    cleaned = [
        t for t in tokens
        if t not in stop_words and t not in punct
    ]

    return " ".join(cleaned)
