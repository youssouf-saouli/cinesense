# -*- coding: utf-8 -*-
"""Runs the trained sentiment model with plain Python (no scikit-learn on the server).

tools/train_sentiment.py learns the weights and uses the same words() function."""

import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

NEGATORS = {"not", "no", "never", "nothing", "nobody", "none", "without", "cannot",
            "pas", "jamais", "rien", "aucun", "aucune", "personne", "sans"}
REACH = 3  # a negation changes the next three words


def words(text):
    """'Not a great film' -> not, NOT_a, NOT_great, NOT_film, and the pairs of neighbours."""
    text = unicodedata.normalize('NFKD', text.lower().replace('\u2019', "'"))
    text = ''.join(c for c in text if not unicodedata.combining(c))
    out, left = [], 0
    for w in re.findall(r"[a-z]+(?:'t\b)?|\d+|[.,;:!?]", text):
        if w in '.,;:!?':  # a negation stops at the punctuation
            left = 0
            continue
        out.append(f'NOT_{w}' if left else w)
        left = REACH if w in NEGATORS or w.endswith("n't") else max(left - 1, 0)
    return out + [f'{a} {b}' for a, b in zip(out, out[1:])]


class SentimentModel:
    """TF-IDF + logistic regression. Returns the format of a HuggingFace pipeline."""

    def __init__(self, path=Path(__file__).with_name('sentiment_model.json')):
        data = json.loads(Path(path).read_text(encoding='utf-8'))
        self.weights, self.bias, self.margin = data['weights'], data['bias'], data['margin']

    def positive(self, text):
        """Probability that the text is positive. 0.5 when no word is known."""
        total = norm = 0.0
        for word, n in Counter(words(text)).items():
            if word in self.weights:
                idf, coef = self.weights[word]
                value = (1 + math.log(n)) * idf
                total += value * coef
                norm += value * value
        if not norm:
            return 0.5
        return 1 / (1 + math.exp(-self.bias - total / math.sqrt(norm)))

    def __call__(self, text):
        p = self.positive(text)
        if abs(p - 0.5) < self.margin:
            return [{'label': 'NEUTRAL', 'score': round(1 - 2 * abs(p - 0.5), 4)}]
        return [{'label': 'POSITIVE' if p > 0.5 else 'NEGATIVE', 'score': max(p, 1 - p)}]
