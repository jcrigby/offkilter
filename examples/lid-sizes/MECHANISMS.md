# Mechanisms for the Missing Piece box: what others use

Research done 2026-12-06 at the owner's asking ("It seems modern boxes
use rare earth magnets a lot but I'm open to anything"). Nothing here
is designed or tested for this box.

**How far to trust it.** The session's network let web searches
through but not the pages themselves, so every "found" line below
rests on a search engine's summary of the page, not on the page. The
sources are mostly hobby build guides, two woodworking magazine
articles and one patent. Lines marked *mine* are general knowledge or
reasoning, not from a source. Open the links before building on any
one of them.

## What this box has to do

From `docs/HANDOFF.md`, in the owner's order:

1. Two tiles on top turn on posts, about 270 degrees each.
2. Turned right they nearly mesh, but not quite.
3. Pressing one plank of the bare floor (a wood spring over a window
   in the subfloor) lets the second tile slide away, "indirectly".
4. With room made, the tiles turn into mesh, and the tile slides home.
5. Meshed, the top can slide a little.
6. The top slid, a drawer pulls out of a side.

So three gates are wanted, each a thing that blocks a motion until a
condition holds:

| gate | blocks | until |
|---|---|---|
| A | the second tile's slide | the plank is held down |
| B | the top's slide | both tiles are at the meshed angles and the second is home |
| C | the drawer | the top has slid |

## The families found

| family | how it locks | found in | for this box |
|---|---|---|---|
| Sliding panels and bars (himitsu-bako, *kannuki* slide keys) | a panel cannot move until another has moved a few millimetres out of its way | Japanese trick boxes; the searches gave no construction detail | gate C is this exactly: the slid top uncovers or releases the drawer |
| Sliding dovetail key | a small wooden key rides in a dovetailed groove and seats in a mortise; slid aside, the drawer is free | 18th-century secret drawers (Popular Woodworking, "It's a Secret") | gate C, all wood |
| Quaker lock | a wooden spring catch under a drawer; pressed up from below, the drawer is free | the same article, which calls these two "most" of period secret-drawer locking | the owner's plank is this turned over: a wood spring pressed to release |
| Wood spring latch | a flexing wooden tab hooks into a groove; pressing flexes it clear | Popular Woodworking's spring-joint box: tabs flex about 1/4 in and sit about 3/16 in into the groove; the groove on the spring side is cut short so the tab ends stay free | says a wood spring of this kind works and lasts well enough to publish; species and thickness "affect the flexibility", no figures found |
| Gravity pin | a loose pin or ball drops into a notch and blocks a slide until the box is tilted the right way, sometimes through a sequence of slots | US patent 5,411,261; many builds | not wanted: the tiles are worked with the box flat. Also see "what goes wrong" |
| Centrifugal | pins slide outward only when the box is spun on a table | Instructables "Centrifugal Equation Box" (nails in slots, with an impact-released magnet lock as well) | no: a lid with loose-looking tiles on it should not be spun |
| Magnet-held pin | a steel pin or a pin with a magnet in it is held in the locked place by a fixed magnet; a rap, a tilt or an outside magnet moves it | Family Handyman hidden lock (a 16d nail and a 1/4 in rare earth magnet); several builds | a way to do gate A without a link: see below |
| Repelling pair | a sprung magnet pin is pushed back into its hole by a like pole brought near from outside | Instructables dice vault: pen springs glued to magnets, the magnet's stand-out trimmed until it holds but opens | the tile itself could carry the "key" magnet: see below |
| Outside magnet key | a magnet slid over a plain spot pulls a hidden catch | KJ Magnetics' dowel-with-a-magnet latch; many | the weakest as a puzzle: "any strong magnet will open it" once the spot is guessed |
| Sprung ball detent | a ball on a spring clicks into a notch | hidden-compartment guides | not a lock but a feel: a click at the nearly-meshed pose and at the stops |
| Notched disc and fence | *mine*: as in a safe's combination lock, each turning part carries a disc with one notch; a bar can enter only when every notch faces it | not in the searches | gate B: see below |
| Decoys | false seams, false hinges, a hasp that does nothing | several builds; the owner's own point about veined joints | the scored plank joints on the floor |

