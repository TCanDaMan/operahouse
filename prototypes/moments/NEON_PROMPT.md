You write the texts for a page in a music app. The page collects music that people know from films, television, sport and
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

PASSAGES (id | name | work | where in the work: facts)
wagner-walkure-ride | Ride of the Valkyries | Die Walküre, Richard Wagner, 1870 | Act III, the opening: Eight warrior sisters ride in over a mountaintop on flying horses, carrying dead heroes home. They laugh and shout to each other across the storm. First words: Hojotoho! Heiaha! (War cries. They mean nothing but noise).
puccini-turandot-nessun-dorma | Nessun dorma | Turandot, Giacomo Puccini, 1926 | Act III, near the start, Calaf alone: A princess has ordered that nobody in Peking may sleep until someone finds out the stranger’s name. If they fail by dawn, she must marry him. He stands in the dark, sure that he will win. First words: Nessun dorma (Nobody shall sleep).
delibes-lakme-flower | Flower Duet | Lakmé, Léo Delibes, 1883 | Act I, Lakmé and Mallika: Two young women go down to the river to gather flowers, and their voices move side by side like the two of them walking. First words: Dôme épais le jasmin (Thick dome of jasmine).
puccini-schicchi-babbino | O mio babbino caro | Gianni Schicchi, Giacomo Puccini, 1918 | The only act, Lauretta to her father: It sounds like a love song. It is a daughter working on her father: let me marry him, or I will throw myself off the Ponte Vecchio. The opera around it is a comedy about cheating a family out of a will. First words: O mio babbino caro (Oh my dear daddy).
mozart-figaro-sullaria | Sull’aria | Le nozze di Figaro, Wolfgang Amadeus Mozart, 1786 | Act III, Susanna and the Countess: A Countess dictates a letter and her maid writes it down, repeating the ends of the lines. The letter is bait: it invites the Count to a meeting in the garden so his wife can catch him. First words: Sull’aria… che soave zeffiretto (On the breeze… what a gentle little breeze).
mozart-figaro-overture | The Marriage of Figaro, overture | Le nozze di Figaro, Wolfgang Amadeus Mozart, 1786 | Before the curtain goes up: It whispers, then runs. The opera happens in one mad day, and this is the day being wound up.
mozart-figaro-perdono | The Count’s apology | Le nozze di Figaro, Wolfgang Amadeus Mozart, 1786 | Act IV, the last minutes: The Count has spent the day chasing his wife’s maid. Caught in front of everyone, he kneels and asks his wife to forgive him, and she does. First words: Contessa, perdono (Countess, forgive me).
mozart-giovanni-commendatore | The stone guest | Don Giovanni, Wolfgang Amadeus Mozart, 1787 | Act II, the supper scene: Don Giovanni killed a man in the first scene and later asked his statue to dinner as a joke. The statue comes. It takes him by the hand and pulls him down to hell. First words: Don Giovanni, a cenar teco m’invitasti (Don Giovanni, you invited me to dine with you).
mozart-zauberflote-rache | Queen of the Night | Die Zauberflöte, Wolfgang Amadeus Mozart, 1791 | Act II, the Queen’s second aria: A mother puts a knife in her daughter’s hand and tells her to kill a man, or be disowned. The high notes are her temper. First words: Der Hölle Rache kocht in meinem Herzen (Hell’s revenge is boiling in my heart).
rossini-tell-finale | William Tell, the gallop | Guillaume Tell, Gioachino Rossini, 1829 | The end of the overture, before the curtain goes up: The Swiss cavalry arrives. The overture comes in four pictures: a cello dawn, a storm, a shepherd’s call, and this. The opera that follows is long, serious and rarely staged.
rossini-barbiere-largo | Largo al factotum | Il barbiere di Siviglia, Gioachino Rossini, 1816 | Act I, Figaro’s entrance: Figaro walks in and tells the whole street how busy, clever and wanted he is. Everybody is calling his name, and he does the calling himself. First words: Largo al factotum della città (Make way for the man who does everything in town).
rossini-barbiere-overture | The Barber of Seville, overture | Il barbiere di Siviglia, Gioachino Rossini, 1816 | Before the curtain goes up: Nothing in it is about a barber. Rossini had already used it for two earlier operas.
bizet-carmen-habanera | Habanera | Carmen, Georges Bizet, 1875 | Act I, Carmen’s entrance: The factory bell rings and Carmen comes out into the square. She tells every man watching that love is a bird nobody can tame, then throws a flower at the one who isn’t looking. First words: L’amour est un oiseau rebelle (Love is a rebellious bird).
bizet-carmen-toreador | Toreador | Carmen, Georges Bizet, 1875 | In the prelude, then sung in Act II: A bullfighter walks into a tavern and tells everyone what his job feels like. The tune comes back at the very end, cheering from inside the arena while Carmen is killed outside it. First words: Toréador, en garde! (Bullfighter, on your guard!).
verdi-traviata-libiamo | The drinking song | La traviata, Giuseppe Verdi, 1853 | Act I, at the party: A party in Paris. A shy man who loves the hostess is made to give the toast, and she answers him. The two of them are falling in love in front of everyone, and she knows she is ill. First words: Libiamo ne’ lieti calici (Let’s drink from the joyful cups).
verdi-traviata-sempre | Sempre libera | La traviata, Giuseppe Verdi, 1853 | Act I, the end, Violetta alone: The guests have gone. Violetta nearly lets herself believe in love, then talks herself out of it at the top of her voice: always free, party to party. His voice comes in from the street anyway. First words: Sempre libera (Always free).
verdi-traviata-amami | Amami, Alfredo | La traviata, Giuseppe Verdi, 1853 | Act II, first scene, Violetta’s goodbye: She has promised his father that she will leave him, and can’t tell him why. She only says: love me as much as I love you. Then she goes. First words: Amami, Alfredo, quant’io t’amo (Love me, Alfredo, as much as I love you).
verdi-rigoletto-donna | La donna è mobile | Rigoletto, Giuseppe Verdi, 1851 | Act III, the Duke at the inn: The most cheerful tune in the opera belongs to its worst man. Later, Rigoletto stands over a sack he believes holds the Duke’s body, and hears this song start up in the distance. First words: La donna è mobile (Woman is changeable. He should know: he means himself).
verdi-trovatore-anvil | Anvil Chorus | Il trovatore, Giuseppe Verdi, 1853 | Act II, the opening: Dawn in the mountains. A camp of Romani metalworkers starts the day by swinging hammers at real anvils, in tune and in time. First words: Chi del gitano i giorni abbella? (Who brightens the gypsy’s days?).
leoncavallo-pagliacci-vesti | Vesti la giubba | Pagliacci, Ruggero Leoncavallo, 1892 | The end of Act I, Canio alone: A travelling clown has just learned that his wife loves someone else. The crowd is waiting. He puts the white paint on and tells himself to laugh. Enrico Caruso’s recordings of it, made in 1902, 1904 and 1907, are among the best-selling records of their time. First words: Ridi, Pagliaccio (Laugh, clown).
puccini-butterfly-unbeldi | Un bel dì | Madama Butterfly, Giacomo Puccini, 1904 | Act II, near the start: Three years ago an American sailor married her and left. Butterfly tells her maid exactly how it will be: a thread of smoke on the sea, a white ship, a man climbing the hill. He does come back, with an American wife. First words: Un bel dì, vedremo (One fine day we will see).
bellini-norma-casta | Casta diva | Norma, Vincenzo Bellini, 1831 | Act I, Norma’s prayer: A priestess calms a crowd that wants war by singing to the moon. She has her own reason: she secretly loves the enemy commander. First words: Casta diva (Pure goddess (she means the moon)).
giordano-chenier-mamma | La mamma morta | Andrea Chénier, Umberto Giordano, 1896 | Act III, Maddalena: The French Revolution burned her house and killed her mother. She tells a man how she kept living, and halfway through the music turns to light. First words: La mamma morta (My dead mother).
mascagni-cavalleria-intermezzo | Intermezzo | Cavalleria rusticana, Pietro Mascagni, 1890 | Two thirds of the way in, with the stage empty: Everyone is in church for Easter. A secret has just been told and a man is going to die for it, but for three minutes the village square is empty and the orchestra plays.
offenbach-hoffmann-barcarolle | Barcarolle | Les contes d’Hoffmann, Jacques Offenbach, 1881 | The start of the Venice act: Night on a canal in Venice, and the music rocks like the boat. The poet Hoffmann is about to lose his reflection to the woman singing. First words: Belle nuit, ô nuit d’amour (Lovely night, oh night of love).
bizet-pearlfishers-duet | The Pearl Fishers duet | Les pêcheurs de perles, Georges Bizet, 1863 | Act I, Nadir and Zurga: Two old friends remember the evening they both fell for the same woman in a temple, and swear she will never come between them. First words: Au fond du temple saint (At the back of the holy temple).
puccini-tosca-tedeum | Te Deum | Tosca, Giacomo Puccini, 1900 | The end of Act I: A chief of police plots a murder and a rape in the middle of a church service. Bells, organ, cannon and choir pile up behind him until he remembers where he is and joins in the prayer. First words: Va, Tosca! (Go, Tosca!).
puccini-tosca-lucevan | E lucevan le stelle | Tosca, Giacomo Puccini, 1900 | Act III, before dawn: A painter has an hour before he is shot. He tries to write to Tosca, and remembers one night instead. First words: E lucevan le stelle (And the stars were shining).
offenbach-orphee-cancan | The Can-can | Orphée aux enfers, Jacques Offenbach, 1858 | The party in hell, near the end: The gods are bored with heaven, so they go to a party in hell. Offenbach called it an infernal gallop. The famous dance took the tune over later.
rimsky-bumblebee | Flight of the Bumblebee | The Tale of Tsar Saltan, Nikolai Rimsky-Korsakov, 1900 | Act III, between two scenes: A swan turns a prince into a bee so that he can fly across the sea, spy on the father who threw him away, and sting his aunts.
wagner-lohengrin-bridal | Here Comes the Bride | Lohengrin, Richard Wagner, 1850 | Act III, the opening scene: In the opera it comes after the wedding, not before: friends sing the couple to their bedroom. By the end of that night the marriage is over. First words: Treulich geführt (Faithfully led).
borodin-igor-polovtsian | Polovtsian Dances | Prince Igor, Alexander Borodin, 1890 | The end of Act II in most versions: A captured Russian prince is entertained by the enemy khan. The first dancers are young women, homesick captives too. First words: Uletay na krylyakh vetra (Fly away on the wings of the wind).
ponchielli-gioconda-hours | Dance of the Hours | La Gioconda, Amilcare Ponchielli, 1876 | Act III, a ballet at a party: A nobleman puts on a ballet for his guests: the hours of dawn, day, evening and night. Then he pulls back a curtain to show them his wife’s body.
dvorak-rusalka-moon | Song to the Moon | Rusalka, Antonín Dvořák, 1901 | Act I, Rusalka at the lake: A water spirit has fallen in love with a human who can’t see her. She asks the moon to tell him. It is the same old story as The Little Mermaid, and it ends worse. First words: Měsíčku na nebi hlubokém (Little moon in the deep sky).
wagner-rheingold-prelude | Das Rheingold, the opening | Das Rheingold, Richard Wagner, 1869 | The first four minutes: The bottom of the river Rhine, before anything has happened. One chord, starting from almost nothing, for more than four minutes.
wagner-tristan-prelude | Tristan und Isolde, the opening | Tristan und Isolde, Richard Wagner, 1865 | Before the curtain goes up: Wanting, set to music. Each phrase climbs to a chord that asks for an answer and doesn’t get one. The answer comes four hours later, on the last page.
wagner-parsifal-prelude | Parsifal, the opening | Parsifal, Richard Wagner, 1882 | Before the curtain goes up: One line, nobody under it, no beat you can find. The next voices join as light rather than as harmony.
wagner-tannhauser-pilgrims | Pilgrims’ Chorus | Tannhäuser, Richard Wagner, 1845 | In the overture, then Act III: Pilgrims come home from Rome, forgiven. The hero should be with them, and he isn’t. First words: Beglückt darf nun dich, o Heimat, ich schauen (Happy, I may see you now, my home).
flotow-martha-mappari | M’apparì | Martha, Friedrich von Flotow, 1847 | Act III, Lyonel alone: A lady dressed up as a servant girl for a joke, and a farmer fell in love with someone who doesn’t exist. The opera is German. Tenors made the Italian version famous. First words: M’apparì tutt’amor (She appeared to me, all love).
beethoven-sym5-1 | Beethoven’s Fifth | Symphony No. 5, Ludwig van Beethoven, 1808 | First movement, the first notes: Four notes, and nearly everything in the movement is built from them. The symphony starts here in the dark and ends in a blaze of brass.
beethoven-sym6-1 | The Pastoral Symphony | Symphony No. 6, Ludwig van Beethoven, 1808 | First movement, the opening: Beethoven wrote what it is about himself: cheerful feelings on arriving in the country. Later there is a brook, a village dance and a storm.
beethoven-sym7-2 | Beethoven’s Seventh, the slow movement | Symphony No. 7, Ludwig van Beethoven, 1813 | Second movement: Long, short short, long, long: a step that never stops, with more and more instruments walking on it. At the first performance the audience asked to hear it again on the spot.
beethoven-sym9-ode | Ode to Joy | Symphony No. 9, Ludwig van Beethoven, 1824 | Fourth movement: The orchestra tries the first three movements again and turns each one down. Then the cellos and basses, very quietly, find this. A symphony had never had singers in it before. First words: Freude, schöner Götterfunken (Joy, beautiful spark of the gods).
beethoven-sym9-scherzo | Beethoven’s Ninth, the scherzo | Symphony No. 9, Ludwig van Beethoven, 1824 | Second movement: The kettledrums get to play the tune. Early audiences clapped in the middle of it.
mozart-sym40-1 | Mozart’s 40th | Symphony No. 40, Wolfgang Amadeus Mozart, 1788 | First movement, the opening: The accompaniment starts first, as if you had opened a door on it. One of only two symphonies Mozart wrote in a minor key.
mozart-sym25-1 | Mozart’s 25th | Symphony No. 25, Wolfgang Amadeus Mozart, 1773 | First movement, the opening: Mozart was seventeen. The strings play off the beat, so that the ground seems to be shaking.
schubert-sym8-1 | The Unfinished Symphony | Symphony No. 8, Franz Schubert, 1822 | First movement, the cellos: Schubert finished two movements, began a third, and lived six more years without going back. The cellos sing this one, and it breaks off without finishing.
berlioz-fantastique-5 | Dies irae | Symphonie fantastique, Hector Berlioz, 1830 | Fifth movement, the witches’ party: A man dreams that he has died and that witches are dancing at his funeral. Church bells ring and the low brass play a chant that is centuries older than the symphony. The chant itself, Dies irae, is a medieval church song about the Day of Judgement.
brahms-sym3-3 | Brahms’s Third, the third movement | Symphony No. 3, Johannes Brahms, 1883 | Third movement: Where most symphonies put a dance, Brahms put this. The cellos have it first, high up where they sound close to breaking.
saintsaens-organ | The Organ Symphony | Symphony No. 3, Camille Saint-Saëns, 1886 | The finale, when the organ comes in: The organ has been humming under the orchestra where you could hardly tell. Then it comes in with everything it has.
dvorak-sym9-largo | The New World, the slow movement | Symphony No. 9, Antonín Dvořák, 1893 | Second movement: A Czech composer in New York, homesick. He gave the tune to the cor anglais, an oboe with a lower, darker voice.
mahler-sym5-4 | Mahler’s Adagietto | Symphony No. 5, Gustav Mahler, 1904 | Fourth movement: Only strings and a harp, in a symphony for a huge orchestra. A friend of Mahler’s said it was a love letter to Alma, whom he was about to marry.
mahler-sym2-5 | The Resurrection Symphony | Symphony No. 2, Gustav Mahler, 1895 | Fifth movement, the choir’s entry and the end: After an hour of orchestra, a choir that has been sitting there all along begins, as quietly as it can. By the end there are bells, an organ and ten horns. First words: Aufersteh’n, ja aufersteh’n (Rise again, yes, rise again).
strauss-zarathustra | Sunrise | Also sprach Zarathustra, Richard Strauss, 1896 | The first ninety seconds: A man has lived alone on a mountain for ten years. One morning he talks to the sun. After this comes another half hour that hardly anyone knows.

