"""The cards by the reason to send one (founder 2026-12-23, RDM-co-web-cards): each is a list at /cards/<slug>/, made by tools/card_pages.py.

Sorted by what each picture's own message says, not by what is drawn. A picture may be in several; the first one it appears in is its own
(its breadcrumb and the row under it). A picture in none is still a card, in /cards/. h1/title are English; name = the key in tools/card-words.json."""
OCCASIONS = [
 dict(slug='valentines-day', name='Valentine’s Day', ids='''genre-rose genre-heart-balloon genre-lovebirds genre-arrow-heart genre-cherries genre-love genre-letter genre-heart-cookies genre-love-lock
   genre-bow-quiver genre-ring-box genre-strawberries genre-chocolate-box genre-eiffel genre-taj-mahal next3-pan-flute genre-teddy-bear genre-heart-cake pearl_earring mona_lisa''',
  sub='A rose picked this morning, two birds on the same branch, a lock with no take-backs. Say it in your own words, or let the picture say it.'),
 dict(slug='birthday', name='Birthday', ids='''star_pinata genre-party-hat genre-cupcake genre-popper genre-fireworks genre-gift-box genre-crown genre-ice-cream genre-dandelion genre-donut genre-candy-jar
   genre-comet genre-beach-ball next3-trojan-horse next3-festival-elephant genre-cups-clinking''',
  sub='A piñata, a party hat, a cupcake that counts every win. Write the wish yourself, or keep the one that comes with the picture.'),
 dict(slug='thank-you', name='Thank You', ids='''seahorse sunflowers pocket_watch firefighter genre-dala-horse genre-cranberry-sauce genre-pilgrim-hat excavator earth genre-statue-of-liberty maneki_neko genre-watering-can
   genre-first-aid-kit genre-tulips''',
  sub='For someone who carries a lot quietly, who showed up, or who gave you some of their time. Two lines are enough.'),
 dict(slug='thinking-of-you', name='Thinking of You', ids='''next3-cardinal genre-sweater detective genre-space-station genre-harvest-moon next3-snowy-owl next3-hot-cocoa genre-dog genre-train game-ufo genre-ghost genre-goat
   next3-skier genre-big-ben windmill genre-octopus next3-falcon-on-glove genre-wreath genre-fireplace genre-lighthouse genre-airplane next3-moai next3-dodo''',
  sub='A bit of red for a gray day, the same moon over both of you, a hug on its way. For no reason other than them.'),
 dict(slug='congratulations', name='Congratulations', ids='''genre-trophy genre-wheat-sheaf ballerina genre-saturn genre-ferris-wheel genre-hot-air-balloon genre-sunglasses genre-starfighter genre-diamond genre-crown genre-cupcake genre-cups-clinking
   genre-fireworks genre-popper rainbow tower_crane''',
  sub='A trophy that needs both hands, a harvest gathered at last, a toast to good company. For the new job, the exam, the ring or the keys.'),
 dict(slug='good-luck', name='Good Luck', ids='''genre-ladybug founder-theGreatOz monarch genre-potion genre-adventurer daruma diver genre-basketball next3-eye-of-horus genre-great-helm genre-knight genre-wizard founder-theCowardlyLion
   genre-dice genre-sneaker genre-lightbulb genre-seedlings genre-pyramids red_fuji genre-backpack next3-nutcracker next3-outrigger-canoe genre-clapperboard beanstalk founder-penghy''',
  sub='One small piece of luck, a steady hand, a sip of something with sparkles. For the day before the exam, the interview or the first step.'),
 dict(slug='get-well', name='Get Well', ids='''magic_lamp sunbeams genre-carrot tornado genre-hedgehog genre-ice-skate genre-holly genre-chestnuts genre-robot duck greenhouse genre-snail genre-hourglass genre-boba genre-lamb
   genre-lake-moon founder-theDeadlyPoppyField whale founder-barn genre-daffodils genre-sunflower''',
  sub='An easier week from a lamp, a cloud that is only in front of the sun, permission to be a little prickly. For someone who has to rest for a while.'),
 dict(slug='just-because', name='Just Because', ids='''genre-black-cat genre-astronaut genre-cactus genre-frog food_truck chef genre-camera treehouse genre-game-controller next3-yeti scream matryoshka genre-fox genre-headphones
   genre-pizza genre-bus next3-husky genre-squirrel genre-beach-umbrella genre-popsicle red_riding_hood founder-theFlyingMonkeys genre-snowman genre-owl rapunzel_tower pirate genre-treasure-map jellyfish''',
  sub='A cat that spent one of its lives startling you, lunch at the curb, a yeti that waves anyway. No occasion needed.'),
 dict(slug='christmas', name='Christmas', ids='''genre-xmas-tree genre-bauble next3-christmas-pudding genre-santa-hat genre-reindeer gingerbread_house genre-stocking genre-candy-cane genre-wreath genre-sleigh genre-bell genre-holly genre-gingerbread
   genre-gift-box next3-snow-globe next3-angel-topper next3-advent-candles next3-nutcracker next3-toy-train genre-snowman next3-hot-cocoa genre-fireplace next3-cardinal''',
  sub='A tree, a bauble, a pudding on fire and a stocking hung on pure faith. Send one tonight, or print it for the mantel.'),
 dict(slug='new-year', name='New Year', ids='''genre-firecrackers genre-sunrise genre-dragon-head genre-fireworks genre-popper genre-lantern genre-tteokguk maneki_neko daruma genre-clock genre-cups-clinking genre-mandarins''',
  sub='Firecrackers, a first sunrise and a clock at midnight; a dragon’s head and red lanterns for the Lunar New Year.'),
 dict(slug='easter', name='Easter and Spring', ids='''genre-egg-basket genre-bunny genre-lamb genre-tulips genre-daffodils genre-robin genre-cherry-blossom genre-nest genre-bee-flower genre-birdhouse genre-rain-boots genre-kite genre-carrot
   genre-ladybug genre-seedlings rainbow''',
  sub='All the eggs in one basket, a bunny with its ears up, and tulips that say everything will be fine.'),
 dict(slug='halloween', name='Halloween', ids='''genre-ghost genre-jack-o-lantern genre-candy-corn genre-treat-bag genre-witch-hat genre-haunted-house genre-black-cat genre-skull genre-broomstick genre-cauldron genre-witch-moon genre-bat genre-mummy
   genre-tombstone genre-spider-web genre-potion founder-theWickedWitch''',
  sub='A ghost that is only checking in, a house with interesting roommates, a bag of candy that is half yours. Okay, maybe a third.'),
 dict(slug='thanksgiving', name='Thanksgiving', ids='''genre-harvest-table genre-pilgrim-hat genre-turkey genre-cornucopia genre-cranberry-sauce genre-pie genre-roast genre-wheat-sheaf genre-corn genre-pumpkin-patch genre-apple-branch genre-harvest-moon''',
  sub='A seat at the table, a pie saved for last, a turkey with a simple plan: eat, laugh, nap. For whoever you are grateful for.'),
]
# the first page of /cards/: one of each kind, then the rest, newest first
FIRST = '''genre-rose next3-cardinal genre-black-cat star_pinata genre-sunflower genre-lighthouse next3-festival-elephant genre-astronaut
  genre-heart-balloon seahorse genre-trophy genre-ladybug next3-hot-cocoa genre-fireworks monarch next3-snowy-owl'''.split()