## Magnets: what they are good for here

*Mine, except where a source is named.*

- **Gate A with no link under the floor.** A small pin with a magnet
  in its head sits in the second tile's carrier and is held up into a
  notch, locking the slide, by a steel screw or a second magnet set in
  the underside of the plank's free end. Pressing the plank moves
  that magnet, and the pin drops or is pushed out. It turns "pressing
  the plank could indirectly allow the piece to slide" into two glued
  magnets and a pin, with nothing to pivot.
- **Coupling through the floor.** A magnet in the underside of a top
  tile and another on a follower below will drag the follower round
  with the tile through 1/8 in of wood, with no hole. The posts still
  have to pierce the floor to hold the tiles, so this only matters if
  something should follow a tile without being fixed to its post.
- **A return spring for the slide** that cannot fatigue: two magnets
  set to repel, or one drawing the carrier home.
- **Feel.** A magnet in each top tile's lobe and one in the floor
  gives a soft pull at the nearly-meshed pose, where the owner wants
  the solver to stop and think. A sprung ball does the same with a
  click.

What goes wrong with magnets, from the sources:

- A solver with a strong magnet, or a compass, finds and works them
  from outside. One guide's only defence was that weak magnets would
  not do it.
- Locks held by a magnet or by gravity alone open to a hard rap. The
  centrifugal box's builders say theirs needs one, by design.
- Friction in wood can outweigh the magnet: one builder's box felt
  "stuck rather than cleverly locked".
- A magnet pressed in loosely was pulled out of its hole by the steel
  ball it worked; glue them in.
- Polarity: a builder with six magnet pins stresses all six must face
  the same way. Mark each magnet's pole before gluing.
- Neodymium is brittle and can shatter if two snap together.
- Catalogue pull figures are optimistic: one paper measured about
  2.1 kg from a ring predicted at 4.66 kg.

*Mine:* pull falls off steeply with distance, so a design that leans
on a magnet working through wood should be tried at the real
thickness before anything is glued; and 1/8 in steel posts or steel
springs near a magnet become part of the circuit, so brass or wood
posts are safer.

## What I would try first

*Mine, none agreed with the owner.*

- **Gate A:** the plank's free end and the magnet-held pin above, or
  a plain wooden tongue glued under the plank's tip that reaches down
  through the subfloor window into a notch in the carrier. The tongue
  is the fewest parts; the magnet version lets the plank be anywhere.
- **Gate B:** notched discs. Under the floor each post carries a disc
  with one notch. The sliding top has a bar that meets both discs'
  rims and passes only when both notches face it. The second tile's
  disc rides on its carrier, so its notch lines up only with that
  tile home. The wooden lobes then carry no load: `mesh.py` found
  0.1 mm to spare on the way in, and sawn lobes will not hold a lock.
- **Gate C:** a sliding dovetail key or a plain pin from the top into
  the drawer's back, drawn clear as the top slides.
- **No gravity and nothing loose.** The box sits flat while it is
  worked, and a lock that a knock opens is a lock a customer opens by
  dropping the parcel.
- **A click at the nearly-meshed pose**, by magnet or sprung ball,
  since that pose is the clue.

To learn the most for the least: one veneer plank glued over a slot
in scrap (the spring's feel, and how many presses it takes before it
tires); one magnet pin under it; two discs on dowels with a bar.

## Springs or magnets (2026-12-09)

Asked for after `bolt.py`: "Do some research on springs vs rare earth
magnets and propose a design. Likewise do the plank latch and the
drawer while you are at it." The same warning holds: search
summaries, not pages. The force figures are computed in `propose.py`
and are *mine*.

What the searches gave:

- A coil spring's force rises in a straight line with travel; a pair
  of magnets' does not, and is strong only close up. K&J Magnetics
  tried repelling rings as a spring and found them much weaker than
  the coil over most of the travel; more magnets raised the force but
  shortened the useful travel. Their conclusion: a coil spring for
  long, even travel.
- Repelling magnets push sideways as well and need a guide. *Mine*,
  from Earnshaw's theorem; the searches only brushed it.
