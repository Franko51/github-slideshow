---
name: ig-human
description: >-
  Strip the machine fingerprint out of any draft - em dashes, AI slop words,
  invisible watermark characters - and score it against a five-check detection
  panel before it goes out. Use whenever text needs to sound human, when the
  user says humanize, "does this sound like AI", "remove the em dashes",
  "de-slop this", "this sounds like ChatGPT", "klingt nach KI", "KI-Floskeln
  raus", "mach das menschlicher", or before any caption, script, comment,
  reply or DM is shown to the user. Works on English and German text.
---

# ig-human

Two tools live in this folder and they both actually run. Use them. Do not
eyeball this.

```bash
python3 humanize.py draft.txt --report        # clean it, show what changed
python3 detect.py draft.txt                    # score it, five checks
python3 detect.py before.txt after.txt         # prove the delta
python3 humanize.py entwurf.txt --lang de      # force the German lexicon
```

Both scripts take `--lang auto|en|de`. `auto` is the default and picks the
language from the text, so German drafts get the German list without a flag.

Both read `slop.json`: 154 stock words and phrases with plain-English
replacements, 18 invisible character classes, 11 typographic substitutions and
16 structural tells. The last block of each list is Instagram-specific, the
vocabulary that only shows up in captions and voiceovers. It is meant to be
edited. If the user has a word they always use that the lexicon strips, take it
out of the file. German drafts use `slop_de.json` instead (see "Deutsche
Texte" below).

## Why this matters more on Instagram than it looks

Captions are short and scripts get said out loud. A written-sounding line in a
600-character caption is a larger share of the text than the same line in an
essay, and a voiceover that nobody could say naturally is obvious in the first
take. The tell here is not a detector flagging the post. The tell is a person
scrolling past something that reads like a brand, or a creator stumbling over
their own script.

## What gets fixed automatically

**1. Invisible characters.** Zero-width spaces and joiners, word joiners, soft
hyphens, byte-order marks, Unicode tag characters, invisible separators,
non-breaking and narrow spaces. A keyboard does not produce these. They survive
copy-paste, they are invisible in every editor, and they are the most
mechanical thing in generated text. `humanize.py` deletes every one, including
any remaining Unicode format character it does not have a name for.

**2. Typography.** Em dash to comma, en dash to hyphen, curly quotes to
straight, ellipsis to three dots, bullet character to hyphen. The em dash pass
is the one that matters: it collapses the dash to a comma and then cleans up
the double punctuation and orphaned periods that leaves behind.

**3. The slop lexicon.** delve, leverage, robust, seamless, crucial, testament
to, "in today's fast-paced world", plus the Instagram block: "stop scrolling",
"in today's video", "follow for more", "tag someone who needs this", "the
algorithm loves", "run don't walk". Each swapped for a plain word or deleted,
with capitalisation preserved and URLs left untouched.

## What does NOT get fixed automatically

Structural tells get **flagged, not rewritten**, because changing the shape of
a sentence needs judgement:

- "It's not just X, it's Y" and "not only X but also Y"
- Rule-of-three triads
- Rhetorical one-word question lines: "The result?"
- The video preamble: "in this video I'm going to show you"
- Emoji bullet lists
- Three or more shouted words in a row
- Hashtag walls
- Reflex bait: "follow for more", "tag someone who", "double tap if"

That list is your job. Rewrite each flagged line by hand, keeping the meaning,
then re-run `detect.py`. This is the part that moves the score from REVIEW to
PASS, and it is the part a script cannot do.

## The five checks

`detect.py` scores five signals 0-100, higher is more human:

| check | what it measures | machine looks like |
| --- | --- | --- |
| BURSTINESS | sentence-length variation | every sentence the same length |
| SPECIFICITY | numbers, names, concrete markers per 100 words | abstract nouns, no figures |
| SLOP DENSITY | lexicon hits per 100 words | stock vocabulary |
| FINGERPRINT | invisible chars, em dashes, curly quotes per 1k chars | typographically perfect |
| VOICE | contractions, person, structural tells | no contractions, staged reveals |

The verdict weights the mean at 60% and the **weakest single check** at 40%,
because one signal is enough. PASS needs an overall of 70+ with no check
below 55.

## Say this honestly

These are five local heuristics modelled on the signals public detectors key
on. They run entirely on the user's machine and nothing is uploaded. They are
**not** GPTZero, Originality, Copyleaks, Winston or Turnitin, they do not call
those APIs, and they cannot promise those verdicts. Fixing what they measure
does tend to move those numbers, because they are measuring the same underlying
things. That is the claim. Do not make a bigger one on the user's behalf, and
do not tell a user their text is undetectable.

## Deutsche Texte

`slop_de.json` ersetzt bei deutschen Texten die englischen Wörter, Phrasen und
Strukturmuster. Unsichtbare Zeichen und Typografie kommen weiter aus
`slop.json` (deutsche Anführungszeichen „ ‚ werden mit normalisiert).

**Automatisch ersetzt oder gelöscht:**

- Chatbot-Einstiege am Satzanfang: "Natürlich!", "Gerne!", "Sicher!",
  "Selbstverständlich!", "Absolut!", "Gute Frage!", "Tolle Frage!"
- Chatbot-Schlüsse: "Ich hoffe, das hilft", "Lass mich wissen, wenn du weitere
  Fragen hast", "Zögere nicht, mich zu kontaktieren"
- Weichmacher: "Ich würde vorschlagen" wird zu "Ich schlage vor", "Ich würde
  empfehlen" zu "Ich empfehle"
- Floskeln: "In der heutigen schnelllebigen Welt", "Lass uns eintauchen", "Es
  ist wichtig zu beachten, dass", "Zusammenfassend lässt sich sagen", "Hand aufs
  Herz", "Die harte Wahrheit ist"
- Buzzwords mit Endung: nahtlos(e/en), ganzheitlich, innovativ, bahnbrechend,
  essenziell, optimieren/optimiert, Mehrwert, Game-Changer, Mindset,
  Paradigmenwechsel, Synergie, "aufs nächste Level"
- Papier-Deutsch: darüber hinaus, des Weiteren, letztendlich, im Hinblick auf,
  eine Vielzahl von
- Instagram: "Hör auf zu scrollen", "In diesem Video zeige ich dir", "Folge mir
  für mehr", "Markiere jemanden, der das braucht", "Der Algorithmus liebt"

**Nur markiert:** "Nicht nur X, sondern auch Y", "Das ist nicht nur X, das ist
Y", "Es geht nicht um X. Es geht um Y.", "Das Ergebnis?" als eigene Zeile,
"Kennst du das?"- und "Stell dir vor"-Einstiege, Dreier-Aufzählungen,
Reflex-Fragen wie "Was meint ihr?", Emoji-Bullets, Hashtag-Wände.

**Was im Deutschen anders gemessen wird:**

- SPECIFICITY zählt keine großgeschriebenen Wörter (im Deutschen ist jedes
  Nomen groß), sondern Zahlen, €-Beträge, Abkürzungen und Markennamen in
  CamelCase. Zielwert 3+ pro 100 Wörter statt 4+.
- VOICE zählt statt englischer Kurzformen die Umgangssprache: gibt's, geht's,
  hab, 'ne, mal, halt, echt, eh. Pronomen: ich, du, wir, ihr und ihre Formen.

Ersatzwörter sind so gewählt, dass das grammatische Geschlecht passt
(Mehrwert → Nutzen, Mindset → Denken). Bei Adjektiven und Verben wird die
Endung übernommen ("nahtlose" → "reibungslose", "optimiert" → "verbessert").
Trotzdem den bereinigten Text einmal lesen: Artikel und Satzbau kann ein
Wortersatz nicht prüfen.

Neue Floskeln einfach in `slop_de.json` ergänzen: `find` und `replace`, bei
Adjektiven `"inflect": "adj"`, bei Verbstämmen `"inflect": "verb"`. Für
Muster, die nur am Satzanfang gelten, ein `regex`-Feld nutzen.

## Order of operations

1. `humanize.py draft.txt -o clean.txt --report`
2. Read the structural flags. Rewrite those lines yourself.
3. `detect.py draft.txt clean.txt` to show the before and after.
4. If the verdict is not PASS, fix the weakest check named in the output and go
   again. Two rounds is normal. Five means the draft was written by formula,
   and the fix is a different draft, not more passes.
5. Show the user the cleaned text and the score. Never the score alone.
