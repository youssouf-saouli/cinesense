"""Compares sentiment models on labelled film reviews, then saves the winner.

    pip install scikit-learn pandas pyarrow
    python tools/train_sentiment.py

Data, downloaded and never stored in this repository:
- English: Sentiment Labelled Sentences (Kotzias et al., 2015, UCI), CC BY 4.0
- French: Allocine reviews (T. Blard, 2020), published under the MIT licence
tests/data/invented_sentences.csv holds 44 sentences invented for this project, written before the models.

Rule fixed before running: the best average of English and French on the VALIDATION part wins.
What happened: the two tf-idf models came out equal (0.1 point apart). A second rule was then added:
under 1 point of difference, take the better one on short validation reviews that contain a negation.
The test part and the invented sentences never choose.
"""
import csv
import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from routes.sentiment import _LexiconPipeline  # noqa: E402
from sentiment_model import NEGATORS, SentimentModel, words  # noqa: E402

CACHE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / '.cache'
UCI = 'https://archive.ics.uci.edu/static/public/331/sentiment+labelled+sentences.zip'
ALLOCINE = 'https://huggingface.co/datasets/tblard/allocine/resolve/main/allocine/{}-00000-of-00001.parquet'
MARGIN = 0.1  # between 40 % and 60 % the site says "neutral"; fixed in advance, not tuned
CUT = 512     # the site reads the first 512 characters of a review


def get(name, url):
    f = CACHE / name
    if not f.exists():
        CACHE.mkdir(exist_ok=True)
        urllib.request.urlretrieve(url, f)
    return f


def data():
    z = zipfile.ZipFile(get('uci.zip', UCI))
    en = {}
    for site in ('imdb', 'yelp', 'amazon_cells'):
        text = z.read(f'sentiment labelled sentences/{site}_labelled.txt').decode('utf-8')
        rows = [line.rsplit('\t', 1) for line in text.split('\n') if '\t' in line]
        en[site] = pd.DataFrame([(a.strip(), int(b)) for a, b in rows], columns=['text', 'label']).drop_duplicates('text')
    films = en['imdb'].sample(frac=1, random_state=0)
    fr = {s: pd.read_parquet(get(f'{s}.parquet', ALLOCINE.format(s))).set_axis(['text', 'label'], axis=1).drop_duplicates('text')
          for s in ('train', 'validation', 'test')}
    parts = {'test': {'en': films[:300], 'fr': fr['test'].sample(1000, random_state=0)},
             'validation': {'en': films[300:500], 'fr': fr['validation'].sample(1000, random_state=0)}}
    kept_out = set(pd.concat([d for p in parts.values() for d in p.values()]).text)
    train = pd.concat([pd.concat([films[500:], en['yelp'], en['amazon_cells']]).assign(lang='en'),
                       fr['train'].sample(20000, random_state=0).assign(lang='fr')])
    # short reviews with a negation, from the rest of the French validation file (English has too few)
    rest = fr['validation'][~fr['validation'].text.isin(kept_out) & (fr['validation'].text.str.len() <= 150)]
    negated = rest[[bool(NEGATORS & set(words(t))) for t in rest.text]]
    return train[~train.text.isin(kept_out) & ~train.text.isin(set(negated.text))], parts, negated


def judge(model, d):
    """Share of right answers ('neutral' counts as not right), and share of neutral."""
    said = [model(t[:CUT])[0]['label'] for t in d.text]
    right = sum(s == ('POSITIVE' if y else 'NEGATIVE') for s, y in zip(said, d.label))
    return round(right / len(d), 3), round(said.count('NEUTRAL') / len(d), 3)


def train_model(train, path, handle_negation):
    analyzer = words if handle_negation else lambda t: [w.replace('NOT_', '') for w in words(t)]
    vec = TfidfVectorizer(analyzer=analyzer, sublinear_tf=True, min_df=4, max_features=40000)
    # the two languages do not have the same number of examples: give them the same total weight
    is_en = train.lang == 'en'
    weight = is_en.map({True: len(train) / 2 / is_en.sum(), False: len(train) / 2 / (~is_en).sum()})
    clf = LogisticRegression(C=4, max_iter=2000).fit(vec.fit_transform(train.text.str[:CUT]), train.label, weight)
    weights = {w: [round(float(vec.idf_[i]), 3), round(float(clf.coef_[0][i]), 3)] for w, i in vec.vocabulary_.items()}
    weights = {w: v for w, v in weights.items() if v[1]}
    path.write_text(json.dumps({'margin': MARGIN, 'bias': round(float(clf.intercept_[0]), 4), 'weights': weights},
                               ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return SentimentModel(path)


class PlainModel(SentimentModel):
    """Same model, trained without marking the negated words."""

    def positive(self, text):
        import sentiment_model as sm
        keep, sm.words = sm.words, lambda t: [w.replace('NOT_', '') for w in words(t)]
        try:
            return super().positive(text)
        finally:
            sm.words = keep


if __name__ == '__main__':
    train, parts, negated = data()
    invented = pd.DataFrame(csv.DictReader(io.StringIO((ROOT / 'tests/data/invented_sentences.csv').read_text(encoding='utf-8'))))
    invented['label'] = (invented.label == 'positive').astype(int)
    CACHE.mkdir(exist_ok=True)
    train_model(train, CACHE / 'plain.json', False)
    train_model(train, CACHE / 'negation.json', True)
    models = {'always positive': lambda t: [{'label': 'POSITIVE'}],
              'word list, original': _LexiconPipeline(reach=1, accents=True),
              'word list, repaired': _LexiconPipeline(),
              'tf-idf': PlainModel(CACHE / 'plain.json'),
              'tf-idf + negation': SentimentModel(CACHE / 'negation.json')}
    report = {}
    for name, m in models.items():
        r = {f'{p}_{lang}': judge(m, d) for p, langs in parts.items() for lang, d in langs.items()}
        r['short French validation reviews with a negation'] = judge(m, negated)
        r['invented, with negation'] = judge(m, invented[invented.negation == '1'])
        r['invented, without'] = judge(m, invented[invented.negation == '0'])
        report[name] = r
        print(name, r)
    average = {n: (r['validation_en'][0] + r['validation_fr'][0]) / 2 for n, r in report.items()}
    close = [n for n in report if average[n] >= max(average.values()) - 0.01]
    best = max(close, key=lambda n: report[n]['short French validation reviews with a negation'][0])
    print('chosen on validation:', best)
    (ROOT / 'tests/data/sentiment_scores.json').write_text(json.dumps(
        {'columns': '[share right, share neutral]', 'chosen_on_validation': best, 'equal_on_validation': close, 'negated_rows': len(negated), 'train_rows': len(train),
         'test_rows': {k: len(d) for k, d in parts['test'].items()}, 'scores': report}, indent=1), encoding='utf-8')
    if best == 'tf-idf + negation':
        (ROOT / 'backend/sentiment_model.json').write_bytes((CACHE / 'negation.json').read_bytes())