- Neodymium is quoted as losing about 1 % of its strength in ten
  years, a figure a physics forum doubts has a maker behind it. Heat
  is what harms it: hot glue is warned against for that reason.
- Stock extension springs come wound with tension in them. A 302
  stainless one 0.094 in across of 0.012 in wire is listed at 1 lb/in
  with 0.08 lb wound in. Stainless is the one for a box that may sit
  somewhere damp; no fatigue figures were found for springs this
  small. Nothing was found on rubber bands ageing. *Mine:* natural
  rubber perishes in a few years, and I would not put it in a box
  meant to be kept.
- Gluing magnets: nickel plating gives glue little grip, so scuff
  the face and clean it; a hole 0.1 to 0.15 mm over for a press fit,
  0.2 to 0.3 mm for glue; epoxy for a bond meant to last, with the
  whole face wetted, not the rim. A loose magnet is a hazard to a
  child, which is one supplier's reason for epoxy over thin glue.
- Makers: one maker of close-fitting boxes says they work to
  thousandths of an inch and suffer in extremes of humidity; another
  favours plywood for staying flat. A maker's blog is rude about
  "cheap neodymium magnets glued into shallow bored holes" in shop
  puzzles. Spring latches "tend to be bulky" and need room hidden
  for them. Nothing was found comparing how often each fails.

What the numbers say (`propose.py`, N42, newtons; catalogue figures
run about a quarter under these up close):

| gap, mm | 0.5 | 1 | 2 | 3 | 5 | 8 |
|---|---|---|---|---|---|---|
| 1/8 x 1/4 in on steel | 1.75 | 0.82 | 0.25 | 0.11 | 0.03 | 0.01 |
| 1/8 x 1/4 in on its like | 2.77 | 1.75 | 0.82 | 0.44 | 0.16 | 0.05 |
| 1/4 x 1/8 in on steel | 6.27 | 3.60 | 1.42 | 0.65 | 0.18 | 0.05 |
| 1/4 x 1/8 in on its like | 8.75 | 6.27 | 3.60 | 2.22 | 0.95 | 0.33 |

So the rule, *mine*: **a magnet for a hold at the end of a short
travel, a spring for a push over a long one.** Within 2 mm a small
magnet is a firm catch that lets go as it parts, cannot tire, and
needs no room to work in. Past 3 mm it has all but gone, and a spring
is the only one of the two still pushing.

## The proposal

*Mine. Nothing made or tested.* For the two-lock box of `bolt.py`.
The drawing is `out/proposal.png`.

**The tiles: magnets, and steel axles.** Agreed by the owner,
2026-12-09: "I'm good with magnets". Each tile travels 1.6 mm, a
hold at the end of a short travel.

- The axles are 3/16 in steel dowel pins, epoxied into the tiles and
  the D discs. That also answers the worry about a fragile axle.
- A 1/8 x 1/4 in magnet lies in the floor at the home end of each
  slot, on the line between the axles, 0.5 mm of wood from the axle.
  The floor is 1/8 in thick, so the magnet is the floor's whole
  thickness, covered above by a field tile. The two magnets end
  7 mm apart.
- It draws the axle with about 0.9 N at home and 0.1 N at the far
  end of the slot. So the tiles hold firmly meshed, which is what
  lines the discs up with the rail; they break away with a small
  snap; and they are nearly free while held apart and turned, which
  is when two fingers are busy. A spring between the axles does the
  opposite: 0.9 N at home rising to 1.4 N apart.
- Steel has no poles, so there is no polarity to get wrong, and the
  axle may turn as it likes.
- Against: 0.1 N may not pull a tile home past a tight lobe; then
  the fingers do it, and the magnet takes over in the last
  millimetre. The half for steel-rod-against-plate is a guess. A
  solver with a compass finds two magnets under the tiles, which
  tells them nothing they can use. If it proves too weak: a like
  magnet set across a wooden axle is three times stronger at the far
  end but must not turn, so it needs a block riding the slot.

**The plank: wood alone.** Its end must go down 1.9 mm, be slid 5 mm
and come back up by itself.

