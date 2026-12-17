# Worm Algebra

*On mechanisms that push and will not be pushed, with eight theorems,
one figure, one mango, no applications, an appendix in which a
machine agrees, and, at last, notation.*

## Abstract

A worm gear turns a rack. A rack does not turn a worm. From this one
rudeness we derive a small algebra, prove that it takes all of them,
show that jams are a matter of arithmetic and not of temperament, and
establish that a sufficiently patient person with one hand defeats
every theorem in the paper. We then let the knobs be pushed as well
as turned, and find that this changes who is a hand but not whether
anything can be taken back. Nothing described here has been built.
Everything in it that is mathematics has been proved in Lean
(Appendix A), in a notation (§0) that no keyboard can type.

## 0. Notation

Earlier versions of this paper had no notation, and a reader rightly
called this a glaring hole. A field without symbols is a hobby. We
supply them here, chosen, wherever there was a choice, by one rule:
no symbol may be typed without looking it up. Each is a real character, and the table gives its name
as Unicode records it.

| symbol | means | the character |
|---|---|---|
| ꩜ | a worm | U+AA5C CHAM PUNCTUATION SPIRAL. Kawi has one too, and a closing spiral to end it; a worm's thread does not end |
| ⧢ | a rack | U+29E2 SHUFFLE PRODUCT, which a rack resembles from above, teeth up |
| ꩜ ⋔ ⧢ | the worm has teeth of the rack in its thread | U+22D4 PITCHFORK: tines in a thread |
| ↻꩜ | how far the worm turns, as a length along the rack | U+21BB CLOCKWISE OPEN CIRCLE ARROW |
| ⇝⧢ | how far the rack slides | U+21DD RIGHTWARDS SQUIGGLE ARROW |
| ‖x‖ | how far x moves, worm or rack | U+2016 DOUBLE VERTICAL LINE |
| m ⫢ ⋔ | the motion m keeps the axiom | U+2AE2 VERTICAL BAR TRIPLE RIGHT TURNSTILE: one bar more than truth, two more than proof |
| ⸨x ⁓ y⸩ | x and y are in one group | U+2E28 and U+2E29 LEFT and RIGHT DOUBLE PARENTHESIS, round U+2053 SWUNG DASH |
| ☝, ✌ | one hand, two hands | U+261D WHITE UP POINTING INDEX, U+270C VICTORY HAND |
| λ | the lead | U+03BB GREEK SMALL LETTER LAMDA, which Unicode spells without the b |
| ϖ | the pitch | U+03D6 GREEK PI SYMBOL, called pomega by those who use it, who are few |
| ϐ | the backlash | U+03D0 GREEK BETA SYMBOL, a beta with slack in its loop |
| p ↝ q | q can be reached from p | U+219D RIGHTWARDS WAVE ARROW. By Theorem 3 its direction is decorative |
| ◉, ◎ | a switch in, a switch out | U+25C9 FISHEYE, U+25CE BULLSEYE |
| s ⏼ k | the switches s, after pushing k | U+23FC POWER ON-OFF SYMBOL, which the standard IEC 60417 calls push-push |
| ⚿k | the interlock on k | U+26BF SQUARED KEY |
| 🥭, 🥭′ | the mango, the second mango | U+1F96D MANGO, U+2032 PRIME |
| ∎ | the end of a proof | U+220E END OF PROOF, the one character here in common use |

A design that needs three hands has no character of its own and is
written ☝✌. The Lean of Appendix A uses the same symbols
(`Notation.lean`), and every theorem is proved again in them, so that a
symbol which does not mean what this table says fails to check.

## 1. The axiom

A worm is a screw. A rack is a bar with teeth that sit in the screw's
thread. Turn the worm and the rack slides: one *lead* λ per turn.
Push the rack and nothing happens, because the thread is too flat to
slide on. (For plastic on plastic, "too flat" is a lead angle under
about 11°. Ours is 7.1°.)

> **Axiom.** Worms move racks. Racks move nothing.
>
> ꩜ ⋔ ⧢ ⟹ ⇝⧢ = ↻꩜. Hence ↻꩜ = 0 ⟹ ⇝⧢ = 0, and nothing the other way.

Everything below is this sentence with more worms.

## 2. The objects

- A **rack** slides along a line from 0 (shut) to its travel (open).
  Seen from its end it may be a cross, with a face for each arm. A
  face has **toothed zones** and bare ones.
