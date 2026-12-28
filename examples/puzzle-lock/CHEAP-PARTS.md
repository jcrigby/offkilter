# What cheap catalogue parts allow

A survey, made 2026-12-28, of what the worm mechanisms in this
directory could be built from if the round parts are bought (AliExpress,
Alibaba, eBay, the 3D-printer trade) and only flat parts are made. It
follows two remarks of the owner's: that brass from a machine shop
wants a realistic estimate, and that the usual arrangement puts a
pinion between the worm's wheel and the rack.

Prices are what a web search showed on the day, in US dollars unless
marked, and are a guide to the order of magnitude, not a quote. Nothing
here has been bought or tried. Section 7 lists what has to be tried
before any of it is relied on.

## 1. The short answer

- Every mechanism in the paper can be built from stock parts plus
  **flat plates**. The custom work moves from worms and racks with
  leaning teeth (hard to make, hard to quote) to plates with holes and
  racks with missing teeth (laser, wire or a router; easy to quote).
- There are two cheap sources of the axiom, "worms move racks, racks
  move nothing": a **module 0.5 worm and wheel** at 3 to 15 dollars a
  set, and an ordinary **screw and nut**, which is the same thing and
  costs cents.
- The owner's pinion is right, and with stock parts it is free: the
  worm's wheel can itself be the pinion. A rack on the far side of the
  wheel then moves one worm lead a turn, exactly as a rack in the
  worm's own thread would, so Lemma 1 survives.
- Stock parts add three things the algebra does not have yet: a
  **one-way clutch** for 50 cents (open problem 5, ratchets), a
  **differential** (an adder), and a **timing belt** (a rack of any
  length that goes round corners).

## 2. Two sources of the axiom

### A worm and its wheel, module 0.5

| part | seen at | note |
|---|---|---|
| brass wheel and worm set, 0.5M, 1:20 to 1:60 | $6.85 a set (AliExpress), $12 to $15 (Walmart, eBay), £17.81 (Rapid, UK) | bores of 3, 4, 5 and 6 mm are common; 2 mm exists |
| two loose brass 0.5M worm wheels, 2.0 or 2.3 mm hole | $5.66 for two (AliExpress) | |
| loose 0.5M brass gear, 15 to 60 teeth | $3.07 each (AliExpress) | |
| the same from a catalogue house (KHK) | $14.69 for a 20-tooth spur gear | what "not cheap" costs, with a data sheet |

A single-start worm of module 0.5 has a lead of π × 0.5 = 1.57 mm. The
common 6 mm worm has a pitch diameter of about 5 mm, so its lead angle
is atan(1.57 / (π × 5)) = 5.7°, and it holds while the friction
coefficient is over 0.10. Dry steel on brass is 0.15 to 0.2 and holds.
Oiled, it is 0.05 to 0.1 and may not. **A stock worm is self-locking
dry and doubtful oiled**, which is the paper's "steep worms betray" at
a smaller angle. The printed worm here is 7.1° against PETG's 11°, the
same margin.

### A screw and a nut

A nut that cannot turn is a rack, and the screw is its worm. This is
the cheapest self-locking pair there is.

| screw | lead | lead angle | holds? |
|---|---|---|---|
| M3 | 0.5 mm | 3.4° | always |
| M4 | 0.7 mm | 3.6° | always |
| M8 × 1.25 | 1.25 mm | 3.2° | always |
| T8, one start ("T8x2") | 2 mm | 5.2° | dry yes, oiled doubtful |
| T8, four starts ("T8x8") | 8 mm | 20° | never: it backdrives |

(Lead angles are worked out here from the pitch diameters; the rule,
friction coefficient over the tangent of the lead angle, is the
textbook one.) T8 screws with brass nuts are 3D-printer parts: $7.45
upward for a cut length with a nut, two 280 mm T8x8 with nuts for
$14.59. Listings confuse pitch with lead, and most "T8" is the
four-start kind, so read the lead.

Three things a screw gives that a worm does not:

- **A bare zone for nothing.** A partly threaded bolt is a worm with
  teeth for part of its length. A nut that runs off the thread onto the
  plain shank is a rack that has left its worm. Coming back on needs a
  light spring and the right angle, which is the paper's "coming into
  teeth".
- **The steep worm for $7.** A T8x8 backdrives and a T8x2 does not, on
  the same nut pattern. One of each shows section 11's third warning on
  a table.
- **No ratio problem.** A plunger wants the bolt to move far for a
  short push, and a worm and wheel divide by the wheel's teeth. A screw
  moves its nut a lead a turn, and leads from 0.5 to 8 mm are stock.

