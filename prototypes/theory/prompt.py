"""Writes NEON_PROMPT.md, and NEON_PROMPT_walk.md for the walk to the castle, from facts.txt, facts-walk.txt and the newest words of ../writing/glossary_facts.txt"""
import pathlib
H=pathlib.Path(__file__).parent;F=[l.rstrip('\n') for l in open(H/'facts.txt') if l[0]!='#']
new=[l.rstrip('\n').split('|') for l in open(H/'../writing/glossary_facts.txt')];i=next(k for k,r in enumerate(new) if r[0]=='romannumerals');new=new[i:]
(H/'NEON_PROMPT.md').write_text("""You write the music theory texts of an app about opera. The reader has turned on the chord names above the score of Wagner's Parsifal prelude
and wants to know what the chords do. Many read music and have never studied harmony; some know it well. Both must be able to follow, and the second must find nothing wrong.
Warm, plain, short sentences. Say what to listen for where the facts allow it.

RULES
- Use ONLY the facts given. If a fact is not here, leave it out. Never add a feeling, a motive, a reason of Wagner's or a meaning in the story.
- Keep every note name, chord name, bar number and direction (higher, lower) exactly as given. Write "A-flat", "F-sharp", with a hyphen.
- No slogans, no taglines, no teasers, no punchlines, no exclamation marks, no rhetorical questions. No "journey", "tapestry", "masterpiece", "iconic", "magic".
- American spelling.
- "passages": 35 to 75 words each. "chords": 15 to 45 words each. "words": 12 to 38 words each, saying in the first sentence what the word means, and not mentioning Parsifal.
Return JSON only, no code fence: {"passages":{"1":"...", ...},"chords":{"6.3":"...", ...},"words":{"romannumerals":"...", ...}} with one key for every line below, in this order.

PASSAGES (first bar: title. Facts)
"""+''.join(f"{l.split('|')[2]}: {l.split('|')[1]}. {l.split('|')[3]}\n" for l in F if l[0]=='P')+'\nCHORDS (bar.beat: facts)\n'+''.join(f"{l[2:].split('|')[0]}: {l.split('|')[1]}\n" for l in F if l[0]=='C')+'\nWORDS (key: word. Facts)\n'+''.join(f'{r[0]}: {r[2]}. {r[5]}\n' for r in new))

# the walk to the Grail castle: the same rules, no new words
T=(H/'NEON_PROMPT.md').read_text();T=T[:T.index('PASSAGES (first bar')];G=[l.rstrip('\n') for l in open(H/'facts-walk.txt') if l[0]!='#']
T=T.replace("Wagner's Parsifal prelude\n","the scene in Act I of Wagner's Parsifal in which Gurnemanz leads Parsifal to the Grail castle\n").replace(', "words": 12 to 38 words each, saying in the first sentence what the word means, and not mentioning Parsifal','').replace(' "words": 12 to 38 words each, saying in the first sentence what the word means, and not mentioning Parsifal.','').replace(',"words":{"romannumerals":"...", ...}','').replace('"chords":{"6.3"','"chords":{"34.4"')
(H/'NEON_PROMPT_walk.md').write_text(T+'PASSAGES (key: title. Facts. The key is not a bar number to mention; the bar numbers are in the facts)\n'+''.join(f"{l.split('|')[2]}: {l.split('|')[1]}. {l.split('|')[3]}\n" for l in G if l[0]=='P')+'\nCHORDS (key: facts)\n'+''.join(f"{l[2:].split('|')[0]}: {l.split('|')[1]}\n" for l in G if l[0]=='C'))