- A **worm** sits at a fixed place and touches one face of one or
  more racks.
- A worm is **engaged** with a rack when a toothed zone is in its
  thread. Otherwise it is **idle** with respect to that rack.

A worm engaged with nothing spins freely and accomplishes nothing. We
will meet it again in section 8, where it turns informer.

## 3. A worm is not a gearbox

> **Lemma 1 (the lead cancels).** Every rack in one worm's thread
> moves the same way at the same rate.
>
> ꩜ ⋔ ⧢₁, ꩜ ⋔ ⧢₂ ⟹ ⇝⧢₁ = ⇝⧢₂.

*Proof.* The thread advances λ per turn on every side of the worm at
once. ∎

So a worm cannot make one rack go twice as fast as another, or the
other way. Anyone wanting two racks on one worm to disagree must
smuggle in a reversing part, such as a pinion between them. We call
this a **reverser** and regard it with suspicion.

## 4. It takes all

Draw a dot for each rack and each worm, and a line for each
engagement. The connected pieces of this drawing are **groups**.

> **Theorem 1 (It Takes All).** A group moves only if every worm in
> it turns, all at matching rates. No worm may abstain.
>
> ⸨x ⁓ ꩜⸩ ⟹ ↻꩜ = ‖x‖. In particular ↻꩜ = 0 ⟹ ‖x‖ = 0 for every x in ⸨꩜⸩.

*Proof.* Each engagement says "this rack moves exactly as this worm
turns". Follow the lines: a still worm stills its racks, which still
their other worms, and so on through the group. ∎

The number of worms in a group is therefore the number of **hands**
it needs. The complete taxonomy of groups:

| group | what it does | hands |
|---|---|---|
| one worm, no rack | spins, pointlessly | 1 |
| one rack, no worm | falls out; a design fault | 0 |
| racks and worms | moves as one, or not at all | one per worm |
| any group whose reversers disagree round a loop | nothing, ever | no number suffices |

The last row is the classical theory of balanced signed graphs
(Harary, 1953), which was developed for social psychology and has
waited seventy years for worms.

> **Theorem 2 (Rigid Company).** While two racks are in the same
> group, the difference of their positions does not change.
>
> ⸨⧢₁ ⁓ ⧢₂⸩ ⟹ (x₁ + ⇝⧢₁) − (x₂ + ⇝⧢₂) = x₁ − x₂.

*Proof.* Lemma 1, applied along the lines joining them. ∎

## 5. No regrets

> **Theorem 3 (No Regrets).** Every move can be undone by the same
> hands turning the other way. A design that opens from the start
> opens from anywhere a solver can get to.
>
> p ↝ q ⟹ q ↝ p.

*Proof.* The constraints do not know which way time is going. ∎

This distinguishes worm puzzles from life. We checked it on every
move from every position the search reaches, in all seven worked
designs of `zones.py`. The first check failed, and the fault was in
the program. So did the second, more instructively: the search ends a
move only where something changes, so the way back from a move may
run straight past the place the move began. It still goes through
it, and that is what undoing means.

## 6. Bookkeeping

Let k(x) be the number of worms engaged with a single rack at
position x.

> **Theorem 4 (The Area Rule).** Opening a single rack of travel T
> costs (1/λ) ∫₀ᵀ k(x) dx turns of knob in total, however they are
> shared out.
>
> Σ↻ = (1/λ) ∫₀ᵀ k(x) dx, where k(x) = #{꩜ : ꩜ ⋔ ⧢ at x}.

*Proof.* Each engaged worm turns once per lead of travel. Add them
up. ∎

"It Takes Two" has k = 2 over 16 mm: 5.1 turns. The four-knob
handover of section 9 costs 28.6. The Area Rule is the only result in
this paper that could be put on an invoice.

## 7. Jams are arithmetic

A thread is one helix. Its turns are a **pitch** ϖ apart (the lead,
divided by the number of threads). Every rack in a worm takes its
teeth from the same helix.

> **Theorem 5 (The Pitch Congruence).** Two racks can be engaged with
> the same worm only if their positions differ by a whole number of
> pitches, plus a constant, to within the backlash.
>
> ⧢₁ ⋔ ꩜ ⋔ ⧢₂ ⟹ x₁ − x₂ ≡ c (mod ϖ), give or take 2ϐ.

