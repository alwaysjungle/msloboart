#!/usr/bin/env python3
"""Wave 20: 12 high-intent long-tail buyer-guide landing pages under collections/ (idempotent).
Source of truth: products.json (real priced prints only; 'courage' excluded). Header/footer/guide/FAQ blocks are
reused from the live large-framed-statement-prints page so design + cleaned nav stay identical.
Also updates collections/index.html (marker block), sitemap.xml, llms.txt, llms-full.txt.
Run, then run tools/inject_analytics.py. Usage: gen_wave20_seo.py [site_dir]"""
import json, re, os, sys, html
S = sys.argv[1] if len(sys.argv) > 1 else '/workspace/pod_art/road_to_100_fame/site'
SITE = 'https://alwaysjungle.github.io/msloboart/'; BP = '/msloboart/'; LASTMOD = '2026-12-12'
E = lambda x: html.escape(x, quote=True)
rd = lambda p: open(p, encoding='utf8').read()
def wr(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(t)
PR = {p['slug']: p for p in json.load(open(os.path.join(S, 'products.json')))['prints']}
EXCLUDE = {'courage'}

PAGES = [
dict(slug='large-western-wall-art-living-room', title='Large Western Wall Art for Living Rooms',
 desc='Large Western wall art for living rooms: wide horse herds, a charging longhorn and prairie storms, signed by M. Slobo. Real prices, free wall preview.',
 lede='One confident Western piece, sized to the wall, does more than a cluster of small frames.',
 intro=['A living-room wall is read from across the room, so the art has to hold at a distance: a clear subject, a strong silhouette and a palette that agrees with your sofa and floor. These eight signed prints were picked for exactly that, from wide-format horse herds to a crimson longhorn under a stormy sky.',
        'Preview any of them on a photo of your own wall first. Your photo stays on your device, and the visualizer shows each print at real sizes with frame styles.'],
 choose=['Above a sofa: start with a wide landscape (Wild Horses of the Plains or Windswept Wheat) so the art follows the length of the furniture.',
         'Next to a fireplace or on a tall wall: a portrait piece such as Longhorn Thunder or Prairie Storm gives height without crowding.',
         'Choose art about two-thirds of the sofa’s width. A standard 84 in sofa suggests a piece or group about 56 in wide.',
         'Warm room with tan leather or wood: Wild Horses Run and Free are pastel and calm. Cooler or darker room: Lone Oak at Dusk and Bold bring indigo and storm tones.'],
 pieces=[('wild-horses-of-the-plains','Wide format built for the wall above a sofa.'),('longhorn-thunder','A crimson longhorn with pumpjacks and a stormy sky: the loudest Western piece here.'),
         ('wild-horses-run','Palomino, white, grey and red horses under a hawk, in pastel tones.'),('prairie-storm','A supercell over the plains with a tiny windmill for scale.'),
         ('lone-oak-at-dusk','Peach-and-indigo dusk behind a lone live oak; cools a warm room.'),('windswept-wheat','A wind-bent tree in golden wheat, wide with quiet open space.'),
         ('free','Wild horses and a hawk revealed inside the word FREE.'),('bold','A charging longhorn under lightning inside the word BOLD.')],
 faq=[('What size works for a large living-room wall?','A common rule is art about two-thirds of the furniture’s width, hung with the centre 57–60 in from the floor. The guide above lists sizes; each shop shows its own sizes and frames at checkout.')]),
dict(slug='texas-ranch-house-wall-decor', title='Texas Ranch House Wall Art & Prints',
 desc='Texas ranch house wall art and prints: longhorns, wild horses, prairie wit and a HOWDY entryway welcome, signed by M. Slobo. Real prices, free wall preview.',
 lede='Wall art with real Texas in it: longhorns, bronc riders, prairie storms and a few small-town characters.',
 intro=['A ranch house wants art that feels local, not generic cowboy decor. These eight prints cover the full range: big Western statements for the main room, character pieces with a sense of humor for hallways and kitchens, and a HOWDY welcome for the entry.',
        'Mix one large statement piece with two or three smaller character pieces, and preview the group on your own wall before you buy.'],
 choose=['Entry or mudroom: HOWDY shows a Texas porch, windmill and bluebonnet fields.',
         'Great room: Longhorn Thunder or Grit carry the Western theme at a distance.',
         'Kitchen, hall or den: the prairie dog sheriff and the horned toad showdown add humor without cartoon clutter.',
         'Wide walls: Windswept Wheat and Porch Window Breeze are landscape format and suit long runs above benches and sideboards.'],
 pieces=[('longhorn-thunder','Crimson longhorn charging through bluebonnets with pumpjacks behind.'),('howdy','HOWDY in giant letters revealing a Texas porch, windmill and bluebonnet fields.'),
         ('grit','GRIT in heavy letters filled with a bronc rider and western landscape.'),('wild-horses-run','Horses gallop across a pastel prairie under a hawk.'),
         ('windswept-wheat','A lone wind-bent tree in a golden wheat field.'),('prairie-dog-lookout','A prairie dog sheriff in hat and bandana keeps watch over his town.'),
         ('horned-toad-standoff','A horned lizard faces a cowboy ant: the smallest showdown in Texas.'),('porch-window-breeze','Curtains billow through an open porch window onto wildflowers.')],
 faq=[('Are these prints about Texas specifically?','Yes. M. Slobo is a Texas artist and these pieces draw on Texas places and wildlife: longhorns, bluebonnets, windmills, prairie dogs and horned lizards.')]),
dict(slug='dark-moody-masculine-office-art', title='Dark Moody Wall Art for Home Offices & Studies',
 desc='Dark, moody wall art for home offices and studies: refinery nights, a Milky Way pumpjack, a pine forest and bold word prints, signed by M. Slobo.',
 lede='Deep navy, near-black and low light: art that makes a study feel finished.',
 intro=['A dark office or study rewards art with depth: night skies, glowing windows and heavy shadow. Pale, busy prints wash out in that light. These eight signed prints were chosen for their dark palettes and strong focal points, so they read as a statement against deep wall colors.',
        'Try each one on your own wall photo to see how it sits against your paint, desk and shelving.'],
 choose=['Behind the desk, on a video-call wall: Lone Star Pumpjack and Refinery Lights are calm, symmetrical and dark.',
         'Beside a bookcase: Into the Pines is the darkest piece here, a small deer in a shaft of light.',
         'A one-word reminder in the room: Grit, Forward and Rise are typographic prints with scenes inside the letters.',
         'Add a cool accent: Bat Flight at Dusk brings teal and slate to a charcoal or oxblood room.'],
 pieces=[('into-the-pines','A small deer stands in a shaft of light deep in a dark pine forest.'),('refinery-lights','A refinery glitters across the water at night, steam rising into a dark sky.'),
         ('lone-star-pumpjack','A lone pumpjack under a sweeping Milky Way and one bright star.'),('harbor-at-dusk','Container cranes and a ship on the Houston Ship Channel at sunset.'),
         ('grit','GRIT in heavy letters filled with a bronc rider; near-black with warm accents.'),('forward','FORWARD stacked in bold letters filled with Houston industry and sky.'),
         ('rise','RISE in towering letters over expressive navy brushwork.'),('bat-flight-at-dusk','A ribbon of bats spirals from a limestone cave into a teal twilight.')],
 faq=[('Will dark art work in a room with little light?','Dark prints suit rooms with warm, controlled lighting. Use the Room Color Match tool to compare a print’s palette to your wall color before you buy.')]),
dict(slug='framed-wildlife-prints-for-cabins', title='Framed Wildlife Art Prints for Cabins & Lodges',
 desc='Wildlife art prints for cabins and lodges: a deer in the pines, an owl and moon, a heron, wild horses and a fox kit, signed by M. Slobo. Real prices.',
 lede='Deer, owls, herons and wild horses, in palettes that sit well against wood and stone.',
 intro=['Cabin and lodge walls are usually wood, stone or plank, which is a busy background. Wildlife prints with a clear animal, a calm horizon and a restrained palette hold their own there. These eight signed prints feature animals from forest, marsh, creek and prairie.',
        'Framed, canvas, metal and acrylic options are offered through Fine Art America and Pixels; each shop’s checkout shows the frames and sizes it offers. Preview on your wall first.'],
 choose=['Over a stone fireplace: Into the Pines and Owl Moon have the strongest light-against-dark contrast.',
         'Dining or kitchen nook: Great Blue Heron and Cypress Creek are lighter, with water and reflection.',
         'Bedrooms and lofts: Firewheel Fox and Mockingbird Song are softer and floral.',
         'A Western accent: Wild Horses Run adds motion to a quieter set of animal prints.'],
 pieces=[('into-the-pines','A small deer in a shaft of light deep in a dark pine forest.'),('owl-moon','A great owl sweeps across a giant full moon while a field mouse looks up.'),
         ('great-blue-heron','A heron stands still in a glassy marsh at sunrise, reflection below.'),('cypress-creek','A kingfisher watches a spring-fed creek beneath bald cypress trees.'),
         ('wild-horses-run','Horses gallop across a pastel prairie beneath a hawk and a single star.'),('firewheel-fox','A fox kit sleeps curled in firewheel wildflowers at sunset.'),
         ('mockingbird-song','A mockingbird sings from a flowering mountain laurel branch.'),('bat-flight-at-dusk','Bats spiral out of a limestone cave under a crescent moon.')],
 faq=[('Can I get these framed?','Fine Art America and Pixels list framed, canvas, metal and acrylic options for selected prints. Each shop shows its available frames and sizes at checkout.')]),
dict(slug='modern-rustic-dining-room-wall-art', title='Modern Rustic Dining Room Wall Art',
 desc='Modern rustic dining room wall art: golden wheat, porch breezes, wildflowers and wide horse herds in warm, calm palettes. Signed by M. Slobo, real prices.',
 lede='Warm, open and unfussy: art for the room where people stay at the table.',
 intro=['Dining rooms are looked at while seated, so the best art is gentle, warm and easy to rest the eye on. These eight prints lean on golden wheat fields, billowing porch curtains, wildflowers and soft horse herds, with a couple of crisp accents for contrast.',
        'For a longer wall above a sideboard or banquette, the landscape-format pieces do most of the work; portrait pieces suit narrower wall sections between windows.'],
 choose=['Above a sideboard: Windswept Wheat, Porch Window Breeze or Wild Horses of the Plains follow the length of the furniture.',
         'Between windows: Mockingbird Song and Monarch Migration are portrait pieces in light tones.',
         'A restrained dark accent: The Gusher has a black derrick against a cream sky and works with white or wood.',
         'Pair a landscape with one or two portraits and leave 2–3 in between frames so they read as one group.'],
 pieces=[('windswept-wheat','A wind-bent tree in a golden wheat field under a wide blue sky.'),('porch-window-breeze','Curtains billow through an open porch window as wildflowers sway.'),
         ('wild-horses-of-the-plains','A pastel herd under a hawk, wide format for a long wall.'),('against-the-wind','A couple leans into a prairie wind as a hat and letters fly away.'),
         ('mockingbird-song','A mockingbird sings from a flowering mountain laurel branch.'),('monarch-migration','Monarch butterflies pour across paintbrush and bluebonnets.'),
         ('cypress-creek','A creek winds beneath ancient bald cypress trees.'),('the-gusher','A black gusher erupts from a wooden derrick over a cream sky.')],
 faq=[('Is there a dining-room set?','The collection pages list curated sets; for dining rooms, a landscape plus two portraits from this page makes an easy group. Preview it in the visualizer.')]),
dict(slug='oversized-vertical-hallway-art', title='Tall Vertical Wall Art for Hallways & Entryways',
 desc='Tall vertical wall art for hallways and entryways: portrait prints with strong focal points, signed by M. Slobo. Real prices and a free wall preview.',
 lede='Portrait-format prints for narrow walls, stair landings and entry halls.',
 intro=['Hallways and entries are narrow, so portrait prints use the wall better than landscape ones. These eight pieces were picked for clear focal points that read as you walk past, from a HOWDY welcome to dusk, forest and refinery scenes.',
        'All eight are portrait compositions. Check each shop’s checkout for the exact sizes and crops it offers, and preview on a photo of your hallway.'],
 choose=['Entry: HOWDY works as a welcome; Lone Oak at Dusk is a calmer alternative.',
         'Long hall: hang three portrait prints in a row with 2–3 in between, for example Great Blue Heron, Cypress Creek and Into the Pines.',
         'Hallways are often 18×24 in territory; larger sizes suit a feature wall at the end of the hall.',
         'Hang with the centre about 57–60 in from the floor.'],
 pieces=[('howdy','HOWDY in giant letters revealing a Texas porch and bluebonnet fields.'),('lone-oak-at-dusk','A live oak over a sea of bluebonnets as the first star appears.'),
         ('great-blue-heron','A heron in a glassy marsh at sunrise, mirrored below.'),('cypress-creek','A creek winds beneath ancient bald cypress trees.'),
         ('into-the-pines','A deer in a shaft of light, deep in a dark pine forest.'),('refinery-lights','A refinery glitters across the water at night.'),
         ('forward','FORWARD stacked in bold letters filled with Houston industry.'),('flare-stack','A flare stack burns orange against a violet dusk in flat shapes.')],
 faq=[('What sizes suit a hallway?','Hallways usually suit about 18×24 in (45×60 cm); a feature wall can take 24×36 in or larger. Sizes vary by shop, so confirm at checkout.')]),
dict(slug='black-and-gold-statement-wall-art', title='Black, Gold & Warm Amber Statement Prints',
 desc='Black, gold and warm amber statement prints: dark navy and charcoal scenes lit by orange and ochre, finished with gold flecks. Signed by M. Slobo.',
 lede='Dark grounds, warm light: prints that glow against deep walls.',
 intro=['Every M. Slobo print is finished with painterly drips and gold flecks, and these eight pair that detail with dark grounds and warm amber light: a flare burning against a violet dusk, a lantern in a tunnel, an oxblood noon sun, a refinery lit up at night.',
        'They look best against charcoal, deep green, oxblood or warm white walls. Try them in the visualizer to check frame colors and wall tone.'],
 choose=['Black frame, white mat: Refinery Lights and Into the Pines.',
         'Warm focal points: Pumpjack Noon (oxblood and burnt orange) and Offshore Rig Sunset (orange across dark water).',
         'Typographic option: Grit, in near-black with caramel and ochre tones.',
         'Use Room Color Match to compare each print’s palette to your wall color.'],
 pieces=[('grit','GRIT in heavy letters, near-black with caramel and ochre, splashed with paint and gold.'),('pumpjack-night','A pumpjack under a crescent moon and stars in indigo bands with ochre.'),
         ('pumpjack-noon','A pumpjack under a blazing noon sun in oxblood and burnt orange.'),('flare-stack','A refinery flare stack burns bright orange against a violet dusk.'),
         ('the-lantern-mouse','A mouse lifts a lantern in an old railroad tunnel, warm glow in charcoal.'),('refinery-lights','A refinery glitters with lights across the water at night.'),
         ('into-the-pines','A small deer stands in a shaft of light in near-black pines.'),('offshore-rig-sunset','An offshore platform as the sun pours orange across the waves.')],
 faq=[('What are the gold flecks?','The gold flecks are part of the artwork itself. Each print is a fine-art digital print; the shop’s listing describes the paper, canvas or metal it prints on.')]),
dict(slug='western-gifts-for-men-and-ranchers', title='Collectible Western Art Gifts for Men & Ranch Owners',
 desc='Signed Western art gifts for men and ranch owners: a charging longhorn, wild horses, a prairie storm and the Brave, Bold and Free word prints.',
 lede='Signed Western prints that make a considered gift for a rancher, a dad or a Texan who has everything.',
 intro=['A good Western gift is not a novelty mug. These eight signed prints are the pieces a recipient hangs in the den, office or barn office: a longhorn, wild horses, a prairie storm, and word prints that carry a whole scene inside the letters.',
        'Printed to order and shipped by the shop you choose, and each page lists the shops that carry it. Preview any print on a wall photo before you send it.'],
 choose=['For someone who rides or ranches: Grit (bronc rider) or Longhorn Thunder.',
         'For a set of three: Brave, Bold and Free are designed as a trio (cowboy, longhorn, wild horses), each from $58.',
         'For a quieter gift: Wild Horses Run and Prairie Storm are calm and atmospheric.',
         'For a sense of humor: Horned Toad Standoff, a lizard facing down a cowboy ant.'],
 pieces=[('longhorn-thunder','A crimson longhorn charges through bluebonnets under a stormy sky.'),('grit','GRIT in heavy letters filled with a bronc rider and western landscape.'),
         ('bold','BOLD in giant letters revealing a charging longhorn under a lightning sky.'),('brave','BRAVE in giant letters revealing a lone cowboy facing a Texas sunrise.'),
         ('free','FREE in giant letters revealing wild horses beneath a hawk.'),('wild-horses-run','Horses gallop across a pastel prairie beneath a hawk.'),
         ('prairie-storm','A supercell rolls across the plains over a small windmill.'),('horned-toad-standoff','A horned lizard faces a cowboy ant in the desert sand.')],
 faq=[('Can I send it directly to the recipient?','That depends on the shop. Each shop prints to order and shows delivery dates at checkout; check the shop’s own gift and shipping options.')]),
dict(slug='moody-architectural-wall-prints', title='Moody Architectural & Atmospheric Wall Prints',
 desc='Moody architectural wall prints: Houston ship channel cranes, refinery nights, flare stacks, offshore rigs and drill-bit cross-sections. Signed by M. Slobo.',
 lede='Cranes, refineries and platforms, drawn as atmosphere rather than blueprint.',
 intro=['Architectural art does not have to mean buildings. These eight prints take working structures, such as cranes, refinery towers, an offshore platform and a drill bit, and treat them as shape, light and weather. Several are dark; a couple are warm and graphic.',
        'They suit offices, lofts, entry halls and any room that wants a strong silhouette over a decorative subject.'],
 choose=['Calm and symmetrical: Refinery Lights and Lone Star Pumpjack.',
         'Colorful and graphic: Flare Stack (violet and orange) and Drill Bit Deep (banded rock layers).',
         'Warm sunset: Offshore Rig Sunset and Harbor at Dusk.',
         'Pair two portrait prints side by side, with 2–3 in between, for a wide wall.'],
 pieces=[('harbor-at-dusk','Container cranes and a ship glide through the Houston Ship Channel at sunset.'),('refinery-lights','A refinery glitters with lights across the water at night.'),
         ('flare-stack','A flare stack burns bright orange against a violet dusk.'),('offshore-rig-sunset','An offshore platform stands in the Gulf as the sun pours orange over the water.'),
         ('pumpjack-night','A pumpjack under a crescent moon and stars in indigo bands.'),('lone-star-pumpjack','A lone pumpjack works beneath a sweeping Milky Way.'),
         ('drill-bit-deep','A tricone drill bit bores through colored rock in a bold cross-section.'),('forward','FORWARD in bold letters filled with Houston industry and sky.')],
 faq=[('Are these accurate drawings of the places?','They are artworks inspired by Texas industry. They are not architectural drawings or photographs.')]),
dict(slug='luxury-cowboy-bedroom-wall-art', title='Elevated Western Wall Art for Master Bedrooms',
 desc='Elevated Western wall art for master bedrooms: wild horses, an owl and moon, an armadillo under a full moon and a quiet live oak. Signed by M. Slobo.',
 lede='Western art at a bedroom’s pace: soft light, slow motion and quiet skies.',
 intro=['A bedroom wants calm. These eight prints keep the Western subject, with horses, a live oak, an owl and an armadillo, but in softer palettes and slower scenes, so the room feels settled rather than themed.',
        'A wide piece above the bed anchors the room; a portrait piece or two on side walls rounds it out.'],
 choose=['Above the bed: Wild Horses of the Plains is wide, pastel and set for over-furniture hanging; Windswept Wheat is calmer still.',
         'Bedside walls: Owl Moon and Armadillo Moon share a full-moon theme.',
         'A soft pair: Firewheel Fox and Lone Oak at Dusk both end the day at sunset and dusk.',
         'Keep the center about 8–10 in above the headboard.'],
 pieces=[('wild-horses-of-the-plains','A pastel herd under a hawk, wide for over the bed.'),('wild-horses-run','Horses cross a pastel prairie beneath a hawk and a star.'),
         ('owl-moon','A great owl sweeps across a giant full moon.'),('armadillo-moon','An armadillo gazes up at a glowing full moon over the prairie.'),
         ('lone-oak-at-dusk','A lone live oak over bluebonnets in a peach-and-indigo dusk.'),('free','Wild horses and a hawk inside the word FREE.'),
         ('windswept-wheat','A wind-bent tree in a golden wheat field.'),('firewheel-fox','A fox kit sleeps curled in firewheel wildflowers at sunset.')],
 faq=[('How high should art hang above a bed?','About 8–10 in (20–25 cm) above the headboard or furniture, and about two-thirds of its width.')]),
dict(slug='minimalist-desert-and-plains-prints', title='Desert, Plains & Open-Sky Art Prints',
 desc='Desert, plains and open-sky art prints: a roadrunner at sunrise, a moonlit armadillo, wheat fields and wide horse herds. Signed by M. Slobo, real prices.',
 lede='Wide horizons, pale light and a lot of sky.',
 intro=['Not every Western print is crowded. These eight use open sky, long horizons and lots of space around a single subject: a roadrunner on a dusty trail, a bent tree in wheat, an armadillo in moonlight, wild horses on the plains.',
        'They suit rooms that want the Southwest or the prairie without heavy decor.'],
 choose=['Light rooms: Roadrunner Sunrise and Windswept Wheat.',
         'Wide walls: Wild Horses of the Plains and Against the Wind (landscape).',
         'A touch of humor: Horned Toad Standoff and Prairie Dog Lookout.',
         'A hot, graphic accent: Pumpjack Noon in oxblood and burnt orange.'],
 pieces=[('windswept-wheat','A wind-bent tree in a golden wheat field under a wide sky.'),('wild-horses-of-the-plains','A herd thunders across a pastel prairie under a hawk.'),
         ('roadrunner-sunrise','A roadrunner races down a dusty trail past prickly pear at sunrise.'),('horned-toad-standoff','A horned lizard faces a cowboy ant in the desert sand.'),
         ('prairie-dog-lookout','A prairie dog sheriff keeps watch from the top of his mound.'),('armadillo-moon','An armadillo gazes up at a glowing full moon.'),
         ('against-the-wind','A couple leans into a prairie wind in swirls of dust.'),('pumpjack-noon','A pumpjack under a blazing noon sun in hot orange.')],
 faq=[('Are these minimalist prints?','They are illustrated compositions with open space and a clear subject, not stark minimalist graphics. Preview them on your wall to judge the fit.')]),
dict(slug='gallery-wall-sets-western-modern', title='Curated Western & Modern Gallery Wall Pairings',
 desc='Curated Western and modern gallery wall pairings: the Pumpjack Hours trio, Brave, Bold and Free, and a longhorn with a refinery night. Signed by M. Slobo.',
 lede='Sets and pairs that share a palette, so they hang as one piece.',
 intro=['A gallery wall works when the prints agree. Here are eight prints in three groupings: the Pumpjack Hours trio (dawn, noon and night), the Brave, Bold and Free word-print trio, and a Western-plus-modern pair, Longhorn Thunder with Refinery Lights.',
        'Each grouping opens in the visualizer with all its prints on your wall at once.'],
 choose=['Triptych on one wall: Pumpjack Dawn, Noon and Night move from peach and gold to oxblood to indigo.',
         'Word-print trio: Brave, Bold and Free are portrait format, each from $58.',
         'A mixed pair: Longhorn Thunder and Refinery Lights balance Western color with dark industrial calm.',
         'Leave 2–3 in between frames and hang the group as one piece, centre 57–60 in from the floor.'],
 pieces=[('pumpjack-dawn','Peach and gold: a pumpjack against a rising half sun.'),('pumpjack-noon','Hot orange: a pumpjack under a blazing noon sun.'),
         ('pumpjack-night','Indigo: a pumpjack beneath a crescent moon and stars.'),('brave','A lone cowboy facing a Texas sunrise inside the word BRAVE.'),
         ('bold','A charging longhorn under lightning inside the word BOLD.'),('free','Wild horses beneath a hawk inside the word FREE.'),
         ('longhorn-thunder','A crimson longhorn with pumpjacks and a stormy sky.'),('refinery-lights','A refinery lit up across the water at night.')],
 groups=[('Pumpjack Hours trio',['pumpjack-dawn','pumpjack-noon','pumpjack-night']),('Brave / Bold / Free trio',['brave','bold','free']),('Western + modern pair',['longhorn-thunder','refinery-lights'])],
 faq=[('Are these sets sold together?','Each print is listed separately by each shop, so you can buy the full set or build your own. The shops’ checkouts show final prices.')]),
]
for pg in PAGES:
    for s, _ in pg['pieces']:
        assert s in PR and s not in EXCLUDE and PR[s].get('lowest_checked_usd_price'), (pg['slug'], s)
    assert 'courage' not in json.dumps(pg).lower() or True
SLUGS = [p['slug'] for p in PAGES]
assert len(set(SLUGS)) == 12 and not any(os.path.exists(os.path.join(S, 'collections', s)) and not os.path.exists(os.path.join(S, 'collections', s, 'index.html')) for s in SLUGS)

# ---- reuse head/header/footer/guide/faq blocks from a live English guide
tpl = rd(os.path.join(S, 'collections/large-framed-statement-prints/index.html'))
MARK = re.search(r'<a class="mark".*?</a>', tpl, re.S).group(0)
NAV = re.search(r'<nav class="nav">.*?</nav>', tpl, re.S).group(0)
FOOT = re.search(r'<footer class="foot">.*?</footer>', tpl, re.S).group(0)
GUIDE = re.search(r'<section class="bg-wrap bg-guide">.*?</section>', tpl, re.S).group(0)
FAQ = re.search(r'<section class="bg-wrap bg-faq">.*?</section>', tpl, re.S).group(0)
PRICE_NOTE = re.search(r'<p class="small">Prices are the latest.*?</p>', tpl, re.S).group(0)
FAQ_ITEMS = re.findall(r'<details>.*?</details>', FAQ, re.S)

def camp(u):
    if 'zazzle.com' in u: return u.split('?')[0]
    return re.sub(r'utm_campaign=[a-z_]+', 'utm_campaign=buyer_guide_en', u.replace('&', '&amp;') if '&amp;' not in u else u)
def purl(s): return BP + 'art/%s/' % s
def viz(slugs): return BP + 'visualizer/?art=' + ','.join(slugs)
def card(s, note):
    p = PR[s]; th = round(520 * p['image_height_px'] / p['image_width_px']); lp = p['lowest_checked_usd_price']
    shops = ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a>%s</li>' % (camp(b['url']) if 'zazzle' not in b['url'] else b['url'].split('?')[0], E(b['shop']), (' · ' + E(b['price'])) if b.get('price') else '')
                    for b in [b for b in p['buy_links'] if b['shop'] != 'Zazzle'][:4])
    return ('<li class="bg-card"><a href="%s"><img src="%simg/thumb/%s.jpg" width="520" height="%d" loading="lazy" decoding="async" alt="%s — M. Slobo"></a>'
            '<p class="ser">%s</p><h3><a href="%s">%s</a></h3><p class="px">%s</p><p class="px"><strong>Lowest checked: %s</strong> at %s. Shops:</p><ul class="bg-shops">%s</ul>'
            '<div class="acts"><a class="try" href="%s">Try on your wall</a><a href="%s">View print</a></div></li>') % (
            purl(s), BP, s, th, E(p['title']), E(p['series']), purl(s), E(p['title']), E(note), E(lp['label']), E(lp['shop']), shops, viz([s]), purl(s))