Against it: a screw's rack surrounds it, so "one worm, racks on three
sides" (the shared worm S, the pitch congruence) needs half nuts,
which are not stock in these sizes.

## 3. The pinion

The usual train is worm, wheel, a pinion on the wheel's shaft, rack.
What it does to the paper:

| | direct worm on rack (as drawn here) | worm, wheel, rack |
|---|---|---|
| Axiom, Theorems 1, 2, 3, 7, 8, 9 | hold | hold: the worm still cannot be driven |
| Lemma 1, one rate for every rack on a worm | forced | forced **if the wheel is the pinion** (it is an idler: the rack moves one worm lead a turn whatever the wheel's size); a design choice if a separate pinion is used |
| a second rack on the same wheel | same direction | **opposite direction**: the far side of a wheel goes the other way. This is section 3's reverser, now unavoidable |
| Theorem 5, the pitch congruence | read by the worm's thread | read by the wheel's teeth, with the same arithmetic and the rack's own pitch |
| toothed and bare zones | on the rack | on the rack, unchanged: a rack with teeth missing |
| contact | a line, which wears | a throated wheel wraps the worm; a straight rack on a spur pinion is the ordinary case |
| backlash | one mesh | two meshes: the inchworm of Theorem 6 gets easier |

One caution. A true worm wheel has teeth that lean by the lead angle
(5.7° here) and a straight spur rack will not seat on it properly.
Many cheap sets are said to use plain spur gears as wheels, which a
rack does fit. Which a given listing sends is not knowable from the
listing. If the wheel leans, put a spur pinion of the same module on
its shaft.

## 4. The rest of the catalogue

| the paper's part | stock part | seen at |
|---|---|---|
| rack | brass rack, 0.5M, 250 mm | $24.99 (US); AliExpress has them but the search could not read a price |
| a long rack, or one that turns a corner | GT2 timing belt on a toothed pulley: the belt is the rack | 3D-printer stock, a few dollars a metre |
| plunger's spur train | loose 0.5M brass gears | $3.07 each |
| turning a corner to put a knob where a hand is | 0.5M brass bevel gears | €15 to €29 each from a European house; plastic ones £5 |
| switch (push-push) | cabinet touch latch | $1.95 each by the hundred; $7.52 singly |
| interlock (a pin that a rack blocks) | ball spring plunger, M4 or M5 | $3.89 to $8 each from Western houses |
| ratchet (open problem 5) | one-way needle clutch HF0306 (3 mm shaft), HF0406 (4 mm) | ten HF0406 for $4.72; INA's own is $25 to $34 each |
| bearings | MR63ZZ, 3 × 6 × 2.5 | ten for $8.17 |
| a made self-locking module | the gearbox of a small worm gear motor, with the motor taken off | a few dollars; a housing, a steel worm and a wheel already aligned |
| shafts, collars, standoffs | 2, 3, 4 mm ground rod, grub-screw collars, brass standoffs | hardware prices |

The belt, the motor gearbox and the shafts were not searched for: those
rows are general knowledge of the 3D-printer and model trades, with no
price read on the day.

Three stock parts that are new to the algebra:

1. **The one-way clutch.** It turns one way and holds the other. With
   one on a worm's shaft Theorem 3 fails on purpose: a move that
   cannot be taken back. This is open problem 5 for fifty cents.
2. **The differential** (a model car's, or three bevel gears). Its
   output moves by the sum of two inputs. Behind two worms it turns
   "it takes two" into "either will do, for half as far": an adder,
   where a shared rack is an equaliser.
3. **The belt.** A closed belt over two pulleys ties two worms to one
   knob. That makes two hands into one, which is a cheat or a feature
   by taste, and it is how to make the *mirrored* plunger lock work
   with two worms of one hand: cross the belt.

## 5. Custom parts, and where to get them

- **Flat parts** carry everything particular to a design: side plates
  with bearing holes, racks with toothed and bare zones, the bolt.
  These are 2D profiles in sheet brass, which is the cheapest kind of
  custom metal: laser, wire or photo-etch, quoted from a DXF, which the
  kernel writes.
- **One to ten machined pieces**: an online shop that quotes from a
  STEP file (PCBWay and its like). The kernel's STEP of a flat-sided
  part is clean. Its worms and gears come out as about 1,800 flat
  facets and should not be sent; they are bought.
- **Alibaba itself** is for hundreds. Custom brass worm wheels were
  listed at $0.40 to $1.00 each with a minimum of 500, a worm gear at
  $4.50 with a minimum of 400. Listings that say "minimum 1 piece,
  $0.20 to $4" are general turned-part shops asking to be sent a
  drawing; the price is not for a gear. One seller's own guide says
  setup, not cutting, is the cost of a small batch, and to expect
  quotes to differ two or three times between shops.

## 6. What could be built, and roughly for what

| mechanism | from | parts, roughly |
|---|---|---|
| It Takes Two, screw edition | two M4 screws through two nuts in one bar, a knob on each | under $5 |
| the steep-worm warning | a T8x2 and a T8x8 side by side, each with a nut in a slide | $15 to $25 |
| It Takes Two in brass | two 0.5M worm sets, one 0.5M rack toothed both edges (or two back to back), six bearings, two plates | $40 to $70 and the plates |
| the two plungers | the same, and two more racks and four spur gears for the plungers | $60 to $100 and the plates |
| the mango's works | two worm sets, a rack, three touch latches, two ball plungers | $50 to $80, and the mango |
| no regrets, with regrets | any of these and a one-way clutch on one shaft | add $1 |
| the handover (four worms, zones) | four worm sets and one rack plate cut with teeth in stretches | $40 to $70 and the plate |

The totals are sums of the prices above and are no better than they
are.

## 7. What must be tried, cheaply, before designing round any of it

1. **Does the stock worm hold?** Push the wheel by hand, dry and then
   oiled. If oiled brass slips, the design runs dry or uses screws.
2. **Is the wheel a spur gear or a true worm wheel?** Lay a rack on it.
3. **How much backlash, worm to wheel to rack?** It sets the price of
   the inchworm, and whether a plunger pressed alone feels dead or
   mushy.
4. **Do the bores fit the shafts?** Cheap gears are a push fit or a
   loose fit on nominal 2, 3 and 4 mm rod, seller by seller.
5. **Does a nut come back onto a thread reliably** with a spring
   behind it, for the bare-zone trick?
6. **Does a touch latch's travel and force suit a finger-sized knob?**

A first order that answers all six: two 0.5M worm sets of 1:20 with
3 mm bores, a 0.5M brass rack and two loose 0.5M gears, a T8x2 and a
T8x8 with nuts, ten HF0306 clutches, a few mini touch latches, ten
MR63ZZ bearings and a length of 3 mm rod. About $50.

## Sources

Prices and listings, read 2026-12-28:

- AliExpress, 0.5M brass worm and wheel sets and loose gears:
  <https://www.aliexpress.us/item/2255800299678278.html>,
  <https://www.aliexpress.us/item/3256802440236215.html>,
  <https://www.aliexpress.com/w/wholesale-worm-gear-2mm.html>
- Rapid, brass gear and steel worm set 1:20:
  <https://www.rapidonline.com/rapid-brass-gear-and-steel-worm-drive-set-1-20-3mm-bores-50-4681>
- eBay, 0.5M worm sets: <https://www.ebay.com/itm/145788472502>
- KHK spur gear at Zoro:
  <https://www.zoro.com/khk-usa-brass-spur-gears-bss05-20/i/G104841506>
- Brass rack, module 0.5:
  <https://usarollerchain.com/module-05-brass-gear-rack-p/26160100-rack.htm>
- T8 lead screws: <https://zyltech.com/8mm-t8x8-lead-screw-trapezoidal-acme-w-regular-brass-nut-custom-cut-length-up-to-2000mm>,
  <https://www.walmart.com/ip/14224571723>
- Self-locking of screws: <https://en.wikipedia.org/wiki/Leadscrew>,
  <https://mechanicsmap.psu.edu/websites/7_friction/7-4_screws/screws.html>
- One-way clutches: <https://www.ebay.com/itm/141290125005>,
  <https://uk.rs-online.com/web/p/sprag-clutch-bearings/1741068>,
  <https://www.motion.com/products/sku/00137142>
- Touch latches:
  <https://www.dkhardware.com/pro-value-series-c907bk-push-latch-black-single-round-pack-of-100-product-8224255.html>,
  <https://www.walmart.com/ip/17467967296>
- Ball plungers: <https://www.zoro.com/jw-winco-gn6153-m5-k-ball-plunger-6153-m5-k/i/G4678898/>
- Bevel gears: <https://eshop.ameco.cz/products/en/eur/1619/273/g1078/35025300/>
- Bearings: <https://www.ebay.de/itm/388471343515>
- Alibaba and Made-in-China custom worm gears:
  <https://www.alibaba.com/product-detail/Custom-Brass-Worm-Gear-And-Worm_1600203301046.html>,
  <https://alibaba.com/showroom/custom-worm-gear.html>,
  <https://seller.alibaba.com/blogs/2026/southeast-asia/brass-instruments/cnc-machining-precision-guide-alibaba-b2b>
- PCBWay, what its quote takes:
  <https://www.pcbway.com/rapid-prototyping/CNC-machining/>
