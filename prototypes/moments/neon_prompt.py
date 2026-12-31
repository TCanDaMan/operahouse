#!/usr/bin/env python3
"""Writes NEON_PROMPT.md: the rules and the fact sheet for Gemini 4 Neon. Run: python3 neon_prompt.py
Neon answers with JSON (neon-output.json); neon-fixes.json holds the corrections made against the sources; make.py joins them."""
import json, re, subprocess
RULES = '''You write the texts for a page in a music app. The page collects music that people know from films, television, sport and
adverts, and shows which opera or symphony it comes from. The reader hears the music and sees a drawing while reading. Many
readers have never been to an opera. Write for a smart friend: warm, plain, a little dry, short sentences that sound good aloud.

RULES
- Say what a thing IS. No slogans, taglines, teasers, clever one-liners, or punchlines at the end of a paragraph. If a sentence
  would look good on a poster, delete it.
- No rhetorical questions. No exclamation marks. No commands to feel or imagine something. Never write "journey", "tapestry",
  "delve", "masterpiece", "magic", "iconic", "timeless", "unforgettable", "haunting", "soaring", "not just X but Y",
  "you know it from", "you've heard".
- Use ONLY the facts given for that key. Leave out what is not there. Do not add feelings, colours, instruments, dates, plot
  or opinions that the facts do not state. Do not say what the music sounds like unless the facts do.
- Do not copy the facts word for word. They are notes, not prose. Write real sentences and join them up.
- Quoted and translated words: use exactly the English given, or leave them out. Do not translate anything yourself.
- Do not repeat the name of the piece, the composer or the act. They are printed right above your text.
- British or American readers: use "film" and plain words. Straight JSON strings, no markdown.

WHAT TO WRITE
- "about": one entry per id under PASSAGES. What is happening at this moment in the opera, or what this music is. 25 to 50 words.
- "seen": one entry per id#number under USES. What happens in the film or programme while the music plays. One or two short
  sentences, at most 28 words. The title and year are printed beside it, so do not repeat them.
- "story": one entry per id under HISTORY. 30 to 55 words. The year and the place are printed above it.
- "try": one entry per id under THINGS TO TRY. 25 to 55 words. A control for it sits beside the text.
Return JSON only, no code fence, every key exactly once:
{"about":{"<id>":"..."},"seen":{"<id>#<number>":"..."},"story":{"<id>":"..."},"try":{"<id>":"..."}}
'''
TRY = {
 'two': 'Heading: Two people at once. In a play, two people talking at once is noise; in an opera both can be followed. The example is the Flower Duet from Lakmé, sung by two women. The control switches either voice off and on.',
 'mic': 'Heading: No microphone. One voice has to reach the back of the house over a full orchestra. Trained singers shape the throat to add a peak of sound between about 2,000 and 3,000 hertz, where the orchestra is already getting quieter. UNESCO put Italian opera singing on its heritage list in 2023. The drawing shows the two curves.',
 'crowd': 'Heading: Everyone at the same moment. One performance of La bohème at the Metropolitan Opera takes 238 performers on stage (red figures in the drawing) and 145 stage technicians (blue figures). The orchestra comes on top of that. All of it happens live, at the same time.'}
d = json.load(open('moments.json'))
story = json.loads(subprocess.check_output(['node', '-e', "eval(require('fs').readFileSync('story.js','utf8')+';console.log(JSON.stringify(STORY))')"]))
s = RULES + '\nPASSAGES (id | name | work | where in the work: facts)\n'
for e in d:
    s += f"{e['id']} | {e['name']} | {e['work']}, {e['composer']}, {e['year']} | {e['where']}: {e['facts'] if 'facts' in e else e['about']}{' ' + e['more'] if e['more'] else ''}{' First words: ' + e['words'] + ' (' + e['means'].rstrip('.') + ').' if e['words'] else ''}\n"
s += '\nUSES (id#number | the music | title, year, kind: facts)\n'
for e in d:
    for i, u in enumerate(e['seen']):
        if not re.match(r'(Heard|Sung by|Also heard|By Serge|On the film)', u['what']) or len(u['what']) > 45:
            s += f"{e['id']}#{i} | {e['name']} | {u['title']}, {u['year'] or 'no year'}, {u['medium']}: {u['what']}\n"
s += '\nHISTORY (id | when, where: facts)\n' + ''.join(f"{x['id']} | {x['when']}, {x['where']}: {x['text']}\n" for x in story)
s += '\nTHINGS TO TRY\n' + ''.join(f'{k} | {v}\n' for k, v in TRY.items())
open('NEON_PROMPT.md', 'w').write(s)
print(len(s), 'characters')