- The plank is its own spring, as the owner first had it. Bending
  1/16 in veneer 1.9 mm at the end safely needs it free for at least
  39 mm; at 45 mm the stress is 22 N/mm2, against some 90 to break
  it, and the press is about 2.5 N, a quarter of a kilogram.
- So the tab goes at the plank's far end, 45 mm from where it is
  pressed, and the subfloor has a window under the length between.
  The tab is glued under the plank, in the subfloor's layer, and is
  wider than the plank, so it runs under the neighbouring planks:
  that holds the plank down and stops its end rising above flush.
- The foot under the tab stands against a keeper block on the box,
  2.6 mm of it. Slid, it is clear.
- The latch is the butt joint. Flush, end against end, the plank
  cannot slide; the far end butts its other neighbour, so it cannot
  go back either. No magnet, no spring, no catch to make.
- No return. Slid, the plank's end is trapped under its neighbour
  and stays there, both hands free for the top; the owner's first
  proposal had "the plank remains depressed". To reset, it is slid
  back and comes up.
- Against: wood held bent creeps. Left open for months the plank
  would take a set and sit low. If the scrap test shows that, the
  cure is a pair of 1/8 in magnets set to repel, one under the
  plank's tip and one below it, travel 1.9 mm: the short travel a
  magnet is good at.

*Superseded 2026-12-10 by the owner: no spring, the drawer is pushed
through from its other end, and the top slides on the diagonal, so
the drawer need not change side. See `deck.py`.*

**The drawer: a tongue in an L-shaped groove, and a spring.** The
drawer travels 34 mm and its front is two side planks with nothing to
take hold of, so it must be pushed out far enough to grip.

- The lock is the owner's own crossed slots once more. A wooden
  tongue, 6 x 5 mm, is glued under the top and reaches down into a
  groove in the top edge of the drawer. The groove is an L: a short
  leg along the top's slide and a long leg along the drawer's.
  With the top home the tongue is in the short leg and the drawer
  cannot move. Slide the top 6 mm and the tongue is at the corner.
  While the drawer is out, the tongue is in the long leg, so the top
  cannot be slid back and the plank cannot be relocked; the long
  leg's end keeps the drawer from coming right out.
- For that the drawer has to leave by a side square to the top's
  slide. The movie and the animations have it leaving along the
  slide, where a tongue fixed to the top cannot hold it. This is
  the one thing in the proposal that changes what has been drawn.
- A compression spring behind the drawer, about 0.1 N/mm, pressed
  12 mm when shut: 1.2 N, pushing the drawer 10 mm out when the
  tongue reaches the corner. It adds about 0.4 N of rubbing to the
  top's slide. A pair of 1/4 in magnets set to repel would give 6 N
  shut and 0.14 N at 10 mm: five times the rubbing and no push left
  where it is needed. A long push is a spring's job.
- To shut: push the drawer in against the spring and slide the top
  back.

**Optional, for feel:** one small magnet under the top's frame and
two steel pins in the box, 6 mm apart, so the top clicks at home and
at open.

**To buy for a first one:** two 3/16 in steel dowel pins, two 1/8 x
1/4 in magnets, one small stainless compression spring, epoxy.

**To test on scrap before any of it is built in:** a veneer strip
45 mm free over a slot (how hard, how far, and does it stay bent
after a night held down); a steel pin in a 1.75 mm slot with the
magnet beside it (does it come home); a tongue in an L groove with
the spring behind (does the top still slide easily).

## Not found

- How himitsu-bako panels and *kannuki* keys are actually cut.
- Anything on the well-known makers' methods (the Karakuri Creation
  Group, Kagen Sound, Stickman).
- Pull figures for small disc magnets through wood.
- Clearances for wood movement in sliding parts. *Mine:* solid wood
  moves across its grain with the seasons and hardly at all along
  it, so sliding fits across the grain want more room than fits
  along it; the three-layer veneer and a two-layer floor are far
  steadier than solid stock.
- How long a thin wood spring lasts.

## Sources

Search summaries only; the pages were not read.

