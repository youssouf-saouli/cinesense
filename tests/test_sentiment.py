# -*- coding: utf-8 -*-
"""The sentiment model that is shipped."""

import csv
import json
import os

from sentiment_model import SentimentModel, words

HERE = os.path.dirname(__file__)
model = SentimentModel()


def test_a_negation_marks_the_next_words():
    assert words('Not a great film')[:4] == ['not', 'NOT_a', 'NOT_great', 'NOT_film']
    assert words("C'est d\u00e9cevant") == words("c'est decevant")
    assert 'great' in words('Not bad, great')  # stops at the punctuation


def test_known_failures_of_the_old_word_list():
    for text in ('Not a great film', 'not very good', "C'est d\u00e9cevant"):
        assert model(text)[0]['label'] == 'NEGATIVE', text


def test_empty_or_unknown_text_is_neutral():
    for text in ('', '???', 'zzz qqq'):
        assert model(text)[0]['label'] == 'NEUTRAL'


def test_the_published_scores_match_the_shipped_model():
    with open(f'{HERE}/data/invented_sentences.csv', encoding='utf-8') as f:
        rows = [r for r in csv.DictReader(f) if r['negation'] == '1']
    with open(f'{HERE}/data/sentiment_scores.json', encoding='utf-8') as f:
        published = json.load(f)
    right = sum(model(r['text'])[0]['label'].lower() == r['label'] for r in rows) / len(rows)
    assert published['chosen_on_validation'] == 'tf-idf + negation'
    assert round(right, 3) == published['scores']['tf-idf + negation']['invented, with negation'][0]