USES (id#number | the music | title, year, kind: facts)
wagner-walkure-ride#0 | Ride of the Valkyries | Apocalypse Now, 1979, film: Helicopters attack a village in Vietnam, playing it from loudspeakers.
wagner-walkure-ride#1 | Ride of the Valkyries | What's Opera, Doc?, 1957, cartoon: Elmer Fudd sings “Kill the wabbit” to it while hunting Bugs Bunny.
wagner-walkure-ride#2 | Ride of the Valkyries | The Blues Brothers, 1980, film: The chase led by the leader of the neo-Nazis.
puccini-turandot-nessun-dorma#0 | Nessun dorma | World Cup, BBC, 1990, sport: Pavarotti’s 1972 recording was the BBC’s theme for the tournament in Italy.
puccini-turandot-nessun-dorma#1 | Nessun dorma | The Three Tenors, 1994, event: Sung by all three together at their concerts, again in 1998 and 2002.
puccini-turandot-nessun-dorma#2 | Nessun dorma | Grammy Awards, 1998, event: Pavarotti could not sing that night, and Aretha Franklin sang it in his place.
puccini-turandot-nessun-dorma#3 | Nessun dorma | Mission: Impossible – Rogue Nation, 2015, film: An assassination is planned for the high note at the Vienna State Opera.
puccini-turandot-nessun-dorma#5 | Nessun dorma | Winter Olympics opening, 2006, sport: Pavarotti sang it in Turin.
puccini-turandot-nessun-dorma#6 | Nessun dorma | Winter Olympics opening, 2026, sport: Andrea Bocelli sang it in Milan.
delibes-lakme-flower#0 | Flower Duet | British Airways, 1989, advert: The long-running “face” adverts, in an arrangement by Yanni and Malcolm McLaren.
delibes-lakme-flower#1 | Flower Duet | The Hunger, 1983, film: Catherine Deneuve’s vampire plays it on the piano.
puccini-schicchi-babbino#0 | O mio babbino caro | A Room with a View, 1985, film: Kiri Te Kanawa sings it over the opening credits.
puccini-schicchi-babbino#1 | O mio babbino caro | Mr. Bean's Holiday, 2007, film: Mr. Bean lip-syncs to it at a market to earn some money.
puccini-schicchi-babbino#2 | O mio babbino caro | Luca, 2021, film: Playing near the start, on the fishermen’s boat.
mozart-figaro-sullaria#0 | Sull’aria | The Shawshank Redemption, 1994, film: Andy locks himself in and plays it over the prison loudspeakers, and the whole yard stands still. Red says he never learned what the two ladies were singing about. It was the letter.
mozart-figaro-overture#0 | The Marriage of Figaro, overture | Trading Places, 1983, film: Opening credits, over Philadelphia going to work.
mozart-figaro-perdono#0 | The Count’s apology | Amadeus, 1984, film: Salieri watches it from a box and calls it the music of true forgiveness.
mozart-giovanni-commendatore#0 | The stone guest | Amadeus, 1984, film: Salieri sees the statue walk in and hears Mozart’s dead father.
mozart-zauberflote-rache#0 | Queen of the Night | Amadeus, 1984, film: Mozart hears it in his mother-in-law’s scolding, and the film cuts to the stage.
mozart-zauberflote-rache#1 | Queen of the Night | Eat Pray Love, 2010, film: Julia Roberts eats a plate of spaghetti to it in Rome.
rossini-tell-finale#0 | William Tell, the gallop | The Lone Ranger, 1949, tv: The theme tune, on radio before that and in the films after.
rossini-tell-finale#1 | William Tell, the gallop | A Clockwork Orange, 1971, film: Played at great speed.
rossini-tell-finale#2 | William Tell, the gallop | Bugs Bunny Rides Again, 1948, cartoon: A chase on horseback.
rossini-tell-finale#3 | William Tell, the gallop | The Band Concert, 1935, cartoon: Mickey Mouse conducts it through a tornado.
rossini-barbiere-largo#0 | Largo al factotum | Mrs. Doubtfire, 1993, film: Robin Williams’s character is recording it for a cartoon in the first scene.
rossini-barbiere-largo#1 | Largo al factotum | Long-Haired Hare, 1949, cartoon: The opera singer Bugs Bunny goes to war with.
rossini-barbiere-largo#2 | Largo al factotum | Hopscotch, 1980, film: Walter Matthau’s spy sings along.
rossini-barbiere-overture#0 | The Barber of Seville, overture | Rabbit of Seville, 1950, cartoon: Bugs Bunny shaves Elmer Fudd in time to the whole overture.
rossini-barbiere-overture#1 | The Barber of Seville, overture | Seinfeld, “The Barber”, 1993, tv: Runs through the episode.
bizet-carmen-habanera#0 | Habanera | Up, 2009, film: Carl’s slow morning: the alarm clock, the stairlift, the locks on the door.
bizet-carmen-habanera#4 | Habanera | The Muppets, no year, tv: Beaker sings it.
bizet-carmen-toreador#0 | Toreador | The Bad News Bears, 1976, film: Music from Carmen follows the worst baseball team in the league.
verdi-traviata-sempre#0 | Sempre libera | The Adventures of Priscilla, Queen of the Desert, 1994, film: Mimed on the roof of the bus, a silver train flying behind.
verdi-traviata-sempre#1 | Sempre libera | Pretty Woman, 1990, film: He flies her to San Francisco for her first opera. It is this one, about a woman like her.
verdi-traviata-amami#0 | Amami, Alfredo | Pretty Woman, 1990, film: It comes back at the end, from the car, as he climbs the fire escape.
verdi-rigoletto-donna#0 | La donna è mobile | Football crowds, no year, sport: Sung from the stands, with new words for each player.
verdi-rigoletto-donna#1 | La donna è mobile | The Family Man, 2000, film: Nicolas Cage sings it in his apartment.
verdi-trovatore-anvil#0 | Anvil Chorus | Glenn Miller, 1941, song: His swing version reached number three in the US.
verdi-trovatore-anvil#1 | Anvil Chorus | Hail, Hail, the Gang’s All Here, no year, song: By way of a parody in The Pirates of Penzance (1879).
leoncavallo-pagliacci-vesti#0 | Vesti la giubba | The Untouchables, 1987, film: Al Capone weeps in his box at the opera while a murder he ordered is whispered in his ear.
leoncavallo-pagliacci-vesti#1 | Vesti la giubba | Seinfeld, “The Opera”, 1992, tv: The gang goes to Pagliacci, and so does Crazy Joe Davola, as a clown.
leoncavallo-pagliacci-vesti#2 | Vesti la giubba | Queen, “It’s a Hard Life”, 1984, song: The first line is this tune.
leoncavallo-pagliacci-vesti#4 | Vesti la giubba | Rice Krispies, 1970, advert: A father sings that there are no more Rice Krispies. About 1970.
puccini-butterfly-unbeldi#0 | Un bel dì | Malcolm McLaren, “Madam Butterfly”, 1984, song: The aria over a drum machine, a UK hit.
puccini-butterfly-unbeldi#2 | Un bel dì | Miss Saigon, no year, event: The musical moves Butterfly’s story to the Vietnam War.
bellini-norma-casta#0 | Casta diva | Avengers: Age of Ultron, 2015, film: Bruce Banner listens to it on headphones to calm down.
giordano-chenier-mamma#0 | La mamma morta | Philadelphia, 1993, film: Tom Hanks’s character explains it to his lawyer, line by line, while Maria Callas sings.
mascagni-cavalleria-intermezzo#0 | Intermezzo | Raging Bull, 1980, film: Opening credits: a boxer alone in the ring, in slow motion.
mascagni-cavalleria-intermezzo#1 | Intermezzo | The Godfather Part III, 1990, film: The whole ending is set at a performance of this opera, and the Intermezzo plays on the steps.
offenbach-hoffmann-barcarolle#0 | Barcarolle | Life Is Beautiful, 1997, film: Heard at the opera, and again when he plays the record out into the camp so that his wife will hear it.
offenbach-hoffmann-barcarolle#1 | Barcarolle | Titanic, 1997, film: Played by the ship’s band.
offenbach-hoffmann-barcarolle#3 | Barcarolle | G.I. Blues, 1960, film: Elvis Presley’s “Tonight Is So Right for Love” is this tune.
bizet-pearlfishers-duet#0 | The Pearl Fishers duet | Gallipoli, 1981, film: The officer plays the record in his dugout the night before the attack.
puccini-tosca-tedeum#0 | Te Deum | Quantum of Solace, 2008, film: James Bond listens in on the villains at an open-air Tosca on the lake at Bregenz.
puccini-tosca-lucevan#0 | E lucevan le stelle | Happy Feet Two, 2011, film: Sung with new words by a baby penguin.
offenbach-orphee-cancan#0 | The Can-can | Moulin Rouge!, 2001, film: Turns up in the pitch for the show.
offenbach-orphee-cancan#1 | The Can-can | The Little Mermaid, 1989, cartoon: The chef chases Sebastian the crab around the kitchen.
rimsky-bumblebee#0 | Flight of the Bumblebee | The Green Hornet, 1966, tv: The theme tune, on a racing trumpet.
wagner-lohengrin-bridal#0 | Here Comes the Bride | Weddings, 1858, event: Queen Victoria’s daughter had it played at her wedding in 1858, and it caught on.
borodin-igor-polovtsian#0 | Polovtsian Dances | Kismet, 1953, event: The Broadway song “Stranger in Paradise” is this tune.
borodin-igor-polovtsian#1 | Polovtsian Dances | Winter Olympics opening, 2014, sport: Played at the ceremony in Sochi.
ponchielli-gioconda-hours#0 | Dance of the Hours | Fantasia, 1940, cartoon: Danced by ostriches, hippos, elephants and alligators.
ponchielli-gioconda-hours#1 | Dance of the Hours | Hello Muddah, Hello Fadduh, 1963, song: Allan Sherman’s letter home from summer camp.
dvorak-rusalka-moon#0 | Song to the Moon | Driving Miss Daisy, 1989, film: Playing on the car radio.
wagner-rheingold-prelude#0 | Das Rheingold, the opening | The New World, 2005, film: English ships arrive in Virginia.
wagner-rheingold-prelude#1 | Das Rheingold, the opening | Nosferatu the Vampyre, 1979, film: The journey to the castle.
wagner-tristan-prelude#0 | Tristan und Isolde, the opening | Melancholia, 2011, film: A planet drifts towards the Earth in slow motion.
wagner-tristan-prelude#2 | Tristan und Isolde, the opening | Un Chien Andalou, 1929, film: Buñuel and Dalí’s short film. The ending of the opera.
wagner-tristan-prelude#3 | Tristan und Isolde, the opening | Romeo + Juliet, 1996, film: The tomb scene, with the ending of the opera.
wagner-tannhauser-pilgrims#0 | Pilgrims’ Chorus | What's Opera, Doc?, 1957, cartoon: Bugs and Elmer’s love song, “Return My Love”.
flotow-martha-mappari#0 | M’apparì | Breaking Away, 1979, film: A cyclist from Indiana, pretending to be Italian, serenades a student with it.
beethoven-sym5-1#0 | Beethoven’s Fifth | BBC broadcasts to occupied Europe, 1941, event: Short short short long is V in Morse code, V for Victory, so a drum tapped it before the news.
beethoven-sym5-1#1 | Beethoven’s Fifth | Saturday Night Fever, 1977, film: As “A Fifth of Beethoven”, a disco number one.
beethoven-sym6-1#0 | The Pastoral Symphony | Fantasia, 1940, cartoon: Centaurs, cupids and a drunk Bacchus.
beethoven-sym6-1#1 | The Pastoral Symphony | Soylent Green, 1973, film: An old man chooses to die watching films of the green world that is gone.
beethoven-sym7-2#0 | Beethoven’s Seventh, the slow movement | The King’s Speech, 2010, film: The king’s wartime radio speech, word by word.
beethoven-sym7-2#1 | Beethoven’s Seventh, the slow movement | Mr. Holland’s Opus, 1995, film: The teacher tells his class about Beethoven’s deafness.
beethoven-sym9-ode#0 | Ode to Joy | Die Hard, 1988, film: The vault opens.
beethoven-sym9-ode#1 | Ode to Joy | A Clockwork Orange, 1971, film: The hero’s favourite, used against him.
beethoven-sym9-ode#2 | Ode to Joy | European anthem, 1972, event: Without words, so that it belongs to every language.
beethoven-sym9-ode#3 | Ode to Joy | Berlin, after the Wall, 1989, event: Leonard Bernstein changed the word joy to freedom.
beethoven-sym9-scherzo#0 | Beethoven’s Ninth, the scherzo | The Huntley-Brinkley Report, 1956, tv: The closing theme of NBC’s evening news until 1970.
mozart-sym40-1#0 | Mozart’s 40th | Waldo de los Ríos, 1971, song: A pop version with a drum kit, number one in the Netherlands.
schubert-sym8-1#0 | The Unfinished Symphony | Minority Report, 2002, film: Tom Cruise conducts it with his hands while he sorts images of a murder.
berlioz-fantastique-5#0 | Dies irae | The Shining, 1980, film: The car climbs the mountain road to a synthesizer version of the chant.
brahms-sym3-3#0 | Brahms’s Third, the third movement | Goodbye Again, 1961, film: The love theme of the film, from the novel Do You Like Brahms?
brahms-sym3-3#1 | Brahms’s Third, the third movement | Santana, “Love of My Life”, 1999, song: Opens with it on the guitar.
brahms-sym3-3#2 | Brahms’s Third, the third movement | Frank Sinatra, “Take My Love”, 1951, song: Words set to it.
saintsaens-organ#0 | The Organ Symphony | Babe, 1995, film: The farmer sings “If I Had Words” to the pig, and dances.
saintsaens-organ#1 | The Organ Symphony | “If I Had Words”, 1977, song: The pop song the film borrowed.
dvorak-sym9-largo#0 | The New World, the slow movement | Hovis bread, 1973, advert: A boy pushes his bicycle up a cobbled hill. Ridley Scott directed it.
dvorak-sym9-largo#1 | The New World, the slow movement | “Goin’ Home”, 1922, song: A pupil of Dvořák’s wrote the words. People often take it for an older spiritual.
dvorak-sym9-largo#2 | The New World, the slow movement | Apollo 11, 1969, event: Neil Armstrong took a tape of the symphony to the Moon.
mahler-sym5-4#0 | Mahler’s Adagietto | Death in Venice, 1971, film: A dying composer watches the sea.
mahler-sym2-5#0 | The Resurrection Symphony | Maestro, 2023, film: Bradley Cooper as Leonard Bernstein, conducting it in Ely Cathedral in 1973.
strauss-zarathustra#0 | Sunrise | 2001: A Space Odyssey, 1968, film: The sun, the Earth and the Moon in a line.
strauss-zarathustra#1 | Sunrise | Elvis Presley, 1971, event: He walked on stage to it until 1977.
strauss-zarathustra#2 | Sunrise | Barbie, 2023, film: Girls smash their baby dolls.
strauss-zarathustra#3 | Sunrise | WALL-E, 2008, film: The captain stands up.
strauss-zarathustra#4 | Sunrise | Apollo on the BBC, 1969, tv: Theme for the coverage of the Moon landings.

HISTORY (id | when, where: facts)
story-1607 | 1607, Mantua: Monteverdi’s L’Orfeo is performed at court, for invited guests. A play in which everybody sings all the way through is about ten years old. This is the earliest one still staged regularly.
story-1637 | 1637, Venice: The Teatro San Cassiano opens its doors to anyone with the price of a ticket. By 1650 the city has put on more than fifty operas. Carnival visitors come for them, and star singers name their fee.
story-1825 | 1819 to the 1870s, America: New Orleans gets a resident company in 1819, and a Spanish family brings Italian opera to New York in 1825. By the 1860s street boys whistle the tunes and hand organs grind them out. In the 1870s San Francisco has Cantonese opera.
story-1869 | 1869, Boston: At the National Peace Jubilee, firemen in uniform play the Anvil Chorus on real anvils. Some accounts say fifty of them, some a hundred. Opera was music for everybody, at every price.
story-1876 | 1876, Bayreuth: Wagner builds a theatre for his own work. The orchestra goes under the stage where nobody can see it, and all the seats sit in one wedge facing front, the way a cinema has them now.
story-1910 | 1910, New York: The first public radio broadcast is an opera. Lee de Forest puts microphones in the Metropolitan Opera on 13 January, and Enrico Caruso sings.
story-1933 | 1933, Hollywood: Max Steiner scores King Kong, and Erich Korngold follows with Robin Hood. They work the way Wagner did, giving a person or an idea its own tune. Star Wars and The Lord of the Rings still do.
story-1989 | 1989 and 1996, Broadway and the West End: Miss Saigon is Madama Butterfly moved to Vietnam. Rent is La bohème moved to New York.

THINGS TO TRY
two | Heading: Two people at once. In a play, two people talking at once is noise; in an opera both can be followed. The example is the Flower Duet from Lakmé, sung by two women. The control switches either voice off and on.
mic | Heading: No microphone. One voice has to reach the back of the house over a full orchestra. Trained singers shape the throat to add a peak of sound between about 2,000 and 3,000 hertz, where the orchestra is already getting quieter. UNESCO put Italian opera singing on its heritage list in 2023. The drawing shows the two curves.
crowd | Heading: Everyone at the same moment. One performance of La bohème at the Metropolitan Opera takes 238 performers on stage (red figures in the drawing) and 145 stage technicians (blue figures). The orchestra comes on top of that. All of it happens live, at the same time.