- [Popular Woodworking: It's a Secret (secret drawers)](https://www.popularwoodworking.com/techniques/its_a_secret_drawers/)
- [Popular Woodworking: CNC Spring Joint Box](https://www.popularwoodworking.com/projects/cnc-spring-joint-box/)
- [Popular Woodworking: Spring-Joint Box](https://www.popularwoodworking.com/projects/spring-joint-box/)
- [Sawmill Creek: secret compartment locking mechanisms](https://sawmillcreek.org/threads/secret-compartments-locking-mechanisms-questions.121661/)
- [US patent 5,411,261: puzzle box with a gravity pin](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5411261)
- [Instructables: Centrifugal Equation Box](https://www.instructables.com/How-to-Make-the-Centrifugal-Equation-Box-That-We-M/)
- [Instructables: dice box with a secret puzzle lock](https://www.instructables.com/DnD-Puzzle-Box-the-Ultimate-Dice-Vault)
- [Instructables: wooden keepsake box with a magnetic combination](https://www.instructables.com/Wooden-Keep-Sake-Box-With-4-Digit-Magnetic-Combina)
- [Instructables: Secret Compartment Box (wooden springs)](https://www.instructables.com/Secret-Compartment-Box/)
- [Instructables: Magnetic Lock Box](https://www.instructables.com/Magnetic-Lock-Box/)
- [Family Handyman: add a hidden lock](https://www.pressreader.com/usa/the-family-handyman/20190101/282454234977615)
- [KJ Magnetics: DIY magnetic lock](https://www.kjmagnetics.com/blog/diy-magnetic-lock)
- [Glowforge forum: a box with a magnetic key](https://community.glowforge.com/t/need-ideas-designing-a-box-with-a-magnetic-key/70738)
- [Brain Voyage: puzzle box mechanisms](https://brainvoyage.blog/puzzle-box-mechanisms)
- [Tea-sip: how to build a puzzle box](https://tea-sip.com/how-to-build-a-puzzle-box-a-first-timers-guide-to-crafting-your-own-mechanical-secret/)
- [ToolsRadar: designing a hidden compartment](https://toolsradar.com/adding-intrigue-designing-a-hidden-compartment-in-woodwork/)
- [Creative Crafthouse: sequential discovery puzzles](https://www.creativecrafthouse.com/blogs/puzzles-games-blog/sequential-discovery-puzzles-guide)
- [Wikipedia: Puzzle box](https://en.wikipedia.org/wiki/Puzzle_box)
- [arXiv 2012.06152: a gripper paper with measured against predicted magnet pull](https://arxiv.org/pdf/2012.06152)

Added 2026-12-09, for springs or magnets:

- [K&J Magnetics: magnetic springs](https://kjmagnetics.com/blog/magnetic-springs)
- [K&J Magnetics: D22, a 1/8 x 1/8 in disc (0.68 lb on steel)](https://www.kjmagnetics.com/proddetail.asp?prod=D22)
- [K&J Magnetics: why do magnets lose strength](https://kjmagnetics.com/blog/why-do-magnets-lose-strength)
- [K&J Magnetics: how to glue neodymium magnets](https://www.kjmagnetics.com/blog/sticky-business-how-to-glue-neodymium-magnets)
- [Physics Forums: how long does a magnet's repulsion last](https://www.physicsforums.com/threads/magnet-repulsive-force-how-long-does-it-last.1001629/post-6492949)
- [McMaster-Carr: stainless steel extension springs](https://www.mcmaster.com/products/stainless-steel-extension-springs/)
- [Zoro: a 302 stainless extension spring, 0.094 in of 0.012 in wire](https://www.zoro.com/spec-extension-spring-302-ss-pk5-h01200141120s/i/G012478733/)
- [Fine Woodworking forum: attaching magnets to wood](https://finewoodworking.com/forum/attaching-magnets-to-wood)
- [Sawmill Creek: which type of glue](https://sawmillcreek.org/threads/which-type-of-glue.303033/)
- [Cubic Dissection: puzzle boxes and humidity](https://cubicdissection.com/blogs/news/customer-service-puzzle-boxes-and-humidity)
- [Glowforge forum: looking for spring latch designs](https://community.glowforge.com/t/looking-for-spring-latch-designs/22895)
