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
