You write the short texts inside a music app about Wagner's Parsifal. A reader has just landed somewhere in the
middle of an act. The music is on screen. Your text tells them where they are. Write for a smart friend who has never
seen this opera. Warm, plain, short sentences that sound good read aloud.

RULES
- Say what a thing IS. No slogans, no taglines, no clever one-liners, no teasers, no punchlines at the end of a
  paragraph. If a sentence would look good on a poster, delete it.
- No rhetorical questions. No commands to the reader. No exclamation marks, except inside a quoted line. No "journey",
  "tapestry", "delve", "masterpiece", "not just X but Y".
- Use ONLY the facts below: the stage directions (in square brackets) and the sung lines (after a singer's name). If a
  fact is not here, leave it out. Do not explain what something means or how somebody feels unless the facts say it.
- Do not name instruments. Do not describe the music. Do not translate German. When you quote a line, use the English
  given here word for word, inside quotation marks, and say who sings it.
- Never name a person as on stage before the facts bring them on. Present tense. Use full names: Gurnemanz, Kundry,
  Parsifal, Amfortas, Titurel, Klingsor. In Act I nobody on stage knows Parsifal's name yet, but the reader may.
- Do not mention bar numbers.

HOW THE FACTS ARE WRITTEN
"## " starts a scene. "# 45 Title" starts a moment at bar 45 of that scene. A number at the start of a line is the bar.
Singers: gur Gurnemanz, kun Kundry, amf Amfortas, pars Parsifal, tit Titurel, kli Klingsor. rit1, rit2 two knights of the Grail; kn1 to kn4 four squires; kna, alT, alB, knSA, knT, ritT, ritB groups of squires
and knights; jalt, jten youths; ksop, kalt boys; chS chA chT, alt, sH mS mA unseen voices from above; riT riB knights.

WHAT TO WRITE
For every scene: "scene", max 45 words: the place, who is there, and what this scene is about, for somebody who has not
heard what came before. Then for EVERY "# " moment, under its bar number:
 "who" = who is on stage during that moment, names or groups only, separated by commas, max 12 words. If nobody is on
         stage, or the curtain is closed, say so in a few plain words. A voice from off stage is named as such.
 "now" = what is happening in that moment, max 40 words, able to stand alone. Do not repeat the title.
Also write "TUNES", one sentence each, max 25 words, saying what the tune is and where it is sung, from these facts only:
 open:  the melody the opera begins with; in Act I unseen singers sing it to "Take my body, take my blood, for the sake of our love!"
 grail: a line that climbs by step; Wagner took it from the Dresden Amen, a church response; it stands for the Grail, the cup the knights guard
 faith: the boys in the dome sing it to "Faith lives; the dove hovers"
 fool:  sung to "Knowing through compassion, the pure fool", the promise made to Amfortas
 bells: four notes, over and over: the bells of the Grail castle
 waltz: the flower maidens sing it to "Come! Come! Lovely boy!"
 meadow: it begins as Parsifal says "How beautiful the meadow seems to me today!", on the morning of Good Friday
In the JSON: "TUNES":{"open":"","grail":"","faith":"","fool":"","bells":"","waltz":"","meadow":""}
Return JSON only, no code fence, exactly in this shape, with every scene and every moment:
{"Scene name":{"scene":"","45":{"who":"","now":""}, ... }, ... }

FACTS
ACT I

## Morning in the forest
1   [Gurnemanz (an old man, but vigorous) and two squires in tender youth lie asleep under a tree. From the left, as if from the Grail castle, sounds the solemn morning call of the trombones.]
1   [In the domain of the Grail. A forest, shady and solemn but not gloomy. A clearing in the middle. The way up to the Grail castle is taken to rise on the left. Towards the middle of the background the ground slopes down to a forest lake lying lower. Daybreak.]
# 3 Waking
3   [(waking, and shaking the boys).]
3   gur: Hey! Ho! You forest-keepers, sleep-keepers all together, do at least be awake in the morning.
6   [(The two squires jump up.)]
8   gur: Do you hear the call?
8   gur: Now thank God that you are called to hear it!
12   [(He sinks to his knees with the squires and, together with them, silently says the morning prayer.)]
29   [(They rise slowly.)]
# 34 After the prayer
34   gur: Up now, you boys!
36   gur: See to the bath.
38   gur: It is time to await the King there.
40   [(He looks off to the left.)]
41   gur: Ahead of the sickbed that carries him I already see the messengers coming towards us!
44   [(Two knights enter.)]
# 45 The knights’ news
45   gur: Hail to you!
46   gur: How is Amfortas today?
47   gur: He asked for the bath early, it seems: the healing herb that Gawan won for him by cunning and boldness, I fancy it brought relief?
54   rit2: You fancy that, you who know everything?
57   rit2: The pains soon came back to him, only more searing: sleepless from his great affliction, he eagerly ordered the bath from us.
65   [(Sadly lowering his head.)]
65   gur: Fools that we are, to hope for relief where only healing relieves!
70   gur: Search and hunt far through the world for all herbs, all potions: only one thing helps him, only the one man!
79   rit2: Then name him to us!
82   [(evasively).]
82   gur: See to the bath!
# 83 Kundry rides in
83   [(The two squires have turned to the background and are looking to the right.)]
83   kn2: Look there, the wild rider!
85   kn1: Hey! How the devil's mare's mane flies!
87   rit2: Ha! Kundry there?
88   rit1: She must be bringing important news?
92   kn2: The mare is staggering.
93   kn1: Did she fly through the air?
94   kn2: Now she is crawling along the ground.
95   kn1: With her mane she sweeps the moss.
97   [(All look eagerly to the right.)]
101   rit2: There the wild woman swings herself down!
106   [(She rushes in hastily, almost staggering. Wild clothing, tucked up high; a belt of snakeskins hanging down long; black hair flying in loose braids; deep reddish-brown complexion; piercing black eyes, at times flashing wildly, more often as if fixed in death and motionless. She hurries up to Gurnemanz and presses a small crystal vessel on him).]
# 107 The balsam
107   kun: Here! You take it! Balsam...
111   gur: Where did you bring this from?
113   kun: From farther away than you can think: if the balsam does not help, then Arabia holds nothing more for his healing.
122   kun: Ask no further! I am tired.
124   [(She throws herself on the ground.)]
126   [(A procession of squires and knights, carrying and escorting the litter in which Amfortas lies stretched out, comes onto the stage from the left.)]
127   [(Gurnemanz has at once turned from Kundry to those arriving.)]
# 128 Amfortas is carried in
128   gur: He is coming, they are carrying him here.
129   gur: Oh, woe! How do I bear it in my heart, to see the lord of the most victorious race, in the proud bloom of his manhood, as the servant of his sickness!
139   gur: Gently! Listen, the King is groaning.
142   [(The squires stop and set down the sickbed.)]
144   [Amfortas (raises himself a little).]
146   amf: Good, like that! Thank you! A little rest.
153   amf: After a wild night of pain, now the forest's morning splendour!
163   amf: In the holy lake the wave too will surely refresh me: the pain is astonished, the night of pain grows bright.
# 176 Gawan is gone
176   amf: Gawan!
177   rit2: Lord! Gawan did not stay; since the power of his healing herb, however hard he won it, still betrayed your hope, he has swung himself off on a new search.
185   amf: Without leave!
187   amf: May he atone for this, that he keeps the Grail's commands badly!
191   amf: Oh, woe to him, the defiantly bold man, if he falls into Klingsor's snares!
199   amf: So let no one break my peace!
# 202 The promised fool
202   amf: I am waiting for the one who is allotted to me: "knowing through compassion", was it not so?
209   gur: You told it to us so.
211   amf: "the pure fool" It seems to me I recognise him: if only I might call him Death!
# 222 Thanks to Kundry
222   [(handing Amfortas Kundry's little flask).]
222   gur: But first, do try it with this!
225   amf: Where is this mysterious vessel from?
227   gur: It was brought here for you from Arabia.
230   amf: And who won it?
232   gur: There it lies, the wild woman. Up, Kundry! Come!
235   [(Kundry refuses and stays on the ground.)]
236   amf: You, Kundry? Must I thank you once again, you restless, shy maid?
241   amf: Well then, I will still try the balsam now: let it be out of thanks for your loyalty.
247   [(moving restlessly and violently on the ground).]
247   kun: No thanks! Ha ha! What good will it do!
249   kun: No thanks! Away, away to the bath!
252   [(Amfortas gives the sign to set off; the procession moves away towards the far background. Gurnemanz, looking after it sorrowfully, and Kundry, still lying on the ground, have stayed behind. Squires come and go.)]
# 269 The squires and Kundry
269   kn3: Hey! You there!
269   kn3: Why are you lying there like a wild animal?
271   kun: Are the animals here not holy?
273   kn3: Yes, but whether you are holy, that we do not quite know yet.
276   kn4: With her magic juice, I fancy, she will ruin the master completely.


## Gurnemanz’s story
# 1 Has she ever harmed you?
1   gur: Hm! Did she ever do you harm?
3   gur: When all stand at a loss how word is to be sent to brothers fighting in the farthest lands, and you hardly even know where to?
8   gur: who, before you have even collected your thoughts, storms and flies there and back, tending the message with loyalty and good fortune?
12   gur: You do not feed her, she never comes near you, she has nothing in common with you;
16   gur: yet when in danger it is a matter of help, zeal all but carries her through the air, she who then never calls on you for thanks.
23   gur: I fancy, if this is harm, then it turned out well for you.
# 28 The squires’ suspicion
28   kn3: But she hates us;
30   kn3: just see how spitefully she looks over at us there!
33   kn4: She is a heathen, a sorceress.
# 37 Kundry and her penance
37   gur: Yes, she may be one under a curse.
40   gur: Here she lives today, perhaps renewed, to atone for guilt from an earlier life that has not yet been forgiven her there.
52   gur: If she now does penance in such deeds as turn out for the good of us, the knighthood, then she does well, and surely right; she serves us and helps herself too.
61   kn3: Then is it perhaps also that guilt of hers that has brought us so much distress?
64   [(recollecting).]
65   gur: Yes, whenever she stayed far from us for long, as she often did, then some misfortune would break in on us.
71   gur: And I have known her long already; but Titurel has known her longer still.
# 75 How Kundry was found
75   gur: He, when he was building the castle there, found her asleep here in the forest undergrowth, rigid, lifeless, as if dead.
81   gur: So I myself found her again of late, when the disaster had hardly befallen us which that evil one beyond the mountains so shamefully brought upon us.
87   [(to Kundry.)]
# 88 Gurnemanz questions Kundry
88   gur: Hey! You!
89   gur: Hear me and say: where were you roaming about at the time when our lord lost the spear?
94   [(Kundry is gloomily silent.)]
96   gur: Why did you not help then?
99   kun: I never help.
102   kn4: There, she says it herself.
103   kn3: If she is so loyal, so bold in arms, then send her after the lost spear!
108   [(gloomily).]
108   gur: That is another matter; it is forbidden to everyone.
# 113 The holy spear
113   [(deeply moved).]
113   gur: O holy spear, wondrous in wounds!
115   gur: I saw you wielded by the unholiest hand!
119   [(losing himself in memory.)]
# 120 How the spear was lost
120   gur: Armed with it, Amfortas, all too bold, who could have kept you from falling upon the sorcerer?
125   gur: Already near the castle the hero is carried off from us:
128   gur: a fearfully beautiful woman has enraptured him;
131   gur: in her arms he lies drunken, the spear has sunk from his grasp;
137   gur: a cry of death! I rush up:
139   gur: away Klingsor vanished laughing; he had stolen the holy spear.
143   gur: Fighting, I covered the King's flight;
147   gur: but a wound burned in his side:
150   gur: that is the wound that will never close.
153   [(The first and second squires come back from the lake.)]
# 155 The squires return
155   [(to Gurnemanz).]
155   kn3: So you knew Klingsor?
156   [(to the two squires coming back).]
157   gur: How is the King?
160   kn1: The bath refreshes him.
161   kn2: The pain gave way to the balsam.
163   [(to himself).]
163   gur: That is the wound that will never close!
167   [(The 3rd and 4th squires had already sat down at Gurnemanz's feet; the other two now join them in the same way under the great tree.)]
167   kn3: But, little father, tell us and teach us nicely:
168   kn3: you knew Klingsor; how can that be?
# 172 Titurel receives the Grail and the spear
172   gur: Titurel, the devout hero, he knew him well.
176   gur: For to him, when the cunning and might of savage enemies threatened the realm of the pure faith, to him, in a holy, solemn night, there once bowed down the Saviour's blessed messengers:
190   gur: that from which he drank at the last love-feast, the hallowed vessel, the holy, noble cup, into which on the cross his divine blood also flowed, and with it the lance that shed it, the highest wonder among the treasures of witness: this they gave into our King's keeping.
215   gur: For the holy relic he built the sanctuary.
218   gur: You who joined its service as its household on paths that no sinner finds, you know that only to the pure one is it granted to unite with the brothers whom the Grail's wondrous powers strengthen for the highest works of rescue.
# 230 Klingsor is turned away
230   gur: That is why it stayed forbidden to the man you ask about, to Klingsor, however hard the toil he laboured under for it.
236   gur: On the far side, in the valley, he had settled;
239   gur: out beyond it lies rank heathen country:
242   gur: what sin he had done there stayed unknown to me, but now he wanted to atone, indeed to become holy;
249   gur: powerless to kill the sin within himself, he laid the impious hand upon himself; now that it turned to the Grail, the Grail's keeper, full of contempt, thrust it away from him.
256   gur: Fury at this now taught Klingsor how the deed of his shameful sacrifice might give him counsel for evil magic;
263   gur: that he now found.
# 268 Klingsor’s garden
268   gur: He made himself the desert into a garden of bliss, in which grow women of devilish loveliness;
273   gur: there he means to await the Grail's knights, for evil pleasure and the horror of hell:
277   gur: whomever he lures, he has won:
279   gur: many of us he has ruined already.
# 287 Amfortas goes against Klingsor
287   gur: When Titurel, in the hardships of great age, had conferred the rule here on his son, it gave Amfortas no rest until he should put a stop to the plague of magic.
297   gur: You know how it turned out there:
299   gur: the spear is now in Klingsor's hand;
302   gur: if he can wound even holy men with it, he fancies the Grail too is already firmly wrested from us!
311   kn4: Before all else now: let the spear come back to us!
313   kn3: Ha! Whoever brought it, to him it would be fame and fortune!
# 317 The promise
317   gur: Before the orphaned sanctuary Amfortas lay in burning prayer, anxiously imploring a sign of rescue:
325   gur: then a blessed shimmer flowed out from the Grail;
328   [(softly)]
328   gur: a holy dream-vision now speaks to him clearly, through the marks of word-signs brightly seen:
330   [(softer and softer)]
335   gur: "knowing through compassion, the pure fool, wait for him whom I chose."
344   [(very softly)]
344   kn1/kn2/kn3: "Knowing through compassion, the pure fool"
344   kn4: "The compassionately pure fool"


## The swan
1   [(From the lake are heard shouts and the calling of the knights and squires. Gurnemanz and the four squires start up and turn round in alarm.)]
# 4 The wounded swan
4   [Squires (behind the scene).]
4   kna1/kna2/kna3/kna4: Woe!
5   kna5/kna6/kna7/kna8: Woe!
6   [Knights (behind the scene).]
6   ritB/ritT: Hoho!
7   kna1/kna2/kna3/kna4/kna5/kna6/kna7/kna8: Up!
8   [(A wild swan flutters in from the lake with weak flight: the squires and knights follow it onto the stage.)]
8   ritB/ritT: Who is the evildoer?
10   [On the stage (the squires).]
10   gur: What is it?
10   kn4: There!
11   kn2: A swan!
11   kn3: Here!
12   kn4: A wild swan!
13   kn3: He is wounded!
14   alB/alT1/alT2: Ha, woe! Woe!
17   gur: Who shot the swan?
20   [(The swan, after a laborious flight, sinks faintly to the ground; the second knight draws the arrow from its breast.)]
27   rit1: The King greeted him as a good sign, when the swan was circling over the lake, then an arrow flew...
32   [Squires and knights (leading Parsifal in).]
32   alB: It was him!
33   [(pointing to Parsifal's bow.)]
33   alT2: He shot!
34   [(showing the arrow.)]
34   alT1: This is the bow!
35   rit2: Here is the arrow, like his.
# 38 Gurnemanz questions Parsifal
38   gur: Is it you who brought down this swan?
42   pars: Certainly! In flight I hit whatever flies!
47   gur: You did that?
49   gur: And did you not feel dread at the deed?
52   knSA/knT/ritB/ritT: Punish the evildoer!
54   gur: Unheard-of work!
58   gur: You could murder, here, in the holy forest, whose quiet peace enfolded you?
64   gur: Did not the animals of the grove come near you, tame?
71   gur: greeted you, friendly and gentle?
76   gur: From the branches, what did the little birds sing to you?
81   gur: What did the faithful swan do to you?
87   gur: To seek his mate he flew up, to circle with her over the lake, which he so gloriously hallowed for the bath.
105   gur: At that you did not marvel?..
108   gur: It only tempted you to a wild, childish shot with your bow?
115   gur: He was dear to us: what is he now to you?
120   gur: Here, look here! here you hit him;
123   gur: there the blood still stands stiff, limply hang the wings;
127   gur: the snowy plumage darkly stained, the eye broken, do you see the look?
134   [(Parsifal has listened to Gurnemanz with growing emotion: now he breaks his bow and flings the arrows from him.)]
139   gur: Do you become aware of your sinful deed?
142   [(Parsifal passes his hand over his eyes.)]
143   gur: Say, boy, do you recognise your great guilt?
147   gur: How could you commit it?
149   pars: I did not know of it.
152   gur: Where are you from!
154   pars: That I do not know.
155   gur: Who is your father?
156   pars: That I do not know.
158   gur: Who sent you this way?
159   pars: That I do not know.
160   gur: Your name, then?
165   pars: I had many, but I no longer know any of them.
170   gur: All that you do not know?
172   [(To himself.)]
172   gur: As stupid as this one I have so far found only Kundry!
176   [(To the squires, of whom more and more have gathered.)]
176   gur: Now go!
177   gur: Do not neglect the King at his bath!
179   [(The squires reverently lift the dead swan onto a bier of fresh branches and then go off with it towards the lake. In the end Gurnemanz, Parsifal and, to one side, Kundry are left alone.)]
179   gur: Help!
192   [(turns to Parsifal again.)]
192   gur: Now say: you know nothing that I ask you; now report what you do know; for something you must surely know.
# 197 Parsifal tells of his childhood
197   pars: I have a mother; Herzeleide she is called.
201   pars: In the forest and on wild meadow land we were at home.
204   gur: Who gave you the bow?
205   pars: That I made for myself, to scare the wild eagles away from the forest.
212   gur: Yet you yourself seem noble and high-born; why did your mother not have you taught better weapons?
213   [(Kundry, who during Gurnemanz's account of Amfortas's fate had often turned over violently in raging unrest, but now, still lying in the corner of the forest, has fixed her eyes sharply on Parsifal, now calls across in a harsh voice, as Parsifal is silent:)]
217   kun: Fatherless his mother bore him, when Gamuret had been slain in battle;
220   kun: to guard her son from the same early hero's death, in the wilds, a stranger to weapons, she brought him up to be a fool:
225   [(She laughs.)]
225   kun: the fool, she!
226   [Parsifal (who has listened with sudden attention):]
226   pars: Yes!
228   [(lively.)]
228   pars: And once, past the edge of the forest, sitting on beautiful animals, came shining men;
231   pars: I wanted to be like them: they laughed and raced away.
233   pars: Now I ran after, but could not reach them;
237   pars: through wild places I came, uphill, down dale;
239   pars: often it became night, then day again:
240   [Kundry (has risen and come up to the men).]
240   pars: my bow had to serve me against wild beasts and big men...
# 242 Kundry speaks of Parsifal
242   [(Eagerly.)]
242   kun: Yes!
243   kun: Robbers and giants his strength struck; the fearsome boy they all fear.
247   [Parsifal (astonished).]
247   pars: Who fears me?
248   kun: The wicked.
248   pars: Say!
249   pars: Those who threatened me, were they wicked?
252   pars: Who is good?
253   [Gurnemanz (laughs).]
254   [(serious again)]
254   gur: Your mother, from whom you ran away, and who now grieves and pines for you.
# 259 Kundry’s news of his mother’s death
259   kun: Ended is her grief: his mother is dead.
261   [Parsifal (in terrible shock).]
261   pars: Dead?
261   pars: My mother?
262   pars: Who says so?
263   kun: I rode past and saw her die: you, fool, she bade me greet.
267   [(Parsifal springs furiously at Kundry and seizes her by the throat. Gurnemanz holds him back.)]
272   gur: Mad boy!
274   gur: Violence again?
275   [(After Gurnemanz has freed Kundry, Parsifal stands for a long time as if turned to stone.)]
281   gur: What did the woman do to you?
283   gur: She spoke the truth;
284   [(Kundry, as soon as she noticed Parsifal's state, has hurried to a spring in the forest; she now brings water in a horn, first sprinkles Parsifal with it and then gives him to drink.)]
284   gur: for Kundry never lies, yet she has seen much.
287   [Parsifal (falls into violent trembling).]
288   pars: I am fainting away!
# 297 Kundry falls asleep
297   gur: That is right!
298   gur: So it is, after the Grail's grace: evil is banished by the one who repays it with good.
305   [Kundry (darkly).]
305   kun: Never do I do good:
307   [(She turns sadly away, and while Gurnemanz attends to Parsifal like a father, she drags herself, unnoticed by them both, towards a thicket in the forest.)]
308   kun: only rest I want, only rest, ah! for the weary one.
314   kun: Sleep!
315   kun: Oh, that no one may wake me!
317   [(starting up in fear.)]
317   kun: No!
318   kun: Not sleep!
322   kun: Horror seizes me!
323   [(She falls into violent trembling and lets her arms sink limply.)]
325   kun: Powerless resistance!
326   kun: The time has come.
327   [From the lake, movement is seen, and at last, in the background, the train of knights and squires with the litter turning homeward.]
328   kun: Sleep, sleep: I must!


## The walk to the Grail castle
1   [Kundry (she flinches behind the bushes, and from now on is not noticed). The procession of knights and squires with the litter.]
# 3 Setting out
3   gur: The King is returning home from the bath; the sun stands high: now let me lead you to the devout meal, for if you are pure, the Grail will now give you drink and food.
9   [Gurnemanz has gently laid Parsifal's arm around his own neck and put his own arm around Parsifal's body; so he leads him, walking very gradually.]
13   pars: Who is the Grail?
14   gur: That cannot be said; but if you yourself are chosen for it, the knowledge will not stay lost to you.
19   gur: And see! It seems to me that I have known you rightly: no path leads to it through the land, and no one could walk it whom the Grail itself did not wish to guide.
28   pars: I hardly take a step, yet I fancy myself already far.
31   gur: You see, my son, here time becomes space.
# 34 The scene changes
34   [Gradually, while Gurnemanz and Parsifal seem to walk, the scene has been changing more and more noticeably; the forest disappears, and in walls of rock a gateway opens, which now closes the two of them in.]
82   [(Footnote.) This bar is repeated four times as written, or more often if needed, as a pealing of bells that grows and then dies away.]
83   [Leading through rising passages of masonry, the scene has changed completely: Gurnemanz and Parsifal now enter the mighty hall of the Grail castle.]
# 85 In the castle
85   gur: Now pay good heed, and let me see: if you are a fool, and pure, what knowledge may be granted to you too.
91   [Scene: a pillared hall with a vaulted dome over the dining space. On both sides of the background the doors are opened: from the right the knights of the Grail walk in and take their places in rows around the dining tables.]
# 97 Knights
97   ritB/ritT: Made ready day after day for the last love-feast, as though today it might refresh us for the last time: whoever takes joy in good deeds, for him the meal is renewed; he may draw near to the refreshment and receive the most exalted gift.
102   [A procession of squires crosses the stage towards the back at a quicker step.]
110   [A second procession of squires crosses the hall.]
128   [The assembled knights take up their places at the dining tables.]
132   [Here Amfortas is carried in on a litter by squires and serving brothers through the opposite door: before him walk the four squires who carry the covered shrine of the Grail. This procession goes to the middle of the background, where a raised couch stands ready, onto which Amfortas is let down from the litter; in front of it stands a long stone table, on which the boys set down the covered Grail shrine.]
# 133 Youths
133   [Youths (heard from half way up).]
133   jalt/jten1: As once his blood flowed, with a thousand pains, for the sinful worlds, so let my blood now be shed, with a joyful heart, for the hero of redemption:
134   jten2: As once his blood flowed, with a thousand pains, for the sinful worlds, so let my blood now be shed, with a joyful heart, for the hero of redemption:
149   jalt/jten1/jten1b/jten2/jten2b: the body that He offered us in atonement, may it live in us through his death;
155   [Boys (from the very top of the dome).]
# 158 Boys
158   kalt: Faith lives; the dove hovers, the Saviour's gracious messenger: partake of the wine that flows for you, and take of the bread of life!
158   ksop1: Faith lives; the dove hovers, the Saviour's gracious messenger: partake of the wine that flows for you, and take of the bread of life!
158   ksop2: Faith lives; the dove hovers, the Saviour's gracious messenger: partake of the wine that flows for you, and take of the bread of life!
158   ksop3: Faith lives; the dove hovers, the Saviour's gracious messenger: partake of the wine that flows for you, and take of the bread of life!
174   [After all have taken their places and everything has come to a standstill, the voice of the aged Titurel is heard from the farthest background, from the vaulted niche behind Amfortas's couch, as if rising from a grave.]
# 175 Titurel
175   tit: My son Amfortas, are you at your office?
177   [Long silence.]
179   tit: Shall I look upon the Grail again today, and live?
182   [Long silence.]
183   tit: Must I die, (unguided by the deliverer?)


## Amfortas’s lament
# 1 Titurel and Amfortas
1   [Amfortas (half raising himself in an outburst of agonised despair).]
1   tit: (Must I die) unguided by the deliverer?
4   amf: Woe!
5   amf: Woe to me for this torment!
6   amf: My father, oh! once more, you perform the office!
9   amf: Live, live, and let me die.
12   tit: In the grave I live, by the Saviour's grace: but I am too weak to serve him.
18   tit: You, atone for your guilt in the service!
22   tit: Uncover the Grail!
# 26 The lament
26   [(Rising up against the boys.)]
26   amf: No!
28   amf: Leave it covered!
30   amf: Oh!
30   amf: That no one, no one can measure this torment, which is woken in me by the sight that delights you!
36   amf: What is the wound, the fury of its pains, against the distress, the torment of hell, of being condemned to this office!
47   amf: Woeful inheritance to which I have fallen, I, the only sinner among them all: to tend the highest holy thing, to pray its blessing down upon the pure!
60   amf: Oh, punishment!
62   amf: Punishment without equal, from the one, ah! so rich in grace, whom I have wronged!
71   amf: For him, for his hallowing greeting, I must ardently long; by saving penance from the depth of my soul I must come to him.
85   amf: The hour draws near: a ray of light sinks down upon the holy work; the covering falls.
93   [(staring in front of him)]
93   amf: The divine content of the hallowed vessel begins to glow with shining power; flashed through by the pain of most blissful enjoyment, I feel the spring of the holiest blood pour into my heart: the surge of my own sinful blood must then flow back from me in mad flight, and with wild dread pour out into the world of sinful craving; once again it bursts the gate out of which it now streams, here through the wound, like his, struck by the blow of the same spear that there stabbed the wound into the Redeemer, out of which with bloody tears the divine one wept over the disgrace of mankind, in compassion's holy longing, and out of which now, at the holiest place, from me, the one who tends the most divine goods, the keeper of the balm of redemption, the hot blood of sin wells up, for ever renewed from the spring of longing that, ah! no penance ever stills in me!
133   amf: Mercy!
136   amf: Mercy!
138   amf: You, the all-merciful!
140   amf: Ah, mercy!
142   amf: Take my inheritance from me, close the wound, that I may die holy, and pure, for you, be healed!..
# 149 The prophecy
149   [Boys and youths from the height (unseen).]
149   chA: The compassionately pure fool: wait for him whom I chose!
149   chS: Knowing through compassion, the pure fool: wait for him whom I chose!
149   chT1/chT2: The compassionately pure fool: wait for him!
150   [(He sinks back as if unconscious.)]
155   riB1/riB2/riT1/riT2: So it was promised to you: wait with confidence; carry out the office today!
# 161 Titurel again
161   tit: Uncover the Grail!
165   [(Amfortas raises himself slowly and with great effort.)]
175   [(The boys take the cover from the golden shrine, take out of it an ancient crystal cup, from which they likewise remove a covering, and set it down in front of Amfortas.)]


## Everyone leaves
# 1 The knights go
5   [During the meal, in which he took no part, Amfortas has gradually sunk back from his rapt exaltation: he bows his head and holds his hand to the wound. The boys go to him; their movements show that the wound is bleeding again: they tend Amfortas, lead him back to the litter, and, while all prepare to leave, they carry Amfortas and the holy shrine away again in the order in which they came. The knights too form up again in solemn procession and slowly leave the hall.]
33   [Here the procession with Amfortas goes out completely. The daylight grows dimmer.]
46   [Squires pass through the hall again at a quicker step.]
57   [The last knights and squires have now left the hall: the doors are closed. At Amfortas's loudest cry of pain, earlier, Parsifal had made a violent movement toward his heart, which he held clutched for some time; now he still stands there motionless, as if turned to stone.]
61   [Gurnemanz, out of temper, goes up to Parsifal and shakes him by the arm.]
# 62 Gurnemanz and Parsifal
62   gur: Why are you still standing there?
64   gur: Do you know what you saw?
65   [Parsifal clutches convulsively at his heart and then shakes his head a little.]
69   [Gurnemanz: very annoyed.]
69   gur: So you are just a fool after all!
71   [Gurnemanz opens a narrow side door.]
72   gur: Out that way, and be on your way!
73   gur: But Gurnemanz advises you: from now on leave the swans here in peace, and find yourself, gander, a goose!
76   [He pushes Parsifal out and, sullenly, slams the door hard behind him. While he then follows the knights, the curtain closes on the last bar, the one with the fermata.]
# 80 A voice from above
80   alt: Knowing through compassion, the pure fool.
84   mA1/mA2/mS1/mS2: Blessed in the faith!
86   sH1/sH3: Blessed in the faith!
86   sH2: Blessed!
