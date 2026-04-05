"""
Parsing using MeCab for Korean.

Uses python-mecab-ko (https://github.com/luke4j/mecab-ko-python) package and
MeCab to do parsing.

Includes classes:

- KoreanParser

"""

import re
from typing import List

try:
    from mecab import MeCab
except ImportError:
    MeCab = None

from lute.parse.base import ParsedToken, AbstractParser


class KoreanParser(AbstractParser):
    """
    Korean parser using MeCab.

    This is only supported if mecab-ko and python-mecab-ko are installed.
    """

    _is_supported = None

    @classmethod
    def is_supported(cls):
        """
        True if a MeCab can be instantiated, otherwise false.
        """
        if cls._is_supported is not None:
            return cls._is_supported

        if MeCab is None:
            cls._is_supported = False
            return cls._is_supported

        try:
            mecab = MeCab()
            cls._is_supported = True
        except Exception:  # pylint: disable=bare-except
            cls._is_supported = False

        return cls._is_supported

    @classmethod
    def name(cls):
        return "Korean"

    def get_parsed_tokens(self, text: str, language) -> List[ParsedToken]:
        "Parse the string using MeCab."
        text = re.sub(r"[ \t]+", " ", text).strip()

        valid_pos_tags = {
            "NNG",
            "NNP",
            "NNB",
            "NR",
            "NP",
            "VV",
            "VA",
            "VX",
            "VCP",
            "VCN",
            "MM",
            "MAG",
            "MAJ",
            "IC",
            "NF",
            "NV",
            "NA",
            "NNBC",
            "XR",
        }

        def is_valid_pos(pos_tag):
            if pos_tag in valid_pos_tags:
                return True
            if "+" in pos_tag:
                return any(part in valid_pos_tags for part in pos_tag.split("+"))
            return False

        tokens = []
        mecab = MeCab()
        lines = text.split("\n")

        for i, line in enumerate(lines):
            if i > 0:
                tokens.append(ParsedToken("¶", False, True))

            if not line:
                continue

            parsed = mecab.pos(line)
            pos = 0

            for word, pos_tag in parsed:
                if word == "EOS":
                    continue

                start_idx = line.find(word, pos)
                if start_idx == -1:
                    tokens.append(ParsedToken(line[pos:], False, False))
                    break

                if start_idx > pos:
                    tokens.append(ParsedToken(line[pos:start_idx], False, False))

                is_eos = "SF" in pos_tag or word in language.regexp_split_sentences
                is_word = is_valid_pos(pos_tag)

                if word != "":
                    tokens.append(ParsedToken(word, is_word, is_eos))

                pos = start_idx + len(word)

            if pos < len(line):
                tokens.append(ParsedToken(line[pos:], False, False))

        return tokens

    def get_reading(self, text: str):
        """
        Get the pronunciation for the given text.

        Returns None as Korean reading is complex and requires
        additional configuration.
        """
        return None
