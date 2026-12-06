"""Offline heuristic Arabic response evaluation."""
import re
import unicodedata as ud
from collections import Counter

LEX = {'egyptian': 'دلوقتي ازاي عايز عاوز مفيش كده خالص', 'gulf': 'شلون وايد الحين ابغى وشلون', 'levantine': 'هلق كتير شو بدي هيك منيح', 'msa': 'ينبغي يتعين بالتالي حيث سوف'}

def normalize(text):
    return ''.join(c for c in ud.normalize('NFKC', text) if not ud.combining(c) and c != 'ـ').translate(str.maketrans('أإآىة','ااايه'))

def evaluate(text, dialect='msa'):
    if dialect not in LEX: raise ValueError('Unsupported dialect')
    if not isinstance(text, str): raise TypeError('Expected text')
    prose = re.sub(r'```.*?```|`[^`]*`|https?://\S+', ' ', text, flags=re.S)
    words = re.findall(r'[\u0621-\u064a]+', normalize(prose))
    counts = Counter(words)
    hits = {k: sum(counts[w] for w in normalize(v).split()) for k,v in LEX.items()}
    flags = []
    if not words: flags.append('NO_ARABIC')
    if re.search(r'[\u3040-\u30ff\u4e00-\u9fff\u0400-\u04ff]', prose): flags.append('UNEXPECTED_SCRIPT')
    letters = [c for c in prose if c.isalpha()]
    ratio = sum('LATIN' in ud.name(c,'') for c in letters)/max(1,len(letters))
    if ratio > .2: flags.append('LATIN_RATIO')
    total = sum(hits.values())
    if total >= 2 and (total-hits[dialect])/total > .6: flags.append('POSSIBLE_DIALECT_DRIFT')
    grams = list(zip(words,words[1:],words[2:]))
    if len(grams)>=7 and 1-len(set(grams))/len(grams)>.3: flags.append('REPETITION')
    return {'dialect':dialect,'marker_counts':hits,'arabic_words':len(words),'latin_ratio':round(ratio,4),'flags':flags,'passed':not flags}