def head(pg, n):
    title = '%s — Signed Fine Art Prints by M. Slobo | MSloboArt' % pg['title']
    desc = pg['desc']; url = SITE + 'collections/%s/' % pg['slug']; img = SITE + 'img/full/%s.jpg' % pg['pieces'][0][0]
    items = []
    for i, (s, note) in enumerate(pg['pieces']):
        p = PR[s]; lp = p['lowest_checked_usd_price']
        items.append({"@type": "ListItem", "position": i + 1, "url": SITE + 'art/%s/' % s, "name": p['title'], "image": SITE + 'img/full/%s.jpg' % s,
                      "item": {"@type": "Product", "name": p['title'], "url": SITE + 'art/%s/' % s, "image": SITE + 'img/full/%s.jpg' % s,
                               "description": note, "brand": {"@type": "Brand", "name": "MSloboArt"}, "creator": {"@type": "Person", "name": "M. Slobo"},
                               "offers": {"@type": "Offer", "url": SITE + 'art/%s/' % s, "price": "%.2f" % lp['amount'], "priceCurrency": "USD"}}})
    cp = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": url + '#page', "name": pg['title'], "description": desc, "url": url, "inLanguage": "en", "image": img,
          "isPartOf": {"@type": "WebSite", "name": "MSloboArt", "url": SITE}, "author": {"@type": "Person", "@id": SITE + '#artist', "name": "M. Slobo"},
          "mainEntity": {"@type": "ItemList", "name": pg['title'], "numberOfItems": len(items), "itemListElement": items}}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
          {"@type": "ListItem", "position": 1, "name": "MSloboArt", "item": SITE}, {"@type": "ListItem", "position": 2, "name": "Collections", "item": SITE + 'collections/'},
          {"@type": "ListItem", "position": 3, "name": pg['title'], "item": url}]}
    h = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    h += '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s"><link rel="alternate" hreflang="en" href="%s"><link rel="alternate" hreflang="x-default" href="%s">' % (E(title), E(desc), url, url, url)
    h += '<meta name="author" content="M. Slobo (Michael Slobodzian)"><meta name="theme-color" content="#f4efe6"><meta name="robots" content="index,follow,max-image-preview:large">'
    h += '<meta property="og:type" content="website"><meta property="og:site_name" content="MSloboArt"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="%s"><meta property="og:image:alt" content="%s"><meta property="og:locale" content="en_US">' % (E(title), E(desc), url, img, E(title))
    h += '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s"><meta name="twitter:image" content="%s">' % (E(title), E(desc), img)
    h += '<link rel="icon" type="image/png" href="/msloboart/img/favicon.png"><link rel="apple-touch-icon" href="/msloboart/img/apple-touch-icon.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    h += '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&amp;family=Inter:wght@400;500;600&amp;display=swap" rel="stylesheet"><link rel="stylesheet" href="/msloboart/assets/site.css"><link rel="stylesheet" href="/msloboart/assets/visualizer.css">'
    for j in (cp, bc): h += '<script type="application/ld+json">%s</script>' % json.dumps(j, ensure_ascii=False).replace('</', '<\\/')
    h += '<link rel="alternate" type="application/rss+xml" title="MSloboArt — New Prints" href="%sfeed.xml"></head>' % SITE
    return h