*Proof.* The teeth of both must sit in the spaces of one thread, and
the spaces repeat every ϖ. ∎

We asked the CAD kernel. A worm stands still with one rack in it; a
second rack, on any side, is slid along by some amount; how much
solid do the second rack and the worm then share?

| second rack moved by | shares with the worm |
|---|---|
| nothing | nothing |
| 0.15 mm (inside the 0.4 mm backlash) | nothing |
| 0.35 mm (outside it) | 10 to 13 mm³ |
| a quarter pitch | 183 to 231 mm³ |
| half a pitch | 341 to 395 mm³ |
| one pitch, two pitches | nothing |
| three pitches less 0.15 mm | nothing |

The same on three sides of the worm, and for a two-thread worm, where
one pitch is half a lead and still fits (`phase.py`,
`out/phase.json`).

Consequences:

- A rack arriving at an **idle** worm always gets in: the worm is
  free, so somebody turns it until the teeth fit. This costs a hand
  for a moment and no theorem.
- A rack arriving at a **busy** worm gets in only at a **gate**: a
  position where the congruence holds. With our numbers the gates
  are 6.28 mm apart and at most 0.8 mm wide. Elsewhere, tooth meets
  thread end-on and everyone stops.
- By Lemma 1 a design without reversers cannot jam through
  disagreement about direction. It can only jam through disagreement
  about *where the teeth are*. Jams are arithmetic.

A rack's position modulo the pitch is thus a dial, and a busy worm is
a lock that reads it. We did not set out to invent the combination
lock.

## 8. The patient and the nosy

Real teeth have **backlash** ϐ: a rack tooth is thinner than its
space.

> **Theorem 6 (The Inchworm).** With backlash ϐ, one hand opens
> anything that many hands can. A stretch of travel d that needs k
> hands costs about k·d/ϐ single-knob moves.
>
> ϐ > 0 ⟹ ☝ suffices. ϐ = 0 ⟹ ☝ moves nothing.

*Proof.* Turn one worm until it stops: the rack has moved ϐ and
rests against the next worm. Turn that one. Repeat. ∎

"It Takes Two" falls in about 80 such moves. This is brute force, and
like brute force elsewhere it is always available, never elegant, and
priced by the Area Rule divided by ϐ.

A level above the patient is the nosy. An idle worm spins freely and
an engaged one does not, so a solver who tries every knob learns
which worms are engaged. They do not learn the groups. Finding those
takes pairs: turn one knob to its stop and see which other knob, when
turned, frees it.

## 9. An example, and the order of things

Two cross racks, five worms. Worm S sits between the racks and
touches both.

- Rack one: A always, S for its first 30 mm, C after that.
- Rack two: B always, D for its first 20 mm, S after that.

![the configuration space](out/configuration.svg)

Each point of the square is a position of both racks. In three of the
four cells the racks move separately, two hands each. In the shaded
cell both racks have teeth in S: by Theorem 1 the group is A, S and
B, three hands; by Theorem 2 it moves only along the diagonal; by
Theorem 5 it can be entered only at the gates.

The **hand number** of a design is the fewest hands that suffice,
taking the moves in the best order. Here it is ✌: take rack one all
the way out first (the blue line), after which S belongs to rack two
alone. A solver who starts with rack two meets the shaded cell and
needs a friend, and is then ☝✌.

## 10. Knobs that push

Let a knob sit on a **push-push spindle**, as in a ballpoint pen:
push it and it stays in, push it again and it springs out. In, it
drives its worm. Out, it spins and drives nothing. We call such a
knob a **switch**, and a switch with no worm behind it, which only
remembers, a **button**.

A worm whose knob is out is not idle. It still has teeth in its
thread; it is merely turned by nobody. By the axiom, it holds.

