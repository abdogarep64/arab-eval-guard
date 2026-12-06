"""Small, editable register dictionaries. A match is evidence for human review."""
from __future__ import annotations

from collections import Counter
from .orthography import normalize


# Each line is a space-separated list of single tokens; phrases use a separate table.
_WORDS = {
    "egyptian": """دلوقتي ازاي عايز عاوز مفيش كده خالص كمان النهارده امبارح
        بكرة لسه عايزة عاوزة عايزين عاوزين ازيك ازيكم إزايك إزيّك أوي
        بتاع بتاعة بتوع بتاعتهم كدهوت علطول معنديش معندناش معرفش
        عارفين فاكرين هاتلي اديني قوللي هبقى هنروح هنشوف حنعمل حنعرف
        بص بصوا أهو أهي أهوم أمال أومال ياستا ياعم مابحبش متقلقش
        معلش ازي حضرتك دلوقت قشطة هنعمل""",
    "gulf": """شلون وشلون وايد الحين ابغى شلونك وشلونك شخبارك شخبارش
        وش وشفيك وشفيكم شالسالفة يبيله يبي تبي تبين يبون نبي أبي
        تبغون تبغى أبشر أبشري أبشروا توك توني توكم توهم هالسالفة
        هالحين شسوي شتبي شتسوين شقاعد شفيه هقوتي ماعليه وشرايك
        وشرايكم شرايك مب موب هني هنيه جذي چذي يسولف نسولف سوالف
        زين خوش باچر حيل شكثر""",
    "levantine": """هلق هلأ هلّق كتير شو بدي هيك منيح منيحة هاد هاي هدول
        هيدول هيدا هيدي بديش بدك بدكن بدن بقدر فيني فيك فيكن قديش
        ليش مشان كرمال لهيك إمتى بكرا مبارح بكير هونيك هون هيك
        عمّال هلقد هالقد لهون ياريت رح رايح رايحة تعا تعي تعوا
        معكن عندكن إلك إلكن عنا شلونكن منيحين بتقدروا بدنا""",
    "msa": """ينبغي يتعين بالتالي حيث سوف إذ إنما حينئذ آنذاك حينذاك إثر
        إزاء بيد لاسيما بمقتضى بموجب علاوة وفقا بناء نظرا إذن إذما
        ثمة هنالك كلاهما كلتاهما اللذان اللذين اللتان اللتين اللواتي اللاتي
        سيتعين يتوجب يستلزم يقتضي تجدر يجدر بالتزامن فحسب تحديدا
        إجمالا ختاما فضلا تبعا جراء بذلك وعليه فيما بينما بمثابة
        لاحقا سلفا بموازاة""",
}
_PHRASES = {
    "egyptian": ("ما تيجي", "إيه الحكاية", "عامل إيه", "مش كده", "يا خبر", "مفيش داعي"),
    "gulf": ("وش السالفة", "عساك بخير", "يعطيك العافية", "وش دعوة", "ما قصرت"),
    "levantine": ("شو بدك", "عم بشتغل", "ما فيني", "شو رأيك", "لهلأ ما", "عن جد"),
    "msa": ("تجدر الإشارة", "على الرغم من", "بناء على", "يتضح مما سبق", "من ثم"),
}
DIALECTS = tuple(_WORDS)
ALIASES = {"arz": "egyptian", "afb": "gulf", "apc": "levantine", "arb": "msa"}
LEX = {name: raw.strip() for name, raw in _WORDS.items()}
_TERMS = {name: frozenset(normalize(raw).split()) for name, raw in _WORDS.items()}
_MULTI = {name: tuple(tuple(normalize(p).split()) for p in phrases) for name, phrases in _PHRASES.items()}


def dialect_name(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("dialect must be a string")
    key = value.strip().lower()
    key = ALIASES.get(key, key)
    if key not in _TERMS:
        raise ValueError(f"Unsupported dialect {value!r}. Choose from {', '.join(DIALECTS)}")
    return key


def marker_evidence(tokens: list[str]) -> tuple[dict[str, int], dict[str, int], dict[str, list[str]]]:
    """Score each distinct marker once, with two points for a matched phrase."""
    counts = Counter(tokens)
    sequences = {width: set(zip(*(tokens[i:] for i in range(width)))) for width in (2, 3, 4)}
    hits, scores, evidence = {}, {}, {}
    for name, vocabulary in _TERMS.items():
        words = set(vocabulary.intersection(counts))
        for token in counts:
            for prefix in ("وال", "بال", "كال", "فال", "لل"):
                if token.startswith(prefix) and token[len(prefix):] in vocabulary:
                    words.add(token[len(prefix):])
        phrases = [" ".join(p) for p in _MULTI[name] if p in sequences[len(p)]]
        hits[name] = sum(counts[word] for word in vocabulary)
        scores[name] = len(words) + 2 * len(phrases)
        evidence[name] = sorted(words.union(phrases))
    return hits, scores, evidence
