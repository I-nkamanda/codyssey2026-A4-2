"""Score lexicon matches, with inspectable intensifier and negation rules."""
from dataclasses import asdict, dataclass
import re

from lexicon import LEXICON

TOKENS = re.compile(r"[가-힣A-Za-z0-9]+|[.!?;,。！？]")
INTENSIFIERS = {"매우": 1.8, "너무": 1.5, "정말": 1.5, "진짜": 1.5, "아주": 1.7,
                "완전": 1.8, "엄청": 1.8, "상당히": 1.4, "조금": .65, "약간": .7}
PREFIX_NEGATION = {"안", "못"}
NEGATION_ENDINGS = ("않", "못하", "아니")
SUFFIXES = tuple(sorted(set("""
다 네 요 해 함 한 하 하다 하네 했 했어 했어요 했다 합니다 해요 하네요 겠다 고 지 은 는 어 아
아요 어요 았다 었다 는데 인 듯 음 기 게 이다 이고 이에요 고요 지요 죠 네요 게요 나요
지만 더라 더라고요 던 던데 스럽다 스러웠다 스럽고 스러워요 이었고 였다 은데 았지만
은지 은데 니 면 어서 아서 습니다 겠어요 다니 군요 지만 지는 지도 않다 않았다
""".split()), key=len, reverse=True))
PUNCT = set(".!?;,。！？")
CONTRAST = {"하지만", "그러나", "그런데", "다만"}


@dataclass
class Match:
    surface: str
    lexeme: str
    base: float
    multiplier: float
    negations: int

    @property
    def score(self):
        return self.base * self.multiplier * (-1 if self.negations % 2 else 1)


def find_word(token):
    if token in LEXICON:
        return token
    for ending in SUFFIXES:
        if token.endswith(ending):
            stem = token[:-len(ending)]
            if stem in LEXICON:
                return stem
            if stem + "다" in LEXICON:
                return stem + "다"
    return None


def analyze(text, rules=True):
    tokens = TOKENS.findall(text.lower())
    matched = []
    multiplier = 1.
    pending_negation = 0
    pending_index = -100
    consumed_suffixes = set()
    for index, token in enumerate(tokens):
        if token in PUNCT or token in CONTRAST or index - pending_index > 2:
            multiplier, pending_negation = 1., 0
        if rules and token in PREFIX_NEGATION and index not in consumed_suffixes:
            pending_negation += 1
            pending_index = index
            continue
        if rules and token in INTENSIFIERS:
            multiplier *= INTENSIFIERS[token]
            pending_index = index
            continue
        stem = find_word(token)
        if stem is None:
            continue
        negations = pending_negation
        if rules and token.endswith(("지", "지는", "지도")):
            cursor = index + 1
            # Single explicit double-negation pattern: 좋지 않지 않다.
            while cursor < min(len(tokens), index + 3):
                next_token = tokens[cursor]
                if not next_token.startswith(NEGATION_ENDINGS):
                    break
                negations += 1
                consumed_suffixes.add(cursor)
                cursor += 1
                if not next_token.endswith("지"):
                    break
        matched.append(Match(token, stem, LEXICON[stem], multiplier, negations))
        multiplier, pending_negation = 1., 0
    score = sum(item.score for item in matched)
    label = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    return {"label": label, "score": round(score, 5),
            "matches": [dict(asdict(item), score=item.score) for item in matched]}


if __name__ == "__main__":
    import argparse
    import json
    from extract import extract

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text")
    parser.add_argument("--no-rules", action="store_true")
    args = parser.parse_args()
    print(json.dumps({"information": extract(args.text), "sentiment": analyze(args.text, not args.no_rules)},
                     ensure_ascii=False, indent=2))
