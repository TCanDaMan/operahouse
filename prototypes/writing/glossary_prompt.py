"""Writes NEON_PROMPT_5_glossary.md from glossary_facts.txt. Run in this folder."""
rows=[l.rstrip('\n').split('|') for l in open('glossary_facts.txt') if l[0]!='#']
open('NEON_PROMPT_5_glossary.md','w').write("""You write the glossary of a music app about opera, starting with Wagner's Parsifal. A reader points at a name or a word in a
text and a small card opens with your entry. Write for a smart friend who has never been to an opera. Warm, plain, short sentences.

RULES
- Say what a person, thing or word IS, in the first sentence. No slogans, no taglines, no teasers, no punchlines.
- Use ONLY the facts given. If a fact is not here, leave it out. Do not guess at feelings or motives. Choose the facts
  that help most; you need not use all of them.
- Between 12 and 38 words for each entry. Do not start with the entry's own name followed by "is a", when a direct phrase will do:
  "King of the Grail knights ..." is good.
- For people in the opera say what they do in the story. For words, explain them as they are used in this opera. For musical
  terms and instruments, say what you hear, and do not mention Parsifal unless the facts do.
- No exclamation marks except inside a quotation. No rhetorical questions. No "journey", "tapestry", "masterpiece", "iconic".
- American spelling.
- Keep German words and translations exactly as given.
Return JSON only, no code fence, one line per entry: {"parsifal":"...","amfortas":"...", ... one key per entry below, in this order}

ENTRIES (key: name. Facts)
"""+''.join(f'{r[0]}: {r[2]}. {r[5].strip()}\n' for r in rows))
print(len(rows))