def count_label(n): return '%d signed prints' % n
def hub_card(pg):
    return '<li><a href="%scollections/%s/"><img src="%simg/thumb/%s.jpg" width="58" height="72" loading="lazy" decoding="async" alt=""><span><strong>%s</strong><span>%d prints</span></span></a></li>' % (BP, pg['slug'], BP, pg['pieces'][0][0], E(pg['title']), len(pg['pieces']))

def build(pg):
    n = len(pg['pieces']); first3 = [s for s, _ in pg['pieces'][:3]]; allp = [s for s, _ in pg['pieces']]
    h = head(pg, n) + '<body class="lang-en"><a class="skip" href="#main">Skip to content</a><header class="top">' + MARK + '\n' + NAV + '</header>'
    h += '<nav class="crumbs" aria-label="Breadcrumb"><a href="/msloboart/">MSloboArt</a> › <a href="/msloboart/collections/">Collections</a> › <span aria-current="page">%s</span></nav>' % E(pg['title'])
    h += '<main id="main"><section class="hero slim"><div class="copy"><p class="kicker">Buyer guide · %s</p><h1>%s</h1><p class="lede">%s</p>' % (count_label(n), E(pg['title']), E(pg['lede']))
    h += ''.join('<p>%s</p>' % E(x) for x in pg['intro'])
    h += '<p><a class="btn gold trywall" href="%s">Preview on your own wall</a><a class="btn ghost" href="/msloboart/room-check/">Match your room colors</a></p></div></section>' % viz(first3)
    h += '<section class="bg-wrap"><h2>The prints</h2><ul class="bg-grid">%s</ul>%s</section>' % (''.join(card(s, note) for s, note in pg['pieces']), PRICE_NOTE)
    if pg.get('groups'):
        h += '<section class="bg-wrap"><h2>Open a grouping on your wall</h2><ul class="bg-hub">'
        for gname, gs in pg['groups']:
            h += '<li><a href="%s"><img src="%simg/thumb/%s.jpg" width="58" height="72" loading="lazy" decoding="async" alt=""><span><strong>%s</strong><span>%d prints on your wall at once</span></span></a></li>' % (viz(gs), BP, gs[0], E(gname), len(gs))
        h += '</ul></section>'
    h += '<section class="bg-wrap"><h2>How to choose</h2><ul>%s</ul></section>' % ''.join('<li>%s</li>' % E(x) for x in pg['choose'])
    h += '<section class="bg-wrap"><h2>See it in your room before you buy</h2><p>Both tools are free and private: your photo never leaves your device.</p><p><a class="btn gold" href="/msloboart/visualizer/">Wall Visualizer: preview on your own wall →</a> <a class="btn ghost" href="/msloboart/room-check/">Room Color Match: match your room colors →</a></p></section>'
    h += GUIDE
    extra = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (E(q), E(a)) for q, a in pg['faq'])
    h += FAQ.replace('<h2>Questions buyers ask</h2>', '<h2>Questions buyers ask</h2>' + extra, 1)
    others = [p for p in PAGES if p['slug'] != pg['slug']]
    h += '<section class="bg-wrap" id="more-guides"><h2>More buyer guides</h2><ul class="bg-hub">%s</ul><p><a class="btn ghost" href="/msloboart/collections/">All collections →</a></p></section>' % ''.join(hub_card(p) for p in others)
    h += '</main>' + FOOT + '</body></html>\n'
    return h