> **Theorem 7 (Nobody's Hand).** A group containing a worm whose
> switch is out does not move, however many hands are offered.
>
> ◎k, and k is the knob of a worm in ⸨꩜ ⁓ x⸩ ⟹ ‖x‖ = 0.

*Proof.* Theorem 1, with one worm that no hand can reach. ∎

A knob that has not been pushed is therefore not a hand. It is an
obstacle with a handle. A push is a move, costs one hand for a
moment, and costs no turns, so the Area Rule is undisturbed.

An **interlock** is a condition on a push: another switch in or out,
or a rack within some stretch of its travel, where it was in the way.
(Not to be confused with the gates of section 7, which are places. An
interlock is an opinion.) Interlocks turn a set of knobs into a
sequence.

The worked example is a mango. It is a smooth, asymmetric solid of
dark wood with a drawer hidden along a grain line, two dowels flush
with its skin, and a button nobody notices. The drawer is a rack in
two worms, one behind each dowel.

| design | the search's way in | hands |
|---|---|---|
| 🥭: button A unblocks dowel B, and B out unblocks dowel C | ⏼A, ⏼B, ⏼C, turn B and C | ✌ |
| 🥭′: C also wants A pushed back out | ⏼A, ⏼B, ⏼A, ⏼C, turn B and C | ✌ |
| a rack that, halfway out, frees the pin that is another worm's clutch | turn A halfway, ⏼P, turn B | ☝ |

The relocked mango has a hidden bit. The first mango teaches that the
button is to be pushed. The second requires that it be pushed again,
and says nothing. A push-push remembers only parity, so every switch
is a bit, and a set of switches is a second dial beside the pitch
dials of Theorem 5. We did not set out to invent the combination lock
twice.

One expects interlocks to bring regret. They do not.

> **Theorem 8 (No Regrets, Again).** Theorem 3 holds with switches
> and interlocks. Every push can be pushed back.
>
> s ⏼ k ⏼ k = s, and ⚿k cannot see ◉k or ◎k.

*Proof.* A push changes only its own switch, and no interlock reads
its own switch, so whatever allowed the push still holds afterwards
and allows the push back. Turns are undone as before. ∎

We expected this theorem to fail, and said so in a comment in the
program. The check of section 5 now includes pushes and finds
nothing wrong. A puzzle that is to forbid going back needs a part that
knows which way it is going, such as a ratchet. Worms do not know.
Push-push latches do not know. Only ratchets know, and they are
outside the algebra.

## 11. Open problems

1. **Stopping part-way.** Our search stops a group only where
   something changes. With several racks a solver may also stop
   early, to set a dial for a gate. Find the complete algorithm.
2. **Hardness.** Deciding whether a reversible sliding puzzle can be
   solved is often very hard (Hearn and Demaine, 2005). Is deciding
   whether a worm design opens?
3. **Combinations.** By Theorem 5, n racks give n dials read modulo
   the pitch. What is the longest combination a box of a given size
   can demand?
4. **Crowds.** Construct a design whose hand number exceeds the
   number of people who can stand around it.
5. **Ratchets.** Admit parts that turn one way only. Which designs
   then contain a position from which the start cannot be reached,
   and can the search say so before anyone has built one?
6. **Purpose.** Open.

## Appendix A. In Lean

At the end of 2026 a theorem is not a theorem until a machine has
agreed with it. We therefore said everything above again in Lean 4
(`lean/`, 767 lines of proof and 171 more saying it again in the
notation of §0, core Lean 4.37.0 and nothing else), and the
machine agreed. `lake build` takes two seconds. `Check.lean` asks
which axioms each result rests on. The answer is Lean's own three
(`propext`, `Classical.choice`, `Quot.sound`), and never `sorry`. The
paper's axiom is not among them: in Lean it is a definition, and a
definition cannot be wrong, only useless.

| the paper | in Lean | file |
|---|---|---|
| The axiom: worms move racks, racks move nothing | `Obeys`, `racks_move_nothing` | `Axiom.lean` |
| Lemma 1 (the lead cancels) | `lead_cancels` | `Axiom.lean` |
| Theorem 1 (It Takes All) | `it_takes_all`, `no_worm_may_abstain`, `it_takes_two` | `Axiom.lean` |
| Theorem 2 (Rigid Company) | `rigid_company` | `Axiom.lean` |
| Theorem 3 (No Regrets) | `no_regrets`, `Reach.symm`, `opens_from_anywhere` | `Regret.lean` |
| Theorem 4 (The Area Rule), and 32 mm of turning for It Takes Two | `area_rule` and an example | `Arithmetic.lean` |
| Theorem 5 (The Pitch Congruence) | `pitch_congruence`, `gates_without_backlash` | `Arithmetic.lean` |
| Theorem 6 (The Inchworm), and eighty moves | `inchworm`, `one_knob_stops`, `no_backlash_no_inchworm`, an example | `Arithmetic.lean` |
| Section 9: three hands in the shaded cell, along the diagonal; hand number 2 | `three_hands_in_the_shaded_cell`, `hand_number_two` | `TwoRacks.lean` |
| Theorem 7 (Nobody's Hand) | `nobodys_hand` | `Regret.lean` |
| Theorem 8 (No Regrets, Again) | `no_regrets_again` | `Regret.lean` |
| The mango opens, and only by A, then B, then C | `mango_opens`, `mango_order` | `Mango.lean` |
| The second mango opens, and the hidden bit | `second_mango_opens`, `hidden_bit` | `Mango.lean` |
| §0: every symbol, and every result again in symbols | `the_axiom`, `theorem_3`, `interlocks_are_blind`, `the_second_mango'` | `Notation.lean` |

The machine made us decide four things the prose had left alone.

1. **Lengths are whole numbers** of some small unit. Core Lean has no
   real numbers, and nothing here needs them. A turn of a knob is a
   length too, the length of rack it would move. To get turns, divide
   by the lead, which the machine is not asked to do.
2. **A step moves each rack by at most one unit**, and which teeth are
   in which thread during a step is read at each rack's lower end
   (`low`). This is the only modelling decision in the file, and it is
   symmetric, which is the whole proof of Theorem 3. The prose proof,
   "the constraints do not know which way time is going", turns out to
   be accurate. It is also four lines.
3. **Backlash is a tolerance.** For Theorem 6 a rack may sit anywhere
   within b of each worm. A one-hand move turns one worm, and the rack
   goes wherever the others let it. Without backlash the rack does not
   move at all (`no_backlash_no_inchworm`). This is Theorem 1 again,
   arrived at from the other side. Lean proves Theorem 6 for one rack
   in k worms, which is It Takes Two. That one hand opens *anything*
   many hands can, in designs of several racks, remains reasoned and
   not proved.
4. **An interlock may not read its own switch.** In section 10 this
   was a remark. In Lean it is a field of the design (`blind`), and
   both mangoes must prove it before they are admitted. Each does so
   in one line.

The mangoes are stronger in Lean than in the search. The search
found the shortest way in. The proofs say that no way in exists
without pushing A, then B, then C, in that order, however many other
pushes are mixed in (`mango_order`), and that in the second mango
nobody reaches the drawer without pushing the button at least twice
(`hidden_bit`). Each is proved by finding a fact that every move
preserves. The hidden bit's fact is that the button is in exactly
when it has been pushed an odd number of times, which is what a
push-push spindle has known since the ballpoint pen.

Not in Lean: the friction and lead angles of section 1, which are
physics; the kernel's table in section 7, which is an experiment;
the nosy solver; the row of the taxonomy for reversers that disagree
round a loop, which Harary proved in 1953 without a computer and
which we leave to him; and the search in `zones.py`, whose
completeness is open problem 1. The machine has checked that the
theorems follow from the definitions. Whether the definitions
describe a mango, it cannot say. That is open problem 6, and a
machine cannot help with it.

## Notes

- Code: `zones.py` (groups, hands, jams, switches and interlocks, the
  search, the check that every move can be undone), `phase.py` (the
  kernel experiment of section 7), both in this directory. The worms
  and racks are the kernel's `add_worm`. The push-push spindle is
  drawn in `../puzzle-cube`, with a heart cam to remember.
- Checked by the CAD kernel on solids: the axiom's geometry (a worm
  and its rack share nothing in step and collide otherwise), Lemma 1
  on three sides of a worm, and Theorem 5's table.
- Theorems 1 and 7 are what the search is built on. Checked by the
  search: Theorems 3 and 8 (142 moves from every position reached in
  seven designs, each taken back), the example of section 9 and the
  three of section 10.
- Proved in Lean (Appendix A): the axiom's consequences, Lemma 1,
  Theorems 1 to 8, section 9 and both mangoes. Reasoned and not checked
  by anything: Theorem 6 for several racks, the nosy solver and the
  width of the gates. Friction is
  from published ranges.
- Harary, F. "On the notion of balance of a signed graph." *Michigan
  Mathematical Journal* 2 (1953). Hearn, R. and Demaine, E.
  "PSPACE-completeness of sliding-block puzzles and other problems
  through the nondeterministic constraint logic model of
  computation." *Theoretical Computer Science* 343 (2005).
