/* The storybook for The Gypsy Princess Rescue: ten new chapters, three levels,
   hints for the guardian gates, the music list and the storybook ending.
   Copyright (C) 2026 Carol. GPL-3.0-or-later. See LICENSE.
   The desktop version reads this same file, so the STORYBOOK value must stay
   plain JSON, ending with a line that holds only a closing brace and semicolon.
   The word name in curly brackets becomes the player's name.
   The original story text is not here; it is unchanged in realm_game.py and game.js. */
const STORYBOOK = {
 "levels": {
  "1": {"name": "Little Princess", "ages": "ages 5 to 7",
        "about": "Short, simple story parts read first, easier games and fewer rounds. Good for young players and for playing together with a grown-up."},
  "2": {"name": "Brave Princess", "ages": "ages 8 to 12",
        "about": "The whole story and the games as they have always been."},
  "3": {"name": "Royal Princess", "ages": "ages 13 to adult",
        "about": "The whole story and harder games: bigger mazes and fields, longer codes, bigger numbers and more rounds."}
 },
 "guest_name": "Lantern Knight",
 "chapters": [
  {
   "id": "lantern", "title": "The Queen's Lantern", "music": "castle", "before": 0,
   "keepsake": "Queen Sweetpea's silver lantern",
   "simple": "You are {name}. You help in the castle stables. Queen Sweetpea asks you to help bring Marigold home. A baby unicorn named Lilac will go with you. First, help the Queen get the castle ready!",
   "intro": "Before the sun is up, {name} is already in the castle stables, brushing the ponies and humming a tune. You were not born a princess, but everyone in the castle says you have a princess's kind heart. This morning a page boy runs in, out of breath. \"The Queen wants you, right now!\" In the great hall, Queen Sweetpea holds a letter tied with a yellow feather. \"Marigold needs help,\" she says, \"and the knights are away guarding the roads. You know the forest paths better than anyone. Will you go?\" A tiny unicorn foal with a silver mane peeks out from behind the Queen's skirts. \"This is Lilac,\" the Queen smiles. \"She is small, but she hears danger long before anyone else. She hums when something is near.\" Before you leave, the Queen asks you to help get the castle ready, so the whole court can see that you are clever and careful.",
   "tasks": ["Match the Queen's picture cards, so the court sees your sharp memory.",
             "Help the royal clockmaker set the tower clocks for the journey."],
   "games": ["MemoryPairs", "Clockmaker"],
   "outro": "Queen Sweetpea kneels down so her eyes are level with yours. She touches a silver lantern to your shoulder, one side and then the other. \"Rise, {name}, Lantern Knight of Bellflower.\" Lilac hums a happy little tune. The Queen hangs the silver lantern on your belt. \"Its light never goes out while someone believes in you. Now go to the castle archive. The scribe has maps for you.\"",
   "recap": "Queen Sweetpea named you the Lantern Knight and gave you a silver lantern. Lilac the unicorn foal came with you."
  },
  {
   "id": "archive", "title": "The Castle Archive", "music": "archive", "before": 0,
   "keepsake": "Marigold's green ribbon",
   "simple": "The castle library is a big mess. Help old Scribe Wendell sort the books and find the hidden word, so you can find the map.",
   "intro": "The castle archive smells of old paper and candle wax. Shelves climb all the way up to the painted ceiling. Old Scribe Wendell peers over his spectacles. \"Ah, the new Lantern Knight! I have the maps you need, somewhere... somewhere...\" The archive is a terrible mess. Marigold used to work here before she was taken, and nobody has sorted the books since. \"If you help me tidy up,\" says Wendell, \"I am sure the maps will turn up.\" Lilac pokes her nose into a pile of books and sneezes.",
   "tasks": ["Put Marigold's books back on the shelves in alphabetical order.",
             "Light the letter lanterns to read the word written on the map case."],
   "games": ["LibraryShelf", "LetterLantern"],
   "outro": "Behind the last row of books you find a rolled-up map tied with a green ribbon. Inside is a note in Marigold's neat handwriting: \"Whoever finds this: the vine gate opens only for a kind and patient heart.\" Wendell wipes his eyes. \"She was the best helper I ever had. Bring her home, Lantern Knight.\" You tie the green ribbon around your wrist.",
   "recap": "In the castle archive you helped Scribe Wendell, found the map and Marigold's note, and kept her green ribbon."
  },
  {
   "id": "cave", "title": "Ashwing's Cave", "music": "cave", "before": 1,
   "keepsake": "Ashwing's ruby scale",
   "simple": "Ashwing the dragon is lonely. Stay and play with her. Answer her riddles and play her gem game. Then she will tell you a secret.",
   "intro": "Ashwing lets you pass. But as you walk on, a puff of smoke curls out of a cave in the rocks beside the path. Inside, Ashwing has curled up around a pile of glittering gems. \"Wait, little knight,\" the dragon rumbles. \"Nobody ever stays to talk with me. Everyone runs away.\" Lilac hums softly, but it is a calm hum. Ashwing is lonely, not dangerous. \"Play with me for a while,\" says the dragon, \"and I will tell you a secret about the road ahead.\"",
   "tasks": ["Answer Ashwing's favorite riddles.",
             "Play Ashwing's gem game, and try to take the last gem."],
   "games": ["CaveRiddles", "DragonGems"],
   "outro": "Ashwing laughs a warm, smoky laugh. \"You are the first friend I have had in a hundred years. Here is my secret: deep in the dungeon there is a door with three bells, and it opens with a bell code. And take this scale from my tail. If you are ever in trouble, hold it up, and every dragon will know you are my friend.\"",
   "recap": "You made friends with Ashwing, the lonely dragon, who gave you a ruby scale and told you about the bell door."
  },
  {
   "id": "stair", "title": "The Dungeon Stair", "music": "dungeon", "before": 1,
   "keepsake": "Pembroke's compass charm",
   "simple": "Deep in the dungeon is a locked door. Ring the bells to find the code. Then help a sleepy wizard guess his favorite number.",
   "intro": "The dungeon is dark and drippy. Your silver lantern glows brighter, and Lilac stays close against your leg. At the bottom of a long stair you find a heavy door with little bells above the lock, just as Ashwing said. Beside the door sits a sleepy old wizard in a purple robe. \"Oh! Visitors!\" says Wizard Pembroke. \"I lost the door code years ago. And I have forgotten my favorite number too. Can you help an old man remember?\"",
   "tasks": ["Ring the bells and crack the code on the dungeon door.",
             "Help Wizard Pembroke find his favorite number."],
   "games": ["BellTowerLock", "WizardNumber"],
   "outro": "Click! The heavy door swings open onto a long hall, its walls covered with old maps. Wizard Pembroke claps his hands. \"Wonderful! Take my compass charm. It always points toward the people who love you.\" Lilac sniffs the cool air. Far away, you can hear water rushing under an old bridge.",
   "recap": "You cracked the bell code in the dungeon, and Wizard Pembroke gave you his compass charm."
  },
  {
   "id": "bridge", "title": "The Old Bridge", "music": "bridge", "before": 2,
   "keepsake": "Brindle's daisy crown",
   "simple": "Brindle the ogre cannot count his coins. The bunny families need carrots. Help Brindle count!",
   "intro": "Brindle the ogre steps aside, but the big fellow looks worried. He turns out his pockets, and only a few coins fall out. \"I was meant to buy carrots for the bunny families who live under the bridge,\" he says, \"but I am no good at counting. The other ogres laughed at me, so I stood on the bridge and scared people instead.\" A row of small rabbit noses peeks out from the riverbank. Lilac hums a gentle tune. Brindle is not mean. He just needs a friend who can count.",
   "tasks": ["Help Brindle count the coins in his heavy pockets.",
             "Count the carrots for the bunny families."],
   "games": ["OgrePockets", "CarrotCount"],
   "outro": "Brindle counts every coin right, buys a whole cart of carrots, and the bunny families cheer. He gives you a crown woven from bridge daisies. \"For the kindest knight I ever met,\" he says, and he blushes all the way to his big round ears.",
   "recap": "At the old bridge you taught Brindle the ogre to count, fed the bunny families, and got a daisy crown."
  },
  {
   "id": "forest", "title": "The Fern Forest", "music": "forest", "before": 2,
   "keepsake": "a silver feather from the singing bird",
   "simple": "The forest is foggy and every path looks the same. Use your compass, and listen to the bird's song, to find the way.",
   "intro": "Past the bridge the trees grow tall, and the ferns grow taller than you. Fog curls between the trunks, and every path looks the same. Lilac's ears twitch. Somewhere high above, a little bird is singing a pattern of notes, like a signal. \"Follow the song,\" you whisper. Pembroke's compass charm glows in your hand. With the song and the compass together, you can find the way.",
   "tasks": ["Follow the compass through the turns of the foggy paths.",
             "Sing the bird's song back, note by note, to hear where it goes next."],
   "games": ["CompassTrail", "BellTowerEcho"],
   "outro": "The fog lifts. You stand at the edge of the forest beside a silver stream. The bird lands on a branch and sings one last bright note. Lilac answers with a hum, and for a moment the whole forest seems to sing along. A silver feather floats down into your hand.",
   "recap": "In the foggy fern forest you followed the compass and the bird's song, and kept a silver feather."
  },
  {
   "id": "maze", "title": "Into the Corn Maze", "music": "maze", "before": 3,
   "keepsake": "Marigold's box of seeds",
   "simple": "You are in a big corn maze. Find your way through. Then search the field for Marigold's hidden box. Warmer means closer!",
   "intro": "The corn grows high above your head, rustling and whispering in the wind. This is the great maze around Marigold's cottage. Somewhere in here Marigold hid a treasure, a box of seeds from her garden, so the ogres could not take it. You must find your way along the twisty paths, and then search a field for the buried box. Lilac flicks her tail and hums. The closer the box, the warmer the ground feels under her hooves.",
   "tasks": ["Find your way through the corn maze.",
             "Search the field for Marigold's buried box. Listen for warmer and colder."],
   "games": ["CornMaze", "HotAndCold"],
   "outro": "Your spade clinks on a little wooden box. Inside are seeds wrapped in paper, each one labeled in Marigold's neat handwriting: moonflower, sweet pea, golden rose. \"She will want these when she is free,\" you say, and you tuck the box safely in your bag.",
   "recap": "In the corn maze you found your way and dug up Marigold's box of garden seeds."
  },
  {
   "id": "meadow", "title": "The Unicorn Meadow", "music": "meadow", "before": 3,
   "keepsake": "the rainbow light in your lantern",
   "simple": "Lilac finds her unicorn family! Learn the unicorn dance steps, and help plant their flower beds.",
   "intro": "In the middle of the maze is a secret meadow, full of clover and starlight. A herd of unicorns is grazing there, and Lilac gives a happy squeal. It is her family! Her mother, a tall unicorn with a mane like moonlight, bows her head to you. \"Thank you for keeping my daughter safe,\" she says. \"The unicorns will help you lead the dragons away from the cottage. But first, learn our dance and help us shape our flower beds, so we know you are ready.\"",
   "tasks": ["Learn the unicorns' dance. What step comes next?",
             "Help shape the flower beds in the meadow."],
   "games": ["PatternPath", "GardenShapes"],
   "outro": "The unicorns stamp their hooves in a happy rhythm. Lilac's mother touches her horn to your silver lantern, and it glows with a soft rainbow light. \"When you need us, call, and we will come.\" Lilac nuzzles your hand. She has decided to stay with you until the very end.",
   "recap": "Lilac found her unicorn family in the secret meadow, and they filled your lantern with rainbow light."
  },
  {
   "id": "vines", "title": "The Vine Gate", "music": "vines", "before": 4,
   "keepsake": "the empty potion bottle",
   "simple": "Thorny vines cover Marigold's cottage. Mix a magic potion to loosen them. The potion needs gold dust, so sneak some gold from a sleeping dragon. Shh!",
   "intro": "Thick, thorny vines wrap all around Marigold's cottage, as tight as a knot. You can see a candle in the window. \"Hello?\" calls a voice from inside. \"Is someone there?\" It is Marigold! \"The vines grew from a sleeping spell,\" she calls. \"A potion of exactly the right amount will loosen them. I can tell you the recipe. But the last thing it needs is gold dust, and the only gold nearby is in the hoard of a dragon sleeping on the hill. Please be very quiet!\"",
   "tasks": ["Sneak some gold from the sleeping dragon's hoard, without waking her.",
             "Mix the potion with exactly the right number of drops."],
   "games": ["DragonHoard", "PotionMeasure"],
   "outro": "You pour the potion over the roots. The vines shiver, sigh, and begin to loosen, one by one. Marigold presses her hand to the window. \"Almost there,\" she says. \"I can hear your unicorn humming. Thank you for coming for me.\"",
   "recap": "At the vine gate you sneaked gold from a sleeping dragon and mixed the potion that loosened the vines."
  },
  {
   "id": "ball", "title": "The Homecoming Ball", "music": "ball", "before": 5,
   "keepsake": "the golden star of courage",
   "simple": "There is a big party at the castle for Marigold! Play the rhyme game and the fair game with all your new friends.",
   "intro": "Bellflower has never seen a party like it. Lanterns hang from every tree, and the castle gardens are full of music. Queen Sweetpea and King Teddy Bear give a homecoming ball for Marigold, and you are the guest of honor. Marigold wears a gown the color of sunrise and laughs at Wizard Pembroke's terrible jokes. Brindle the ogre has come in his best waistcoat, and Ashwing lies curled outside the window so she can watch too. There is a rhyming game for the children and a fair with tables full of treasures.",
   "tasks": ["Join the rhyming game in the ballroom.",
             "Find the odd one out at the fair tables."],
   "games": ["RhymeRace", "OddOneOut"],
   "outro": "At midnight the music slows, and everyone gathers around you. Queen Sweetpea pins a small gold star on your Lantern Knight sash. \"For courage,\" she says. \"For kindness,\" says Marigold. \"Hmm hmm hmm,\" says Lilac, which means the very same thing. Your adventure is over, but your life in Bellflower is just beginning.",
   "recap": "At the homecoming ball Queen Sweetpea gave you the golden star of courage."
  }
 ],
 "hints": [
  ["Think of the days before electric lights. What did people light to see at night?",
   "A compass needle is a little magnet. It points the same way all day long.",
   "Count the days: Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday.",
   "What do people pour on a campfire to put it out?"],
  ["A map shows the roads and paths from above.",
   "The moon shines because sunlight bounces off it, like a mirror.",
   "January, February, March... count all the months.",
   "What do you turn in a lock to open a door?"],
  ["Tweety is the little yellow bird who carried Marigold's message.",
   "A dragonfly has six legs and four wings. It is an insect.",
   "Tri means three, like a tricycle with three wheels.",
   "Which is colder, snow or fire?"],
  ["Where do you go to borrow a book?",
   "Uni means one, like a unicycle with one wheel.",
   "The sun comes up in the east and goes down in the west.",
   "A moat is a ditch around a castle. It is often filled with something wet."]
 ],
 "epilogue": "Many years later, the children of Bellflower still tell the story of {name}, the Lantern Knight, who made friends with a lonely dragon, taught an ogre to count, and found her way through fog and corn by listening carefully. On the longest night of every winter they light a silver lantern in the castle window. And far away, in a secret meadow, a unicorn named Lilac hums along. The end.",
 "music": {
  "castle": "The castle theme", "archive": "The quiet archive", "cave": "Ashwing's cave",
  "dungeon": "The dungeon stair", "bridge": "The old bridge", "forest": "The fern forest",
  "maze": "The corn maze", "meadow": "The unicorn meadow", "vines": "The vine gate",
  "ball": "The homecoming waltz", "guardian": "The guardian gate", "hall": "The mini game hall",
  "life": "A life in Bellflower", "ending": "The ending song"
 }
};
if (typeof module !== "undefined") module.exports = {STORYBOOK};
