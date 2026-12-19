"""
lexicon.py - loads the slop lexicon for humanize.py and detect.py.

slop.json      English lexicon plus the language-neutral parts (invisible
               characters, typography). Always loaded.
slop_de.json   German lexicon: words, phrases, structural tells and the
               voice/specificity settings that German needs. In German mode
               it replaces the English words, phrases and structures.

Language is picked with --lang en|de|auto. auto counts common German and
English function words and takes whichever wins.
"""

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
LEX_EN = os.path.join(HERE, "slop.json")
LEX_DE = os.path.join(HERE, "slop_de.json")

# Defaults are the original English settings of detect.py.
DEFAULT_VOICE = {
    "contractions": r"\b\w+'(?:s|t|re|ve|ll|d|m)\b",
    "contractions_human": 3.0,
    "pronouns": r"\b(i|me|my|mine|we|us|our|you|your)\b",
}
DEFAULT_SPECIFICITY = {
    "proper": r"(?<![.!?]\s)(?<!^)\b[A-Z][a-z]{2,}\b",
    "human": 6.0,
}

DE_MARKERS = re.compile(
    r"\b(?:und|der|die|das|ist|nicht|ich|du|mit|für|auf|ein|eine|einen|zu|es|"
    r"sich|auch|wir|dass|oder|aber|wenn|dein|deine|mein|meine|wie|was|bei|"
    r"noch|nur|schon|mal|kann|hast|bist)\b", re.IGNORECASE)
EN_MARKERS = re.compile(
    r"\b(?:the|and|is|are|to|of|you|it|that|for|with|this|your|was|have|"
    r"but|not|what|can|just|from|they|my|be)\b", re.IGNORECASE)

ADJ_SUFFIX = r"(e|er|es|en|em)?"
VERB_SUFFIX = r"(e|en|st|t|et|te|ten|test|tet)?"


def detect_lang(text):
    de = len(DE_MARKERS.findall(text)) + 2 * len(re.findall(r"[äöüßÄÖÜ]", text))
    en = len(EN_MARKERS.findall(text))
    return "de" if de > en else "en"


def load(text="", lang="auto", base=LEX_EN, german=LEX_DE):
    """Return (lexicon, lang). The lexicon always has voice and specificity."""
    with open(base, encoding="utf-8") as fh:
        lex = json.load(fh)
    if lang == "auto":
        lang = detect_lang(text)
    if lang == "de":
        with open(german, encoding="utf-8") as fh:
            de = json.load(fh)
        for key in ("language", "words", "phrases", "structures", "voice", "specificity"):
            if key in de:
                lex[key] = de[key]
    lex["voice"] = {**DEFAULT_VOICE, **lex.get("voice", {})}
    lex["specificity"] = {**DEFAULT_SPECIFICITY, **lex.get("specificity", {})}
    return lex, lang


def entry_pattern(entry):
    """Compiled pattern for one words/phrases entry.

    An entry either has `regex` (used as is), or a plain `find`. German
    entries can carry `inflect: adj|verb`; the ending is captured as group 1
    and put back onto the replacement, so "nahtlose" becomes "glatte".
    """
    if entry.get("regex"):
        return re.compile(entry["regex"], re.IGNORECASE | re.MULTILINE)
    core = re.escape(entry["find"]).replace(r"\ ", r"\s+")
    suffix = {"adj": ADJ_SUFFIX, "verb": VERB_SUFFIX}.get(entry.get("inflect"), "")
    return re.compile(r"\b" + core + suffix + r"\b", re.IGNORECASE)


def replacement_for(entry, match):
    repl = entry.get("replace", "")
    if entry.get("inflect") and repl and match.lastindex and match.group(1):
        ending = match.group(1)
        # optimier+en -> verbesser+n: stems on -er/-el drop the e of -en/-et.
        if re.search(r"[^e](?:er|el)$", repl) and ending in ("en", "et"):
            ending = ending[1:]
        repl += ending
    return repl


def at_sentence_start(text, pos):
    before = text[:pos].rstrip(" \t")
    return not before or before[-1] in ".!?\n"