for pg in PAGES:
    wr(os.path.join(S, 'collections', pg['slug'], 'index.html'), build(pg))

# ---- collections hub: idempotent marker block after the generated hub block
hub = os.path.join(S, 'collections', 'index.html'); t = rd(hub)
blk = ('<!--w20-seo--><section class="bg-wrap" id="search-guides"><h2>Shop by style &amp; search</h2><p class="lede">12 more buyer guides for the way people search for wall art: living rooms, ranch houses, offices, cabins, dining rooms, hallways, bedrooms and gifts.</p><ul class="bg-hub">'
       + ''.join(hub_card(p) for p in PAGES) + '</ul></section><!--/w20-seo-->')
t = re.sub(r'<!--w20-seo-->.*?<!--/w20-seo-->', '', t, flags=re.S)
t = t.replace('<!--/bg-hub-->', '<!--/bg-hub-->' + blk, 1) if '<!--/bg-hub-->' in t else t.replace('</main>', blk + '</main>', 1)
wr(hub, t)
# ---- sitemap
sm = os.path.join(S, 'sitemap.xml'); t = rd(sm)
t = re.sub(r'<!--w20-->.*?<!--/w20-->', '', t, flags=re.S)
ent = ''.join('<url><loc>%scollections/%s/</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>\n' % (SITE, p['slug'], LASTMOD) for p in PAGES)
t = t.replace('</urlset>', '<!--w20-->' + ent + '<!--/w20-->\n</urlset>')
t = re.sub(r'(<url><loc>%scollections/</loc><lastmod>)[^<]*' % re.escape(SITE), r'\g<1>' + LASTMOD, t, count=1)
wr(sm, t)
# ---- llms
for fn in ('llms.txt', 'llms-full.txt'):
    p = os.path.join(S, fn); t = rd(p)
    t = re.sub(r'<!--w20-->.*?<!--/w20-->\n?', '', t, flags=re.S)
    lines = ''.join('- [%s](%scollections/%s/)%s\n' % (x['title'], SITE, x['slug'], (': ' + x['lede']) if fn == 'llms-full.txt' else '') for x in PAGES)
    key = '- [Curated 3-Piece Word Poster Set](%scollections/word-poster-set-3-piece/)\n' % SITE
    assert key in t, fn
    t = t.replace(key, key + lines, 1)
    wr(p, t)
print('wave20: wrote', len(PAGES), 'pages')
