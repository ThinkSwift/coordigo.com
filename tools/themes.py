"""The themes people search the printables by (founder 2026-12-22, RDM-co-web-theme-pages): each one is a page of worksheets at
/library/<slug>/ and a page of cross stitch patterns at /cross-stitch/<slug>/, made by tools/library-pages.py.

A picture may be in several themes; the first one it appears in, the four seasons last, is its own (its breadcrumb and the row under it).
New pictures: add their ids here - library-pages.py stops when a picture has no theme, an id is unknown or a slug is taken.
name = the word in the titles, label = the word on its link (the name when absent); ws / cs = the page's own opening words, about what is on it. The ids are in the order shown."""

THEMES = [
 dict(slug='christmas', name='Christmas', ids='''genre-xmas-tree genre-santa-hat genre-reindeer genre-gingerbread genre-candy-cane genre-stocking genre-bauble
   genre-snowman genre-wreath genre-sleigh genre-gift-box genre-bell genre-holly gingerbread_house next3-nutcracker next3-snow-globe next3-toy-train
   next3-angel-topper next3-advent-candles next3-christmas-pudding next3-hot-cocoa genre-fireplace next3-cardinal
   fun-santa-stuck fun-snowman-nose''',
  ws='A Christmas tree, a gingerbread man, a reindeer, a stocking by the fire: each one starts as nothing but a list of coordinates. Plot the points, join them, and see what December sent you.',
  cs='Small enough to finish before the day: a tree, a stocking, a candy cane, a bauble. Stitch one for a card, a gift tag or an ornament in a little hoop.'),
 dict(slug='valentines-day', name='Valentine’s Day', ids='''genre-heart-balloon genre-arrow-heart genre-love genre-heart-cookies genre-heart-cake genre-lovebirds genre-rose genre-bow-quiver
   genre-chocolate-box genre-strawberries genre-love-lock genre-ring-box genre-letter genre-cups-clinking genre-diamond genre-teddy-bear
   fun-frog-prince fun-mouse-love fun-avocado''',
  ws='Hearts, a rose, a box of chocolates, Cupid’s bow. The picture stays hidden until the last points are joined, so the worksheet works as a valentine too: hand it over and let them find the heart.',
  cs='Hearts, lovebirds, a rose, the word LOVE. The right size for a card, a pocket or a little hoop to give on February 14.'),
 dict(slug='halloween', name='Halloween', ids='''genre-jack-o-lantern genre-ghost genre-black-cat genre-bat genre-witch-hat genre-witch-moon genre-haunted-house genre-spider-web
   genre-skull genre-cauldron genre-mummy genre-candy-corn genre-treat-bag genre-tombstone genre-broomstick genre-potion founder-theWickedWitch founder-theScarecrow
   fun-upright-bat fun-bed-monster fun-vampire fun-invisible-man''',
  ws='Something is hiding in these coordinates: a ghost, a black cat, a witch against the moon. Plot the points on the grid and find out before it finds you.',
  cs='A ghost, a black cat, a jack-o’-lantern and a very small haunted house. Quick October projects in a few bold colors, with black backstitch for the outlines.'),
 dict(slug='thanksgiving', name='Thanksgiving', ids='''genre-turkey genre-roast genre-pie genre-cornucopia genre-harvest-table genre-pilgrim-hat genre-cranberry-sauce genre-corn
   genre-wheat-sheaf genre-pumpkin-patch genre-apple-branch genre-harvest-moon''',
  ws='A turkey, a pumpkin pie, a cornucopia and the table they end up on. Something quiet to do with a pencil while the oven is busy.',
  cs='A turkey, a slice of pumpkin pie, a cornucopia. Little harvest patterns for a place card, a napkin corner or a small hoop on the table.'),
 dict(slug='new-year', name='New Year', ids='''genre-fireworks genre-popper genre-party-hat genre-clock genre-sunrise genre-dragon-head genre-lantern genre-firecrackers
   genre-tteokguk genre-mandarins daruma maneki_neko star_pinata
   fun-tiger-magpie''',
  ws='Fireworks and a clock at midnight for January 1; a dragon’s head, red lanterns and firecrackers for the Lunar New Year. Plot the points and the party appears.',
  cs='Fireworks, a clock at midnight, a daruma and a lucky cat, and red lanterns and a dragon’s head for the Lunar New Year. Small wishes in thread.'),
 dict(slug='winter', name='Winter', ids='''genre-snowman genre-mittens genre-ice-skate genre-beanie genre-scarf genre-sweater founder-penghy game-penguin genre-polar-bear
   next3-skier next3-downhill-skier next3-igloo next3-ice-fishing-hut next3-husky next3-snowy-owl next3-yeti genre-iso-house founder-snowVillage
   genre-pine-cone northern_lights next3-hot-cocoa
   fun-snowman-nose fun-penguin-fridge''',
  ws='Mittens, a penguin, a skier halfway down the hill, a village under snow. These last all winter, long after the Christmas ones are put away.',
  cs='Mittens, a penguin, an igloo at night, a village under snow. Patterns for the weeks when it is dark early and the chair by the lamp is the best place to be.'),
 dict(slug='easter-spring', label='Easter and spring', name='Easter and Spring', ids='''genre-egg-basket genre-bunny genre-lamb genre-tulips genre-daffodils genre-carrot duck genre-nest genre-cherry-blossom
   genre-seedlings genre-ladybug genre-bee-flower monarch genre-robin genre-birdhouse genre-rain-boots genre-watering-can rainbow genre-kite genre-snail genre-frog
   fun-chick''',
  ws='An egg basket, a bunny and a lamb for Easter, then tulips, a ladybug and a rainbow for the rest of spring. The coordinates come first, the garden after.',
  cs='An egg basket, a bunny and a lamb for Easter, and tulips, daffodils and cherry blossom for the weeks around it. Bright, small and quick to finish.'),
 dict(slug='summer', name='Summer', ids='''genre-beach-umbrella genre-beach-ball genre-flip-flops genre-sunglasses genre-sandcastle genre-palm-island genre-swim-ring genre-surfboard
   genre-shell-starfish genre-ice-cream genre-popsicle genre-watermelon genre-lemonade genre-crab genre-camping genre-firefly-jar genre-ferris-wheel genre-sunflower
   fun-pineapple''',
  ws='A sandcastle, a popsicle, a jar of fireflies. Print a few before the car ride: all anyone needs is a pencil and something to lean on.',
  cs='A beach umbrella, a slice of watermelon, a jar of fireflies. Patterns small enough to travel in a bag with one needle and a few threads.'),
 dict(slug='fall', name='Fall', ids='''genre-maple-leaf genre-rake-leaves genre-squirrel genre-fox genre-hedgehog genre-mushrooms genre-chestnuts genre-geese founder-theScarecrow
   genre-pumpkin-patch genre-apple-branch genre-owl genre-harvest-moon genre-pine-cone genre-wheat-sheaf founder-barn genre-sweater''',
  ws='A maple leaf, a fox in the leaves, geese on their way south. Autumn worked out one point at a time.',
  cs='A maple leaf, a hedgehog, mushrooms, a squirrel with its acorn. Oranges and browns that look right on plain white Aida.'),
 dict(slug='animals', label='Animals', name='Animal', ids='''genre-hedgehog genre-fox genre-bunny genre-black-cat genre-dog genre-giraffe founder-theCowardlyLion next3-festival-elephant
   genre-polar-bear next3-husky genre-cow genre-goat genre-lamb genre-reindeer genre-squirrel genre-frog genre-snail genre-chameleon genre-bat mole
   next3-sabre-toothed-cat genre-ladybug genre-bee-flower monarch genre-spider-web next3-ant-grasshopper genre-owl founder-penghy genre-octopus whale
   fun-meerkat fun-wolf fun-panda fun-kangaroo fun-skunk fun-fence-sheep fun-monkey-peek fun-zebra fun-capybara
   fun-dormouse fun-koala-lamp fun-hedgehog-balloon fun-hedgehog-cactus fun-gorilla-phone fun-gopher-golf fun-giraffe-car fun-raccoon fun-sloth
   fun-axolotl fun-cat-glass fun-car-dog fun-dog-table fun-croc-bird fun-cat-fishbowl fun-cat-lion fun-ant-cake fun-upright-bat
   fun-chameleon-lights fun-wolf-sheep fun-snail-mail fun-queen-bee fun-butterfly-dots fun-mouse-love fun-hat-rabbit''',
  ws='A giraffe, a fox, a chameleon, a mole asleep in its burrow. Guess the animal from the first few lines, then join the rest to see if you were right.',
  cs='A hedgehog, a fox, a bunny, a goat, a black cat. Small animals with a backstitched outline that gives each one its face.'),
 dict(slug='birds', label='Birds', name='Bird', ids='''genre-robin next3-cardinal genre-owl next3-snowy-owl genre-lovebirds genre-toucan duck genre-geese founder-penghy game-penguin
   next3-falcon-on-glove genre-turkey next3-dodo genre-nest genre-birdhouse
   fun-ostrich fun-kiwi fun-chick fun-chick-pilot fun-stork fun-guard-nest fun-owl-coffee fun-bird-notes fun-penguin-fridge
   fun-ugly-duckling fun-tiger-magpie fun-rubber-duck fun-phoenix fun-peacock fun-vulture fun-woodpecker fun-flamingo''',
  ws='A robin, an owl, a toucan, geese flying south, and one dodo that is not coming back. Join the points and the feathers fall into place.',
  cs='A robin, a cardinal on a snowy branch, a pair of lovebirds, an owl. Garden birds and a few from much farther away, each in a hoop you can hold in one hand.'),
 dict(slug='ocean', name='Ocean', ids='''genre-octopus whale seahorse jellyfish genre-clownfish genre-crab nautilus anglerfish genre-shell-starfish diver genre-anchor
   genre-lighthouse genre-sailboat genre-steamship pirate genre-chest genre-treasure-map genre-great-wave next3-outrigger-canoe genre-fishing
   fun-hermit-crab fun-pufferfish fun-kraken fun-shark-brush fun-bigger-fish fun-bottle fun-seal-bowl fun-axolotl fun-rubber-duck''',
  ws='A whale, a seahorse, a lighthouse, a pirate and his treasure map. Start at the first coordinate and work your way down to the anglerfish.',
  cs='A seahorse, a clownfish, a sailboat, a lighthouse. Blues and greens, with an anchor and a treasure chest for the bottom of the sea.'),
 dict(slug='flowers', label='Flowers and plants', name='Flower and Plant', ids='''genre-rose genre-tulips genre-daffodils genre-sunflower sunflowers genre-cherry-blossom genre-dandelion founder-theDeadlyPoppyField
   genre-bee-flower genre-holly genre-cactus genre-seedlings genre-mushrooms genre-maple-leaf genre-wheat-sheaf greenhouse genre-watering-can
   fun-topiary fun-flytrap fun-egg-flowers fun-hedgehog-cactus fun-broccoli''',
  ws='A rose, a dandelion clock, a vase of sunflowers, a cactus that asks for nothing. Every petal is a pair of coordinates.',
  cs='A rose, tulips, a sunflower, cherry blossom. One flower to a hoop, so three or four together make a little garden on the wall.'),
 dict(slug='food', name='Food', ids='''genre-pizza genre-hamburger genre-donut genre-cupcake genre-ice-cream genre-boba genre-sushi genre-watermelon genre-cherries genre-apple-branch
   orange genre-carrot genre-corn genre-frying-pan genre-popsicle genre-lemonade next3-hot-cocoa genre-pie genre-gingerbread genre-heart-cookies genre-candy-jar
   genre-strawberries genre-tteokguk genre-chestnuts genre-mandarins chef bakery food_truck genre-toaster
   fun-pineapple fun-tall-sandwich fun-avocado fun-tea-bath fun-pea-fork fun-dumpling-sauna fun-corn-hair fun-banana-coat fun-chilli
   fun-peas-canoe fun-broccoli fun-lunch-box fun-egg-flowers fun-ant-cake''',
  ws='Pizza, sushi, a donut, bubble tea. Do not plot these hungry: the smell is missing, but everything else turns up on the grid.',
  cs='Cherries, a cupcake, a donut, a slice of pizza. Kitchen patterns for a towel corner, a jar lid or a magnet by the recipes.'),
 dict(slug='space', name='Space', ids='''genre-astronaut genre-saturn genre-comet solar_eclipse game-ufo genre-starfighter genre-space-station genre-ray-gun genre-robot genre-invader
   earth genre-harvest-moon genre-sunrise northern_lights sunbeams tornado genre-storm rainbow
   fun-moon-gnome fun-moon-cat fun-alien fun-gumballs fun-cloud-umbrella''',
  ws='An astronaut, Saturn and its rings, a UFO over the city, and the weather nearer home. Navigation is by coordinates, as it should be.',
  cs='An astronaut, Saturn, a comet, a solar eclipse. Bold shapes in deep blues and bright yellows, for whoever checks the sky before bed.'),
 dict(slug='fairy-tales', label='Fairy tales and fantasy', name='Fairy Tale and Fantasy', ids='''genre-dragon genre-dragon-eye genre-wizard red_riding_hood rapunzel_tower beanstalk pumpkin_coach magic_lamp next3-flying-carpet
   founder-dorothy founder-theTinWoodman founder-theCowardlyLion founder-theScarecrow founder-theWickedWitch founder-theFlyingMonkeys founder-theEmeraldCity founder-theRescue
   founder-theLandOfOz genre-potion genre-slime next3-yeti next3-kappa next3-anubis
   fun-gulliver fun-new-clothes fun-medusa fun-phoenix fun-shoe-house fun-humpty fun-frog-prince fun-bremen fun-pinocchio
   fun-ugly-duckling fun-cheshire fun-wolf-sheep fun-dragon-candles fun-two-heads fun-bed-monster fun-monster fun-oni fun-kraken fun-vampire fun-invisible-man''',
  ws='Red Riding Hood, a beanstalk, a pumpkin coach, and most of the road to Oz. You know the stories; here you find out which one it is.',
  cs='A small dragon, Red Riding Hood, a magic lamp, a pumpkin coach and the friends from Oz. Stitch one story, or the whole shelf.'),
 dict(slug='knights-castles', label='Knights and castles', name='Knight and Castle', ids='''genre-knight genre-castle-gate genre-castle-siege genre-knights-duel genre-great-helm genre-round-shield genre-battle-axe
   founder-theGreatOz genre-energy-sword genre-samurai-helmet genre-greek-helmet genre-viking-prow next3-trojan-horse genre-crown genre-dragon
   fun-mouse-knight fun-magnet-knight fun-two-heads fun-guard-nest''',
  ws='A castle gate, a siege, two knights who will not settle it by talking. Helmets from Greece to Japan, all from the same kind of list of points.',
  cs='A knight, a castle gate, a round shield, a crown. Straight lines and strong colors, good for a badge or a bookmark.'),
 dict(slug='landmarks', label='Landmarks', name='Landmark', ids='''genre-eiffel genre-statue-of-liberty genre-big-ben genre-golden-gate genre-taj-mahal genre-pyramids next3-moai red_fuji pagoda
   windmill genre-volcano cable_car genre-skyline genre-lighthouse genre-ferris-wheel''',
  ws='The Eiffel Tower, Big Ben, the Taj Mahal, the pyramids of Giza. A trip around the world on a 16 × 16 grid, no passport.',
  cs='The Eiffel Tower, the Golden Gate Bridge, Big Ben, Mount Fuji in red. Small souvenirs of places you have been, or mean to go.'),
 dict(slug='houses', label='Houses', name='House and Cottage', ids='''genre-iso-house founder-snowVillage treehouse founder-barn genre-lighthouse bakery bookshop greenhouse windmill genre-haunted-house
   gingerbread_house rapunzel_tower next3-igloo next3-ice-fishing-hut genre-fireplace genre-armchair genre-lake-moon founder-theLandOfOz genre-camping
   fun-shoe-house fun-secret-door fun-keyhole fun-sleepwalker fun-santa-stuck''',
  ws='A snowy cottage, a treehouse, a red barn, a bookshop on the corner. Walls and roofs are kind to beginners: plenty of straight lines.',
  cs='A snowy cottage, a red barn, a corner bakery, a bookshop. Little houses that look best when you stitch a few and hang them as a street.'),
 dict(slug='cars-trains', label='Cars, trains and planes', name='Car, Train and Plane', ids='''genre-car genre-train genre-airplane genre-bus genre-fire-truck excavator tower_crane food_truck genre-hot-air-balloon cable_car
   genre-sailboat genre-steamship next3-outrigger-canoe next3-toy-train genre-starfighter firefighter
   fun-giraffe-car fun-square-wheel''',
  ws='A steam train, a fire truck, an excavator, a hot-air balloon. Things that go, held still long enough to plot.',
  cs='A car, a steam train, an airplane, a hot-air balloon. Patterns for a name banner, a patch or the lid of a toy box.'),
 dict(slug='art-culture', label='Art and culture', name='Famous Art and World Culture', ids='''mona_lisa starry_night scream pearl_earring genre-great-wave red_fuji genre-mondrian genre-stained-glass genre-quilt
   matryoshka genre-dala-horse maneki_neko daruma hahoe_mask totem_pole next3-rangoli next3-henna-hand next3-eye-of-horus next3-anubis next3-pan-flute ballerina genre-palette-brush
   fun-van-gogh fun-mozart fun-newton-apple fun-rocking-napoleon fun-tiger-magpie fun-oni fun-opera-glass fun-luchador fun-tut''',
  ws='The Mona Lisa, The Starry Night, The Great Wave, each redrawn in straight lines. Then a matryoshka, a rangoli and a Korean mask, from a different kind of museum.',
  cs='The Mona Lisa, The Great Wave and a Mondrian that might have been made for cross stitch. Then a Dala horse, a matryoshka and a rangoli.'),
 dict(slug='games-music-sports', label='Games, music and sports', name='Game, Music and Sport', ids='''genre-game-controller genre-arcade-cabinet genre-handheld-console genre-adventurer genre-invader genre-dice genre-vr-headset
   genre-guitar genre-drum genre-headphones genre-basketball genre-skateboard genre-surfboard next3-skier genre-ice-skate genre-kite genre-trophy genre-clapperboard
   fun-brain-lift fun-bowling-pins fun-gopher-golf fun-claw-machine fun-grandma-skate fun-opera-glass fun-mozart fun-kangaroo fun-luchador
   fun-wolf fun-bird-notes fun-strongman''',
  ws='A game controller, an arcade cabinet, a guitar, a skateboard. The grid is only 16 × 16, about the size of an old game character, and that is plenty.',
  cs='A game controller, a space invader, a guitar, a pair of headphones. Pixels and cross stitches have always got on well.'),
 dict(slug='school', label='School and science', name='School and Science', ids='''genre-pencil genre-book genre-backpack genre-bus genre-scissors genre-palette-brush genre-microscope genre-lightbulb genre-laptop
   earth ammonite geode genre-volcano genre-hourglass typewriter genre-trophy detective
   fun-bookworm fun-brain-lift fun-newton-apple''',
  ws='A pencil, a microscope, a volcano, the layers of the Earth. Short plotting practice that ends in a picture instead of a grade.',
  cs='A pencil, a book, a microscope, a light bulb. Small thank-yous for a teacher, a lab partner or the person who fixed your code.'),
 dict(slug='home', label='Around the house', name='Everyday Object', ids='''genre-teddy-bear genre-yarn-and-needles genre-camera genre-smartphone pocket_watch genre-sneaker genre-armchair genre-toaster genre-piggy-bank
   genre-watering-can genre-padlock-key genre-hammer genre-broom-dustpan genre-first-aid-kit genre-letter genre-sunglasses genre-scissors
   fun-sock-washer fun-hungry-mailbox fun-jack-box fun-finger-puppets fun-balloon-dog''',
  ws='A toaster, a sneaker, a piggy bank, a hammer. Ordinary things are the hardest to guess, because nobody expects a toaster.',
  cs='Yarn and needles, a camera, a teddy bear, a pocket watch. Things from around the house, for the one person who will get the joke.'),
 dict(slug='funny', label='Funny pictures', name='Funny', ids='''fun-sock-washer fun-penguin-fridge fun-tea-bath fun-pea-fork fun-dumpling-sauna fun-brain-lift fun-grandma-skate fun-gorilla-phone
   fun-snail-mail fun-sloth fun-santa-stuck fun-medusa fun-new-clothes fun-rocking-napoleon fun-square-wheel fun-balloon-dog
   fun-hat-rabbit fun-pufferfish fun-skunk fun-giraffe-car fun-koala-lamp fun-bowling-pins fun-banana-coat fun-corn-hair
   fun-shark-brush fun-raccoon fun-cat-glass fun-cheshire fun-hungry-mailbox fun-moon-gnome fun-zebra fun-magnet-knight
   fun-rubber-duck fun-opera-glass fun-van-gogh fun-kiwi fun-vulture fun-woodpecker fun-flamingo fun-strongman''',
  ws='A washing machine that eats socks, a penguin in the fridge, a pea running from a fork. The coordinates keep a straight face; the picture does not.',
  cs='A tea bag in a hot bath, a brain lifting weights, a skunk with a clothespin. Small jokes in thread, for the wall where people wait.'),
]
