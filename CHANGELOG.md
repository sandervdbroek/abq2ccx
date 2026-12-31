# Changelog

Corpus counts are on the CalculiX version current at the time; from October 2026 on, "solve"
counts only decks that solve their own problem: under their own loads, without reduced
physics.

From 1.6.0 on, each version opens with an overview in plain language (what now converts, what
gives more correct answers, what changed in using the converter), followed by the detailed
entries. The GitHub release notes use the same section. A version with many changes has a
"Changes by area" part between the two: one plain-language paragraph per change, grouped.

## Unreleased

### Overview

* **Beams with general sections and moved supports.** A beam given by its section properties
  (`*BEAM GENERAL SECTION`) or with an I profile got grossly wrong displacements, without a
  message, where a static step prescribed a displacement or rotation other than zero, such as a
  support that settles. The converter no longer writes such beams that way.
* **General beam sections in every kind of analysis.** Beams given by their section properties, or
  with an I or hexagonal profile, ran only in small linear models without shells, couplings or
  large deformation; elsewhere they had no section and CalculiX stopped. They now run there as
  a rectangular beam with a material chosen so that stretching, bending, twisting and mass are
  those of the section. The displacements are right, the stresses are not the section's. Open
  profiles such as I-beams run this way in plane models, and in space only with `--approximate`.
* **General-section beams with a support released in a later step** (`*BOUNDARY, OP=NEW`) stopped
  CalculiX. They run now.
* **Moments on general-section beams that do not run along an axis** were lost, without a message:
  the beam did not move. They act now.
* **Gravity on solids and point masses beside general-section beams** stopped CalculiX, and so did
  centrifugal loads. They run now.

### Details

* **Sections as one rectangle.** Where ccx's `U1` cannot carry a `*BEAM GENERAL SECTION` or an `I`,
  `HEX`, `TRAPEZOID` or `ARBITRARY` profile, or not with the right torsion, the beams now get
  `SECTION=RECT`, a = √(12 I22/A) by b = √(12 I11/A) about the principal axes, with an orthotropic
  elastic material on an `*ORIENTATION` along the beam: E A, E I11, E I22, G J and the mass as
  given. Static results are within 0.5 % of beam theory with one element per member too, and
  under `NLGEOM`, `*BUCKLE`, `*DYNAMIC`, with a coupling and heated equal to the same `RECT` given
  as a profile, on 2.23 and 2.24 (`validate_with_ccx.py beam_section_rectangle`,
  `beam_section_rectangle_coarse`). In 2-D models the transverse shear is Abaqus' too. In space it
  follows from J: the report bounds its effect on the deflections, reduced physics above 2 %
  (in words where the bound is over 50 %).
  Clamps and joints hold the warping of ccx's section, so flat sections twist less near them:
  bounded and flagged in the same way. Sections far too soft in shear (open
  thin-walled ones) are left out as before, or with `--approximate` get Abaqus' shear and too
  stiff a torsion. This replaces the `--approximate` rectangle of an elastic I-section, whose weak axis
  was up to 68 times too flexible. 2-node beams become `B32R` there, since one ccx `B31`
  between two ends that do not turn hardly bends (285 times too stiff), and beam ends that a force
  can pull along the beam get a knot beam (inside a beam only a nearly square section does; the
  others are flagged). Of two beams that meet within 20 degrees one rectangle is given by its
  other axis, or ccx would join them stiffly. Line loads `P1` / `P2` keep the deck's axes where the
  rectangle lies along turned principal axes; ccx's section forces do not, which the report says
  with the angle. A blank G in a 2-D general section is accepted.
  Yielding materials, sections off their node, heat transfer and explicit steps stay as before
  ([compatibility](docs/compatibility.md#section-rectangle)).
* **`U1` beams and prescribed displacements.** ccx takes the load of a linear static step with a
  nonzero `*BOUNDARY` from the elements' nodal forces, which are wrong on its user element `U1`:
  a cantilever's middle moved 36.9 for 0.3125 with its tip moved by 1, and a tip turned by 0.01
  moved by -986 for 5, silently, on 2.23 and 2.24. Such beams are no longer written as `U1` but as the
  rectangle above; the report names the step. This covers rotations, `FIXED`, values still in force from an earlier
  step, and motions that reach a beam node through a connector or a pre-tension cut. Motions `U1`
  has right (a rigid shift, a first node pulled along the axis, a `*BASE MOTION`) stay
  (`validate_with_ccx.py beam_u1_moved_support`).
* **`U1` beams and `*BOUNDARY, OP=NEW`.** Where a later step released a DOF, the converter put a
  knot beam on the `U1` nodes whose rotations were held, as on other beams; ccx stops on a `B31`
  beside `U1` ("first thickness in node 1 of element 1 is zero"). `U1` nodes have rotations of
  their own, which `OP=NEW` releases, and get no knot now
  (`validate_with_ccx.py beam_u1_released`).
* **`U1` beams and moments in general directions.** For a moment or a rotational condition on a
  beam node off the global axes the converter writes a `*TRANSFORM` along the section's axes; on a
  `U1` node ccx drops the moment there, silently (2.23 and 2.24), and where some rotations were
  free a knot beam stopped it. `U1` nodes have rotations of their own about any axis: their cards
  now stay as written (`validate_with_ccx.py beam_u1_moment`).
* **Body loads beside `U1` beams.** ccx stops on any `GRAV` or `CENTRIF` of a deck with `U1`
  elements, whichever elements it acts on ("no body forces for this type of element"). The
  converter now writes the shares of solids and point masses as nodal forces too, as it did
  those of the beams: exact, as such decks have no `NLGEOM`. So also `CENT`, which became
  `CENTRIF`. Where an element has no single density the beams are not written as `U1`, with the
  reason (`validate_with_ccx.py beam_u1_body_loads`).

## 1.9.0 (December 2026)

### Overview

For the first time the converter was checked against Abaqus itself: small reference decks were
run in Abaqus 2026 and, converted, in CalculiX 2.23 and 2.24. Where the two gave different
answers, the conversion was corrected, or the report or the documentation now says what
differs. Most changes of this release concern conversions that ran but gave another answer than
Abaqus, many of them without a message.

* **Joined couplings and rigid bodies pass moments.** Two couplings or rigid bodies whose
  reference nodes are joined by something that also ties their rotations (`*MPC` `BEAM` or
  `TIE`, a `BEAM` or `WELD` connector, a rigid body or another coupling) were often held
  together as if by a ball joint, mostly without a warning. They now turn together, as in
  Abaqus. Joints that leave the rotations free in Abaqus, such as `*MPC` `PIN`, still do.
  Couplings of large surfaces that share a reference node or have joined ones, on which CalculiX
  printed a warning without end or gave results several per cent off, are now solved exactly
  and fast.
* **Ties as Abaqus 2026 makes them.** How a tie joins two meshes that do not match, what happens
  to a tied surface that reaches beyond the other one, how a shell skin is tied to a solid, and
  which boundary conditions on tied or coupled nodes Abaqus ignores: all four were read from
  Abaqus runs and are converted that way. Kinds of elements that were not run follow the same
  rules by analogy, and the note on a tie says so. The converter now also decides ties of plane,
  axisymmetric and membrane elements itself, and ties to rigid bodies. Ties of quadratic
  elements, which it decided already, now use Abaqus' averaging too.
* **Springs, dashpots, shells and contact, corrected after the Abaqus runs.** Springs and
  dashpots of axisymmetric models were 180 times too stiff. Supports and loads on shells with a
  section `OFFSET` acted at the middle of the shell instead of at its nodes. An initial
  `*CLEARANCE` was ignored for node-to-surface contact pairs, Abaqus' default. Beams generated
  with `*ELGEN` could bend about the wrong axis. None of these gave a message. Dashpots in
  static steps, which CalculiX ignores, are now warned of.
* **Buckling and frequency steps.** CalculiX gives exactly twice the right buckling factor for
  six common plane and axisymmetric elements, such as `CPS4` and `CAX8R`. The converter now
  corrects that, or warns where a model mixes them with other elements. It also asks CalculiX
  for a tighter accuracy: with its default, CalculiX could miss a buckling factor or give one a
  few per cent off. In some cases CalculiX gets the effect of a pressure (buckling and
  frequency steps) or of springs (buckling steps) wrong. It can also get a later step wrong.
  The converter then warns and says what helps. Where the results can be far off, it marks them
  as reduced physics: CalculiX does not solve all the physics of the deck.
* **Sets reach CalculiX whole.** A set of regularly numbered elements or nodes is written as a
  range, which a few CalculiX features misread: `*MODEL CHANGE` then removed or added only the
  first and the last element of the set, without a message. For these features the converter
  now lists every member.
* **Supports stay at rest in modal steps.** A displacement given as a boundary condition in a
  modal dynamic step, or in the frequency step before a modal or steady-state step, moved the
  support in CalculiX. Abaqus ignores the value and holds the support, and so does the converted
  deck now. The frequencies do not change. CalculiX also does not end a `*BASE MOTION` with its
  step: in the steps after it a support could move again by an earlier step's displacement, keep
  an old value, or stay held where the deck releases it, without a message. The converter now
  ends the motion where CalculiX allows it, and marks the steps where it does not as reduced
  physics.
* **Also new.** Plane and axisymmetric models whose springs end at a loose node now run. Mass
  scaling that changes between Abaqus/Explicit steps, and water levels that cut through an
  element, are now converted.
* **Using the converter.** `--brief` gives short messages. The new option
  `--offset-at-midsurface` converts shells with an offset the earlier way, marked as reduced
  physics. The report says where CalculiX prints reactions and stresses differently from
  Abaqus. A deck now converts to the same cards on every Python version: Python 3.12 and later
  round sums differently, which could change the last digits of tie weights and coupling
  equations, or which of several equally good equations was written.
* **Tested on both CalculiX versions and on real decks.** The validation suite has grown from
  164 to 195 checks and runs on ccx 2.23 and 2.24, with 1,472 unit tests beside it. Of the 1,052
  public Abaqus decks the tests use, the 468 that are run in ccx give the same outcome on both
  versions: 247 solve (181 of them the deck's own physics) and 221 mesh-only decks are accepted.
  None of the 467 decks that 1.8.1 ran gives another result. One more deck solves: CalculiX
  stopped on a boundary condition that Abaqus ignores.
* **Upgrading from 1.8.1: results.** Results change, on purpose, for the decks below; earlier
  conversions of them are worth checking again. Decks with
  * joined couplings or rigid bodies, which now pass moments;
  * ties across unlike meshes, also tetrahedra or wedges on bricks (other averaging,
    overhanging nodes tied), and shell skins that lie half their thickness off a solid;
  * boundary conditions on tied or coupled nodes, which are left out with a warning where
    Abaqus ignores them;
  * springs, dashpots or connectors in axisymmetric models;
  * springs between tied or coupled nodes in steps that prescribe a displacement;
  * shells with a section `OFFSET` (`--offset-at-midsurface` gives the earlier conversion);
  * beams generated with `*ELGEN` that name a node for the direction of their section;
  * `*MODEL CHANGE` on a set, or on an element that is removed twice, and `*MPC` `PLANE` or
    `STRAIGHT` on a set;
  * `*CLEARANCE`: all contact pairs of such a deck are now written surface to surface;
  * buckling of models of the six plane and axisymmetric elements above: the factors are half
    the earlier ones, and the static results printed before the modes are those of twice the
    load;
  * other buckling steps, where CalculiX's default accuracy missed a factor or gave a wrong one;
  * a boundary value other than zero in a modal dynamic step, or in the frequency step before
    a modal or steady-state step, and `*BOUNDARY, FIXED` in a frequency, modal dynamic or
    steady-state step after a step that moved the node;
  * steps after a step with `*BASE MOTION`, where a support had a prescribed displacement or
    rotation or its boundary conditions change;
  * mass scaling that changes between steps, and hydrostatic pressures whose zero level cuts
    through an element.
* **Upgrading from 1.8.1: scripts, flags and run time.** In axisymmetric models whose deck
  prints reactions (`RF`) to the `.dat` file, the `--run` digest now gives those of the whole
  ring, 180 times the earlier numbers. More decks get a warning or are marked as reduced physics
  (pressure, springs or a temperature change in buckling steps, pressure in frequency steps,
  dashpots in static steps, static steps after a buckling or frequency step, some steps after
  a base motion), so `--strict` fails on some decks it passed before. Buckling steps take
  longer, for the tighter accuracy. Converting very large joined couplings takes longer: about
  half a minute for 50,000 nodes. So does converting a deck with base motions that has
  thousands of held nodes and dozens of steps: several seconds for 2,000 held nodes and 60 steps.

### Changes by area

The same changes in more words, grouped; each bullet is one change as it was made.

#### Couplings and rigid bodies

* **Parts coupled to one reference point, or to joined ones, now turn together.** When the
  reference nodes of two couplings or rigid bodies are joined, by `*MPC`, another rigid body or
  coupling, a connector or equations, CalculiX kept a rotation for each of them, and the
  converter tied only their displacements: the parts were joined as if by a ball joint, without a
  warning. They now pass moments as in Abaqus. The same holds for kinematic couplings of different
  directions on one reference node, which were wrong but flagged, and for one of rotations only
  between two such nodes, which was left out. Results of earlier conversions with such a joint are
  worth checking again.
* **Couplings of large surfaces work together.** Two `*DISTRIBUTING` couplings of more than about
  a hundred nodes each on one reference node made CalculiX print "zero coefficient on the
  dependent side of an equation" without end, or gave a result several per cent off. The
  converter now writes large couplings as many short equations, which are exact, and which
  CalculiX also solves much faster where something besides loads acts on the reference node: two
  surfaces of 5,000 nodes each take 10 to 17 seconds.
* **Springs between tied or coupled nodes in steps that prescribe a displacement.** CalculiX starts
  a step that it solves in one go from the state that the prescribed values alone give, and takes
  the force of a two-node spring from its length in that state. Equations, such as those of joined
  couplings, can move a tied node there a hundred times as far as the solution does, and the
  spring's force was then wrong, without a message. Such a spring is now written in a form that is
  exact in these steps. In a deck that also has a step with `NLGEOM`, a buckling step or a dynamic
  step, where that form does not hold, the spring stays as it is: the converter warns, names the
  steps and marks the results as reduced physics.

#### Ties, and boundary conditions on tied or coupled nodes

* **More ties are decided by the converter, and boundary conditions on tied nodes no longer
  loosen them.** Ties of membrane skins, of solid parts whose tied nodes a shell or membrane
  shares, and of plane and axisymmetric parts are now written as equations too, and so are ties
  on nodes with a local coordinate system. A boundary condition on a slave node used to drop the
  tie there; now the tie stays, and the condition too unless Abaqus itself ignores it (below). A
  solid part tied to the nodes of a rigid body or a kinematic coupling
  now moves with that body: CalculiX's own tie left such a joint open when the body was the slave,
  and followed a turning body only linearly when it was the master. The warning that printed
  reaction forces are short at a tie's master nodes now names only nodes that something is tied to.
* **Ties across unlike meshes now have the weights measured on Abaqus 2026.** Abaqus joins two
  meshes that do not match by averaging the coarser side over each slave face; its manual does not
  say how. The rule was read from Abaqus runs with `C3D8`, `C3D10`, `C3D20`, `S4` and `CPE4` elements,
  and the converter now writes it for every kind of tie it writes as equations, for the others by
  analogy; the note on each tie says which. New are ties of quadratic elements (`C3D10`, `C3D20`), of plane and
  axisymmetric elements, of membranes, and of parts that share the tied nodes with a shell or have a
  local coordinate system there. They were tied node by node, which gave stresses 1 to 9 % off next
  to the joint under a uniform pull; that pull is now exact. Tetrahedra or wedges tied to bricks on
  the same nodes change too: Abaqus averages there, and a merged mesh is the less exact of the two.
* **A tied surface that reaches a little beyond its master stays tied to its edge.** Abaqus ties all
  nodes of a slave face of which a good part lies on the master, also those beyond the master's edge,
  which then follow the slope of the master's last element. The converter left them free, so the
  joint opened there. It now does as Abaqus 2026 did in test runs: a face of which half or more lies
  on the master is tied whole.
* **Shell skins tied to a solid across unlike meshes or a gap follow Abaqus.** A shell drawn at its
  middle surface lies half its thickness off the solid it is tied to, and Abaqus ties the shell's
  side, not its middle: the shell's rotation moves the joint. The converter now writes that tie
  itself, with the averaged weights, where CalculiX's own tie was 0.5 to 12 % off (a coarse skin, a
  small gap). On matching meshes CalculiX's tie was already right and stays.
* **Boundary conditions that Abaqus ignores are now left out, with a warning.** Where an equation, a
  coupling or a tie already decides how a node moves, Abaqus drops a boundary condition given for
  the same direction and mentions it only as a warning. The converter kept most of these conditions,
  which made the model stiffer than Abaqus' (a prescribed displacement of 0.001 was applied, Abaqus
  gave 0), and CalculiX stopped on those of coupled nodes. They are now left out, as in test runs
  of Abaqus 2026 (some kinds by analogy with these), and the warning says which ones and how to write them so that they hold. A tied
  node that follows a single node of the other part keeps its condition, as in Abaqus.

#### Buckling, frequency and modal steps

* **Buckling under pressure is flagged, and CalculiX is asked for accurate buckling factors.**
  Abaqus lets a pressure turn with the surface as the structure buckles, CalculiX's `*BUCKLE`
  does not, and no CalculiX input adds the effect, so the factors can be far off (a closed ring
  under external pressure: a third too high). The converter now warns and marks the results as
  reduced physics, and says how to check a pressure with a nonlinear step. It also no longer
  passes on Abaqus' solver settings from the `*BUCKLE` line, with which CalculiX could give wrong
  factors or none, and asks for a much tighter accuracy than CalculiX's default, which could skip
  a factor or give one a few per cent off (issue 78). The buckling step takes longer for it, most
  of all where the load does not buckle the model: then factors of 0 come out.
* **Buckling factors of 2-D models are no longer twice too high.** For six kinds of plane and
  axisymmetric elements (among them `CPS4`, `CPE4`, `CPS8R` and `CAX8R`) CalculiX's `*BUCKLE`
  gives exactly twice the right factor and says nothing. The converter now writes that step's
  loads twice as large, which gives the right factors; the static results CalculiX prints before
  the buckling modes are doubled with them. Where a model mixes these with other elements it
  warns and marks the results as reduced physics. It now also warns, for every kind of element,
  of a buckling step after a preload that changes the temperatures: CalculiX's factors are too
  low there after heating and too high after cooling.
* **Frequencies under pressure are flagged where CalculiX gets them wrong.** When a pressurised
  structure vibrates, the pressure turns with its surface, and CalculiX counts that effect
  twice on every surface that does not lie square to a global axis. On some surfaces at 45
  degrees it even stops without a message. The converter now warns, marks the results as
  reduced physics, and says how to put it right in the converted deck.
* **Steps after a buckling or frequency step are now warned of where CalculiX gets them wrong.**
  After such a step CalculiX stops iterating: a static step without `NLGEOM` runs straight through
  a contact, or with the initial stiffness of a rubber or foam, or crashes with some materials. A
  step with `NLGEOM` after a buckling step does iterate, but starts from the displacements the
  buckling load caused, which can make it stop or end off where they are large, sooner in the 2-D
  models whose buckling load is now written twice as large. The warnings name the steps and say
  what helps: a deck of its own for the buckling or frequency step, or, after a frequency step,
  `NLGEOM` on the static step.
* **Springs in a buckling step are flagged.** CalculiX counts the stiffness of every spring twice
  when it computes buckling factors, so a structure that springs brace seems stronger than it is
  (a braced column: 435 for 287). A two-node spring that itself carries load gives factors that
  also change with the size of the load. The converter now warns, marks the results as reduced
  physics, and says when half the stiffness gives the right factors, what to write for a nonlinear
  spring and how to check the rest.
* **Supports stay at rest in modal steps.** Abaqus ignores a displacement or acceleration given as a
  boundary condition in a `*MODAL DYNAMIC` step, as in a mode-based `*STEADY STATE DYNAMICS` step:
  a support moves only through `*BASE MOTION`. In a `*FREQUENCY` step it ignores the size of the
  value and holds the node. CalculiX moved the support by either value in the modal or
  steady-state step, without a message: the end of a bar that Abaqus holds went to the prescribed
  0.01. The converter now writes these values as zero, and says so. It does the same for
  `*BOUNDARY, FIXED` in a frequency, modal dynamic or steady-state step, for which CalculiX
  takes the node's displacement at the end of an earlier step.
  The frequencies do not change, and static steps before and after keep their values. This
  follows Abaqus' manual; no Abaqus run has such a value.
* **Steps after a base motion are right, or flagged.** CalculiX does not end a `*BASE MOTION` with its step: in the
  steps after it supports moved or turned again by an earlier step's displacement or rotation, kept their old value,
  or stayed held where the deck releases them, without a message. The converter now ends the motion where CalculiX
  allows it, and flags the steps where it does not. Results of decks with steps after a base motion are worth
  checking again where a support had a prescribed displacement or rotation or its boundary conditions change.
* **Buckling and frequency steps after a modal dynamic step start from the right state.** With steady-state steps
  between them, CalculiX took the last moment of a `*MODAL DYNAMIC` step for the state of the structure in a later
  `*BUCKLE` step or `*FREQUENCY, PERTURBATION` step (a shell strip: 108.7 Hz for 33.46 Hz). The converter now writes
  such a step so that it starts from the structure's own state, or flags it.

#### Springs, dashpots, shells and contact

* **Springs and dashpots in axisymmetric models have their right stiffness.** In Abaqus the
  stiffness of a spring in such a model is that of the whole ring. CalculiX models a slice of two
  degrees and scales loads and masses to it, but not springs and dashpots, so they were 180 times
  too stiff, without a message. The converter now scales them. This was found by running the same
  small decks in Abaqus 2026 and in CalculiX. Results of earlier conversions of axisymmetric
  models with springs, dashpots or connectors are worth checking again.
* **Plane models with loose spring ends now run.** In a plane or axisymmetric model, a node that
  only springs, dashpots, gaps or point masses use had nothing to hold it out of the plane, and
  CalculiX stopped without a message. The converter now holds it there. Where a rigid body, a
  coupling or an equation moves such a node, it warns before the run and names what to hold.
* **Supports and loads on shells with an offset act at the nodes.** With a section `OFFSET`, Abaqus puts the nodes
  on a surface beside the middle of the shell, and a support or a force along the shell acts there, so it also bends
  the shell. CalculiX took them at the middle: a strip pinned at both ends bent 2.5 times too far, as if it had no
  offset, without a message. The converter now makes them act at the nodes, also for springs, equations, couplings,
  point masses and surface tractions. Results of earlier conversions of shells with an `OFFSET` are worth checking
  again. In some models this is not possible or not enough. In models with large deformation, contact or yielding,
  the supports and loads stay at the middle where CalculiX could stop otherwise: mostly models with later steps, or
  with loads applied all at once, and equations, ties or turned supports beside surface-to-surface contact. And two
  shells tied to each other may have a joint that turns freely in CalculiX. The report says so and what helps. If
  CalculiX stops in a model whose supports do act at the nodes, the new option `--offset-at-midsurface` converts it
  the old way, marked as such.
* **An initial clearance between contact surfaces is respected.** `*CLEARANCE` sets the gap of a contact
  pair, whatever the coordinates say. CalculiX applies it in surface-to-surface contact only and ignored it
  without a message for the pairs that Abaqus treats node to surface, its default. The converter now writes
  the pairs of such a deck as surface to surface. Where that is not possible it leaves the card out and says
  so.
* **Dashpots in static steps are reported.** In Abaqus a dashpot also slows down a static step, for which it
  is often used. CalculiX ignores dashpots there without a message, so an unstable model may behave
  differently and a slowly loaded one move too far. The converter now warns and names a way to get them:
  a slow dynamic step with hardly any mass.

#### Reading the deck, loads and mass

* **Element and node sets reach every CalculiX feature whole.** The converter writes a set whose
  numbers form a regular series as a range, a form that a few CalculiX features do not read
  correctly. Removing or adding the elements of such a set with `*MODEL CHANGE` changed only the
  first and the last element, without a message; a set of nodes kept in a plane or on a straight
  line, and design variables or responses of plane and shell models, lost most of their nodes; a
  submodel stopped; and a rigid body given by an element set could crash CalculiX at random, most
  often on Windows. The converter now lists the members of the sets these features use.
  Two more faults of the same cards are cured: an element that `*MODEL CHANGE` removes twice (it is
  in two of the sets named, or was removed in an earlier step) came back, and CalculiX crashed
  on a set of nodes kept in a plane whose first three nodes lie on one line. Results of earlier
  conversions with `*MODEL CHANGE` on a set are worth checking again.
* **Beams generated with `*ELGEN` keep their section's direction.** An extra node on a beam's element
  line says which way its section points. The converter also raised that node's number from element to
  element, as Abaqus does only with `ALL NODES`, so generated beams could bend about the wrong axis, or lose
  the direction with a warning.
* **Mass scaling that changes during an Abaqus/Explicit analysis is converted.** Before, one later
  `*FIXED MASS SCALING` card on a part of the model made the converter drop all mass scaling. Parts that
  the later card does not name now keep their scaled mass, as in Abaqus, and masses that change from step to
  step are switched on and off with extra point masses.
* **Water levels inside an element.** A hydrostatic pressure (`HP`) whose zero level cuts through element faces
  used to be left out. It is now converted, on hexahedra with the same forces as in Abaqus.

#### Output and using the converter

* **Comparing reactions and stresses with Abaqus.** ccx prints some of them differently: reactions without the
  loads on the supports themselves, stress components in axes that do not turn with the material. The report and the
  `--run` digest now say so where it applies, and the digest gives the reactions of the whole ring in axisymmetric
  models.
* **`--brief` is now brief.** Many of the messages converted decks print most were one long
  sentence each, so `--brief` could not shorten them. The most frequent ones now open with a
  short sentence that says what was done, with the detail after it. Messages that
  `--brief` now cuts earlier keep what ccx does, or what helps, in that sentence. The full report
  says the same as before, and no converted card changes.
* **The same deck on every version of Python.** Python 3.12 and later round the sum of a list of
  numbers differently. Where a conversion chooses among equal values, such as the equal shares of
  a symmetric coupling, that could change which equations it wrote. The converter now adds numbers
  the same way on every version and takes the first of equal values in a fixed order.

### Details

* **Couplings whose reference nodes are shared or joined** (measured on ccx 2.23 and 2.24 against
  the constraints written out by hand as equations on the coupled nodes, in static, frequency,
  implicit dynamic and `NLGEOM` steps):
  * *Joined reference nodes.* A distributing coupling, a kinematic coupling and a rigid body each
    carry their rotation on a node or degrees of freedom of their own in ccx. Where `*MPC` `BEAM` or
    `TIE`, a `*RIGID BODY` with `TIE NSET`, a `BEAM`, `WELD` or `HINGE` connector, `*EQUATION`s on DOFs
    4-6 or a further coupling join two reference nodes, equations now tie these rotations (for a
    `HINGE`, two of the three). They were left free of each other, silently, for 11 to 13 of 23 ways
    of joining two nodes. `PIN`, `LINK`, `JOIN` and `PIN NSET` still leave them free, as in Abaqus.
    A `*BOUNDARY` on the rotation of a reference node that an `*MPC` line (its first node) or a kinematic
    coupling eliminates is left out with a warning, as Abaqus/Standard ignores it (by analogy with the
    translations measured there, and as beam and shell nodes already had it). Where every degree of
    freedom that such an equation leads to is held or eliminated (three of a coupling's four nodes
    held, for example), the rotation stays free: warned of and flagged. New check `linked_couplings`
    (92 pairs).
  * *Large surfaces.* The equations of two couplings on one reference node hold each other's
    eliminated degrees of freedom. ccx substitutes them one term at a time, without rescaling, and
    compares what is left with an absolute 1e-10: with weights of 1 / nodes that fails from about 100
    nodes a surface on (4 % off at 121 nodes, no end at 441), and the converter's own check of the
    equations against each other gave up after 500 substitutions. That check now runs to its end, and
    such groups are written solved. It also counts the constraints that ccx makes itself from
    `*RIGID BODY` and `*KINEMATIC` cards: an `*MPC BEAM` between two reference nodes becomes a rigid
    body, and equations can lead through it back to themselves, also on small surfaces (36 nodes) and
    where both surfaces belong to one part. A rigid body or kinematic coupling and a distributing
    coupling on the same nodes, on one reference node or on joined ones, gave no result or a wrong one
    in several forms; the equations that the body fulfils already are now left out, also where the
    reduction leaves rounding of them. ccx's error, and its run time, grow with the largest coefficients
    of the equations once they are all put into each other (2e4: 2e-5 off, 3e4: 1e-3 off). The converter
    works these out, and where one is above 300 it eliminates other degrees of freedom: three joined
    couplings on overlapping surfaces, each with a `*TRANSFORM` on its reference node, are within 1e-6
    (5 % off before). If one above 1e4 stays, it says so and sets the reduced-physics flag. A rotation's
    coefficient is a lever arm, so it is compared over the size of the model: a deck in mm has the same degrees of
    freedom eliminated as the same one in m. On the way ccx also drops every term below 1e-10. With weights over six
    decades, or levers of 200 times the surface, up to 8e-5 of the displacements is lost with them, so the equations
    are written solved there too (5e-7 or less). Under
    `NLGEOM`, equations in a circle through a rigid body are linear in its rotation: warned of and
    flagged. A distributing coupling of 100 nodes or more whose reference node something other than a
    load uses gets nodes that stand for groups of the surface's nodes, 8 at a time: the constraint is
    the same, but ccx no longer couples every node with every other one (441 nodes a surface: 1 s for
    12 s; 1,681: 3 s, where the full form took more than 10 minutes and 8 GB; 5,041: 10 to 17 s and 1 GB).
    Nodes that belong to several such couplings get groups of their own, so surfaces may overlap.
    Plane couplings keep the full form (301 nodes an edge: 4 s; 501: 22 s). New checks
    `large_shared_coupling` and `joined_couplings`.
  * *Axisymmetric models.* Reference nodes of distributing couplings follow and turn in the r-z plane
    only, as in plane models. The equations for the motion around the axis and the rotations about r
    and z, which do not exist there, stopped ccx in two cases: a coupling joined to another one or to a
    rigid body ("dependent side of a MPC and a SPC"), and a spring on the reference node (exit 255).
    Both now give the result of the constraints written out, to ccx's own accuracy on such elements.
    Those motions of the reference node are set to zero, in plane models too: left free, a spring at a node
    joined to it, by an `*MPC` `PIN` too, stopped ccx (exit 255). A body that
    such a spring alone holds now moves by force / stiffness. ccx can still stop on a spring at the reference
    node of a rigid body or a kinematic coupling in a 2-D model: warned, with what to hold. So it can where equations
    join a rigid body's reference node to a node with a spring, such as that of a distributing coupling, or where a
    spring acts on the body's rotation. The converter follows ccx's own pass through the constraints there: of 1,260 plane
    and axisymmetric decks it warns of each that stops. Holding degrees of freedom 3 to 5 of the body's reference node cures them.
    Where a coupling and a body of so many nodes are joined that this takes too much memory, it says that it did not check.
  * *Reference nodes with a `*TRANSFORM`.* ccx eliminates a global degree of freedom for each local
    one, so two equations that look independent could take the same one: a `HINGE` between such
    nodes was 2 to 8 % off, a `WELD`, `TIE` or rigid body gave displacements of 1e14, and a single
    distributing coupling whose reference node is held was 9 % off at 16 nodes or never ended. The
    equations are now checked in the degrees of freedom that ccx eliminates. Where one needs several
    local translations of such a node, which ccx mis-assembles, all but one go through a node without a
    `*TRANSFORM` that has them as its degrees of freedom 1 to 3; a condition that such equations leave
    without a degree of freedom moves there too. Axes a few 1e-6 to 1e-3 off a global one, or
    given with few digits, are used as ccx has them: it leaves shares below 1e-5 out. In 9,600
    arrangements of two hinged couplings with held rotations and axes of many kinds the converted deck
    holds the motions that the written-out constraints hold (9 of them carry the warning on large
    coefficients as well), but for one that only a tilt of 1e-6 decides, which is warned of. A kinematic
    coupling on such a node that shares coupled nodes with a distributing coupling or an `*EQUATION` is written as a
    `*RIGID BODY` now: the solved equations hold its rotation, and ccx reads degrees of freedom 5 and 6 of a
    node with a `*TRANSFORM` past the end of its axes (the parts were joined wrongly, 0.4 to 19 % off, or ccx
    stopped). Where only some translations are coupled and the equations need that rotation: warned of and flagged.
  * *Kinematic couplings of different directions* on one reference node, or on joined ones, follow one
    common rotation in steps without `NLGEOM` (48 to 190 % off before, flagged on one node, silent on
    joined ones); under `NLGEOM` they stay flagged.
  * *Kinematic couplings of rotations only* (degrees of freedom 4-6, or some of them) whose coupled
    node carries the rotation of another coupling, a rigid body, an `*MPC` or a connector were left
    out as "nothing to couple": the two nodes turned apart (displacements up to 3 times off). They
    are now equations between the two rotations, along the axes of an `ORIENTATION` too, also where the
    reference node belongs to solid elements and a `*BOUNDARY` or a moment acts on its rotation; some rotations
    in such axes under `NLGEOM`, which Abaqus turns with the reference node, are warned of and flagged
    instead.
    Where such couplings hold shell nodes and lead to nodes without elements only, the turn about the
    shells' normal, which nothing resists in ccx, is held on the joined nodes as it was on a single one:
    free, it stopped ccx in `NLGEOM` and `*DYNAMIC` steps. Where a full kinematic coupling is the link, the hold
    is on that one's reference node (on the coupled node it was dropped again, with a warning on the deck's
    conditions); about an axis off the global ones it is warned of and flagged instead. So it is where a spring, a mass, an `*MPC` `PIN` or an
    equation acts on the displacements of one of these nodes, about which they still turn freely; where another
    coupling or a node of the shell joined to them may resist the turn, it is left free, warned of and flagged. A
    moment about that normal is lost: flagged. In a `*DYNAMIC` step ccx does not move a node that only a mass and a
    rigid link hold (23 % off): warned of and flagged there. Under `NLGEOM` ccx gets through very slowly, or stops,
    where a rigid link leads from there to a node that an `*MPC` `PIN` or an equation ties to the structure and
    that is not the link's reference node (248 increments for 4): warned of and flagged, with the cure.
    Where springs or conditions at two joined nodes hold the turn, ccx can stop in an `NLGEOM` step once the reference node
    has turned far (exit code 201; stops were seen from 0.2 rad on). The constraints are right, and no exact cure was found: warned of.
    An elastic `AXIAL` connector counts as the spring it becomes, also where only one node is held: there the turn stayed
    free, and ccx stopped or the deck was flagged without need.
  * *Nodes in two kinematic couplings or rigid bodies.* ccx lets such a node follow the first one only, so
    the second one is not attached there (1.6 % off for two couplings that share a line of nodes).
    Where the reference nodes are joined nothing is lost; where nothing joins them the converter now
    warns and sets the reduced-physics flag. Abaqus/Standard does not allow such decks.
  * *Connectors to a node that is joined to a reference node.* Where `*MPC` `TIE` or `*EQUATION`s tie a node
    without elements to a reference node and a connector (`HINGE`, `REVOLUTE`, `ALIGN`, or `JOIN` over a
    distance) leads on from it, the connector's rotations were lost, silently (7 to 80 % off). Abaqus
    ignores a `*BOUNDARY` on a node that an `*MPC` line, an equation or a coupling eliminates, and so does
    the converter; the equations of a connector to such a node still took it as held at zero. They now
    follow the node.
    A `CARTESIAN` connector whose first node is a coupled node of a kinematic coupling (degrees of freedom 1 to 6) now turns its
    axes with that coupling. They were kept fixed, without a message: in one deck a displacement was off
    by 0.9 times the largest one; all now equal those of the constraints written out. A coupling of the translations only leaves the axes fixed.
  * *Springs in steps without `NLGEOM` that prescribe a motion.* ccx starts such a step from the state that the
    prescribed values alone give through the equations, all other degrees of freedom at zero, and takes the force of a
    `SPRINGA` from its length in that state. Equations of joined couplings can move a node there 100 times
    as far as the solution does, so a spring between two nodes, one of them on a coupling or another
    constraint, turned and stretched: no longer linear, without a message (55 of 93 random arrangements 1e-5 to 10 times off).
    Such a `SPRINGA` or `AXIAL` connector is now written along its first line, from its first node to a held new
    node that carries the second one's motion, which is exact without `NLGEOM`. In a deck that also has a step under `NLGEOM`,
    `*BUCKLE` or `*DYNAMIC` it stays as it is: warned of and flagged. The nodes that hold the converter's own
    springs (`SPRING1`, `SPRING2` and connector components on tied nodes, rotational springs) are 100 times as far away in decks
    with such steps. Checked against the constraints solved outside ccx in `spring_dofs_masses`.
    Only a step that ccx solves once for a static state counts, with a value other than 0 of its own or one still in
    force from an earlier step: `*STATIC` and `*VISCO` without `NLGEOM`, and a `*BUCKLE` step loaded by a motion (its factor
    0.95 for 0.79). An `NLGEOM` or `*DYNAMIC` step that moves nodes is right in ccx, beside a `*FREQUENCY` step or a linear
    step with loads only as well, and so are `*FREQUENCY`, `*MODAL DYNAMIC` and `*STEADY STATE DYNAMICS` steps.
  * *Nodes far outside the model.* The new nodes that hold springs' and dashpots' other ends lie 100 times the model's size
    away where ccx takes a spring's current length, 10,000 times where such a step prescribes a motion too. They are in the
    `.frd` file, and a viewer that fits its view to all nodes shows the model as a dot. A note now says so.
  * *Conditions on a node that an `*MPC` `BEAM` and a rigid connector share.* Abaqus eliminates the first node of the
    `*MPC` line only. The converter took all but one of the nodes that such lines and `BEAM` or `WELD` connectors
    join for first nodes and dropped their conditions with a warning (displacements 4 times the right ones). It
    now keeps the conditions on the others: the node with most of them carries the rigid body, and those on
    further nodes move there where that is the same constraint.
  * *Rotations that nothing decides.* Two reference nodes joined in a rotation about a skew axis that both
    couplings release, or a node of which a hinge and an equation hold two rotations, left ccx a
    rotation without stiffness: it stopped without a message (exit 255), where Abaqus solves around the
    zero pivot. That rotation is now left out; a moment about such an axis still stops ccx.
  * *Axes a little off a global one.* A `*TRANSFORM` axis tilted by less than 1e-5 can be all that holds
    a motion, where a hinge and two conditions would hold one rotation twice with exact axes. ccx leaves
    such a share out of its equations, and that motion was free (1e10 times the displacements). It now
    gets an equation of its own, with a warning; where a condition ends with a step or prescribes a
    value, it is flagged instead.
  * *Explicit steps.* ccx's explicit solver stops where rigid constraints depend on each other
    ("linear and nonlinear MPC's depend on each other"): now warned of and flagged as reduced physics.
* **Reactions and stresses set beside Abaqus'** (new section of `docs/output-reference.md`). Measured on Abaqus 2026:
  its printed RF contains the loads that act on the held nodes themselves (a bar's supports sum to 10, its whole
  load), ccx's leaves them out (4). A note says it where RF is asked for and such loads act, and names the load; the
  `--run` digest says it beside its sums (`rf_note` in `--json`), whose documentation claimed the two were the
  same. Under NLGEOM Abaqus gives
  the stresses of a solid with an `*ORIENTATION` in axes that turn with the material (S11 223.885, S22 188.059 after a
  90 degree turn), ccx in the undeformed ones (188.056, 223.887): noted on `*EL PRINT`. The digest's reactions of an
  axisymmetric model were 1/180 of Abaqus' wherever the deck prints RF to the `.dat` (ccx's 2 degree sector): now times
  180, and a note on such prints. New check `abaqus_printed_values`.
* **Hydrostatic pressures (`HP`) whose zero level cuts element faces** become nodal forces too; the whole load line
  was left out, warned. Abaqus takes the pressure at the face's integration points and sets it to zero at those
  above the level (measured on Abaqus 2026: a unit face cut in the middle bears 0.288675, nodes 0.113835 and
  0.0305021; not the 0.25 under the kinked pressure); ccx 0 before, now the same digits on 2.23 and 2.24. The
  points are 2 a direction on linear and 3 on quadratic elements (Abaqus' documented full integration of
  distributed loads; measured on `C3D8` only); on triangular faces they are not known, which a note says. New
  check `abaqus_hydro_level`.
* **`*FIXED MASS SCALING` over several steps.** An element that no card of a later step names keeps its scaled
  mass; the converter returned it to the true mass, found that the factor changed, and wrote the true mass
  throughout. Measured on Abaqus (a factor 4 on two free blocks, then 9 on one of them): velocities 0.361111
  and 0.5 on R2017x, 0.350539 and 0.489428 on 2026; ccx gave 2 and 2, now 0.361111 and 0.5 on 2.23 and 2.24.
  Factors that change between steps, or differ within a section: the smallest goes into the density, the
  rest into point masses with ccx's own lumping for explicit steps, which `*MODEL CHANGE` takes out and in
  (`*MASS` elements and linear solids of one density). Where that does not go, the warning now says what the
  true mass means, and the deck counts as reduced physics. New check `abaqus_mass_scaling_steps`.
* **Dashpots and connector damping in `*STATIC`, `*VISCO` and `*GEOSTATIC` steps: warned, reduced physics.**
  Measured on Abaqus 2026: a rod of stiffness 1000 with a `DASHPOT1` of 1000 under a load ramped to 1 moves
  3.697e-4 (velocity = displacement increment / time increment); ccx gives 1e-3, as without the dashpot.
  `*DYNAMIC, APPLICATION=QUASI-STATIC` with a density of 1e-6 gives 3.679e-4 on 2.23 and 2.24. The converter
  does not write it by itself: a load that jumps goes wrong there, and gravity and frequency steps need the
  real density. The documentation said ccx's dashpots act as Abaqus' do. New check `abaqus_static_dashpot`.
* **`*ELGEN` raises a beam's direction node with `ALL NODES` only.** Measured on Abaqus 2026: a cantilever of
  three `B31`, 0.2 x 0.4, whose master element names one direction node, 0.00843; the conversion gave 0.0153
  where the raised node numbers existed and now gives 0.00828, as with the elements written out. `*ELCOPY` still
  shifts that node, as documented. New check `abaqus_elgen_direction`.
* **`*CLEARANCE` on node-to-surface pairs.** Measured on Abaqus 2026: two blocks that touch, `VALUE=0.01`,
  pushed 0.03 together, 100; ccx gave 148.5, the force without the card, and now gives 99.0 on 2.23 and
  2.24 (1 % is ccx's contact stiffness). All pairs of the deck become `TYPE=SURFACE TO SURFACE`, as ccx
  takes one type for all. A value of zero on faces that touch changes nothing. The card is left out, with a
  warning and reduced physics, where a slave surface is node-based, a pressure-overclosure curve needs
  node-to-surface contact, general contact or an explicit step is present, or, for ccx 2.23, the faces have
  midside nodes. `CPSET` (ccx stopped) and `TABULAR` (ccx took 0 without a message) are read. Friction holds at every
  contact point; its sum along the global axes can be a few percent below µN after a large shear, because ccx turns the
  contact directions with the deformed faces without `NLGEOM` too (0.287 for 0.3 at a shear of 5 % of the height, 0.2987
  at 0.5 %); the documentation says so. New check `abaqus_clearance`.
* **Knot beams on supported, loaded and connected nodes of shells with an `OFFSET`.** Measured on Abaqus
  2026: a pinned `S4` strip under a pressure, `OFFSET=SPOS`, deflects 0.0062139; ccx gave 0.015565 and now
  gives 0.0062134, on 2.23 and 2.24. A force-free knot beam on the node makes ccx take the node itself, with
  the shell's section rigid about it. The results equal those of `C3D8I` bricks held and loaded on the same
  face, in static, frequency, `NLGEOM` and `*DYNAMIC` steps. Nodes whose support or load gives the same result
  at the midsurface (along the normal, or with the rotation held) get none. Where knot beams stop ccx (a
  deck with an explicit step or `U1` beams), and for `EDNOR` edge loads, the converter warns and reports reduced
  physics. New check `abaqus_shell_offset`.
* **Such knot beams in steps ccx iterates** (`NLGEOM`, contact, plasticity). There ccx writes the mean of the
  shell's section over the displacement of every held node. At a node off the midsurface that is another point, and
  ccx's next solution moves the section by the difference: with contact anywhere in the model it stopped ("too many
  cutbacks"), and a shell that yields stopped or came out wrong. In these decks each such node gets a second
  force-free beam on the other side, sized so that the mean is the node itself. A pinned strip beside two bodies in
  contact now gives 0.0062134, as `C3D8I` bricks do; one that yields 0.05446 for 0.05446; clamped at one end and
  pinned at the other, `NLGEOM`, 0.005102 for 0.005102. So do strips beside rigid bodies, with supports along the
  axes of a `*TRANSFORM` or pulled by equations. An offset shell tied to a solid is right in such steps too (before,
  1.61e-3 for 1.76e-3, or ccx stopped). So do shells with a `NODAL THICKNESS` or a `*NORMAL`. ccx has faults of its
  own with such nodes, so the beams are written only in the kinds of decks known to run with them. In the others the
  nodes stay at the midsurface, warned, reduced physics, and the warning names what the deck has: a material that is
  not elastic with a `*DYNAMIC` step or a `*STATIC` step after another step; supports that differ between the steps,
  or loads that act at once (`AMPLITUDE=STEP`, `DIRECT`, a smallest increment above 1/1000 of the step, an amplitude
  that does not start at zero or rises in less than 1/20 of the step), with `NLGEOM` or such a material; a `*STATIC`
  step after a `*DYNAMIC` step; a `*DYNAMIC` step after another step, with contact; a `*DYNAMIC` step under
  `NLGEOM`, unless it has `APPLICATION=QUASI-STATIC`; a `*TEMPERATURE` under `NLGEOM`; a step after a `*BUCKLE`
  step; `*VISCO` steps, creep, kinematic hardening, `*MODEL CHANGE` and others not tried. With surface-to-surface
  contact ccx also loses, after the first iteration, an equation, a tie or a turned support that acts on such a
  node: those nodes stay at the midsurface too; with `TYPE=NODE TO SURFACE` they are right. The equations of a
  distributing coupling on such nodes are written so that they eliminate its reference node; only where that node is
  held, or joined to another coupling's, do the nodes of that shell stay at the midsurface (ccx stopped before). A
  strip pushed along its supports can snap through, which a `*STATIC` step cannot follow (bricks may stop there too):
  the note says so and what helps. ccx cuts its increments back more often with the beams (16 for 4 in a yielding strip), so the
  converter raises such a deck's limit, `INC`: every value up to 100 to 1000, a larger one to ten times itself, but
  not in steps with `DIRECT`. Should ccx stop on the beams all the same, the new option `--offset-at-midsurface`
  converts the deck without them, flagged as reduced physics; the note names it. New check `offset_knots_iterated`.
* **Knot beams where shells of two sections meet in one plane.** The rotation about the normal has no stiffness at
  such a node, and ccx's answer depended on round-off: a pinned strip of two thicknesses, held where they meet,
  stopped. That rotation is now held, as on shells of one section, also where half of the shells are numbered the
  other way round, so that their normals are opposite, and beside springs, connectors and point masses, which act on
  no rotation in ccx (a strip with a `*MASS` or a `SPRING1` on its supported nodes stopped under `NLGEOM` or when it
  yielded).
* **Ties between shells with an `OFFSET`.** Slave nodes tied as nodes get knot beams as well where they lie in
  one row or nearer the master's face than the midsurface does, so that the joint and the load act in one
  surface: strips lapped and pulled -7.815e-4, joined by `*MPC, BEAM` -7.80e-4 (before -1.63e-3). A tied area
  gets them at all its nodes or at none; one that gets none leaves a load or support on its tied nodes at the
  midsurface (warned, reduced physics). Nodes tied by a face or an edge get none, since ccx's tie leaves such
  nodes out (a supported one is warned of, reduced physics). A row of nodes tied to a shell is a hinge in ccx,
  which ties no rotations: a load that turns it gives displacements without bound. The report now says so in
  plain words, as it says when a tied edge holds the rotation. New check `offset_shell_ties`.
* **`*SPRING` and `*DASHPOT` in axisymmetric models divided by 180.** ccx divides `*CLOAD` and `*MASS`
  by 180 where the model has `CAX` elements, not these two cards. Measured on Abaqus 2026: a
  `SPRING1` of 100 under a ring load of 1 moves 0.01; ccx gave 5.6e-5 and now gives 0.01, on 2.23 and
  2.24. The stiffness, the coefficient or the forces of a `NONLINEAR` table are scaled, for
  `SPRING1`, `SPRING2`, `SPRINGA`, `DASHPOT1`, `DASHPOT2`, `DASHPOTA`, connectors and joints alike; static,
  frequency and dynamic steps match the closed forms. Under a pressure Abaqus moves the two sides of that
  one-element ring apart (0.0419, 0.0524), ccx both by the mean, 0.0471: Abaqus' `CAX4` averages the hoop strain, so a
  section of one element rolls freely. New check `abaqus_axi_spring`.
* **Ties on constrained, transformed and held nodes** (all measured on ccx 2.23 and 2.24 against
  the mesh with merged nodes, in static, frequency, `NLGEOM` and `*BOUNDARY, OP=NEW` steps):
  * *Rigid bodies and couplings.* On a tie of solids (a `*TIE` or a tied `*CONTACT PAIR`), the
    nodes tied to nodes of one `*RIGID BODY` or kinematic coupling of all three translations alone
    join that body, moved onto the master unless `ADJUST=NO`. ccx makes no tie equation for a
    slave node that a body moves (the loaded part floated, 1e13 times the displacements, or
    ccx stopped), and ties to a turning master linearly (2e-2 to 2e-1 off in `NLGEOM`). A node with
    a `*BOUNDARY`, `*TRANSFORM` or `*EQUATION` of its own, or of two bodies, cannot join: the tie stays
    a `*TIE`, now warned and flagged as reduced physics where slave nodes stay untied (with the
    degrees of freedom that stay loose, where a coupling takes only some). A rigid face, on
    either side of the tie, that meets one node of the other surface, or nodes in a line, can turn
    about them (displacements of 1e12, without a word from ccx): warned, and flagged where nothing
    else is found on the body that may stop it, such as springs or contact. Plane and axisymmetric
    elements of a rigid body as the slave, on which ccx stops with `*ERROR in cascade`, are warned of
    and flagged too. New check `tie_rigid_members`.
  * *`*TRANSFORM`.* The equations of a tied node with a `*TRANSFORM` are written in the local
    degrees of freedom ccx reads there. A boundary condition on such a slave node lost the tie
    (up to 0.4 off); the tie now stays, and the condition where the node has one master node (on the
    others it is left out, by analogy with what Abaqus does without a `*TRANSFORM`, below). New check `tie_transformed_nodes`.
  * *Membranes, shared nodes, plane and axisymmetric elements.* A slave surface of membranes on
    solid faces, one of solid faces whose nodes shells or membranes share (or of both), and `CPS`,
    `CPE` and `CAX` elements tied to each other are equations, in Abaqus/Standard decks without a
    temperature step. With a boundary condition on slave nodes ccx's tie was 0.01 to 12 times the
    displacements off; on matching meshes the equations equal the merged mesh (plane stress: 2e-2, as
    ccx's merged nodes share the expanded thickness), on others the condition is left out, by analogy
    with Abaqus' `C3D8` ties (below). Without one the answers are as before, but for slave
    nodes that `ADJUST` moves on plane elements: their elements now follow (2e-3 to 7e-3 off
    before, flagged; 5e-4 at most now). New check `tie_held_slaves`; `tie_2d_faces` now asks for
    the merged answer to 1e-9 in axisymmetric models too.
  * *Weights.* On unlike meshes these ties have Abaqus' averaged weights (below), by analogy but for
    `CPE4`, `CPE8R` and `CAX4`.
  * *Reaction forces.* The warning that ccx's `RF` is short at the held master nodes of a `*TIE`
    counts only the master nodes a slave node is tied to, not the whole surface.
  * Left as they were: shells tied to shells, a `TIED NSET`, `ADJUST=NO` with a gap under
    `NLGEOM`, membranes and plane elements in heat-transfer, coupled or explicit steps, cohesive and
    generalized plane strain elements.

* **Sets written as a range, on the cards whose ccx reader does not expand it.** The converter writes
  any set of regularly spaced numbers as a `GENERATE` range, also one the deck lists. ccx keeps it as
  first, last, -increment, and most of its readers expand that. Seven take each of the three as a
  member (sources of 2.23 and 2.24, the same in both); the sets their cards name are now listed
  member by member, all others stay ranges. Each was run on both versions, the range against the
  list:
  * `*MODEL CHANGE, TYPE=ELEMENT` (`modelchanges.f`): only the first and the last element were
    removed or added, and a word of memory before an array was overwritten. A bar with 8 of its 16
    elements removed: 0.072 for 0.136 at the tip, the first frequency 2.80 for 3.12.
  * `*MPC` of type `PLANE` or `STRAIGHT` (`mpcs.f`): the first and the last node and a stray one were
    constrained (0.3 of the displacements off), or ccx crashed.
  * `*DESIGN VARIABLES` and the node sets of a `*DESIGN RESPONSE` on plane elements and shells
    (`getdesiinfo2d.f`): the nodes between were left out of the sensitivities.
  * `*CYCLIC SYMMETRY MODEL, ELSET=` beside a `*TIE, MULTISTAGE` (`multistages.f`): the stages' numbers
    of sectors were not found: frequencies 0.5 off, a crash, or no end.
  * `*SUBMODEL, GLOBAL ELSET=` (`submodels.f`): ccx stopped; its manual does not allow a
    range there.
  * `*RIGID BODY, ELSET=` (`rigidbodys.f`): memory before the arrays was read, and by what lay there the
    run went on, or crashed as the job started without a message.

  A listed set costs 7 bytes a member (100,000 elements: 0.7 MB of an 8.8 MB deck, no measurable
  conversion time). New check `sets_read_by_entry`.
* **An element named twice by `*MODEL CHANGE` is written once.** ccx switches an element over each
  time a card names it, whatever its state, for `REMOVE` and `ADD` alike (`modelchanges.f`; probed
  on 2.23 and 2.24): an element in two sets of one card, or removed again by a second card of the
  step or in a later step, came back without a message, and an `ADD` took an active element out. In
  Abaqus a removed element stays out until it is reactivated. The converter now follows each
  element's state through the steps and names only those a card changes (a set whose elements all
  change stays a set); a card left without elements becomes a comment. Two overlapping sets removed
  from a bar: the tip 7e-2 off before, now equal to the deck that names each element once.
* **`*MPC, PLANE`: three nodes far apart are written first.** `PLANE` is an MPC type of ccx, not of
  Abaqus. ccx takes the plane through the first three nodes and holds the others to it
  (`planempc.f`). With the three on a line, as on any face numbered row by row, it crashes without
  a message (exit 255); with the three close together in a long set its iteration diverges; and
  with one of the three named again it never ends. In these cases the converter writes the nodes by
  number, the first one, the farthest from it and the farthest from their line in front. The order
  of the others makes no difference (identical results), another three in front only within ccx's
  convergence (6e-5, with tight controls 3e-8). Nodes that all lie on one line give no plane: this
  is warned of, with `STRAIGHT` as the type to use. A `PLANE` or `STRAIGHT` line that Abaqus-style
  continuation lines make longer than 16 entries, at which ccx stops, is now continued too.
* **Names with blanks.** The sets above are also found where the card and the set write a name with
  different blanks (`my set` and `MYSET`), which Abaqus and ccx read as one name.
* **`*BUCKLE` with follower loads warned, reduced physics** (issue 78). Abaqus includes the load
  stiffness of pressures (P, HP, pipe pressures), follower tractions and edge loads, `*CLOAD,
  FOLLOWER` and centrifugal loads in an eigenvalue buckling step, those of the step and of its
  preload, whatever the preload's NLGEOM; ccx has the stress stiffness only. Probed on ccx 2.23
  and 2.24: a ring under external pressure buckles at 3.96 EI/R³, as under the same nodal forces
  (closed form 4), and at 3.03 with the load stiffness added to ccx's own matrices (closed form
  3). Under a centrifugal load ccx's factor is always too high. No ccx form adds the term, so no
  card changes. For a P pressure on solids, shells or membranes the warning points to an NLGEOM
  `*STATIC` step on a slightly imperfect model, where ccx's pressure follows the surface (the
  ring: 2.99). A `*CLOAD, FOLLOWER` that such a step buckles under is no longer noted as without
  effect. New check `buckle_load_stiffness`.
* **`*BUCKLE` data line: ccx's own accuracy, vectors and iterations.** Abaqus' number of vectors
  and iteration limit went on into the fields where ccx reads its Lanczos vectors and
  iterations: Abaqus' default of 8 vectors for 4 factors gave a 4th factor of 835 for 711, and a
  limit ccx reaches factors of 0 with exit code 0. They are dropped with a note, as the maximum
  eigenvalue was (ccx has none). The converter now writes an accuracy of 1.E-10, where ccx's
  default of 0.01 gave some models wrong factors and missed close or repeated ones (a clamped
  arch: 75.2 for 73.6; a compressed cylinder of 100,000 equations: 7 of the 10 lowest), and in a
  model with equations enough at least 20 vectors and a limit of 60 iterations (30 from 10
  factors on). The step takes up to four times as long (that cylinder: 67 s of processor time for
  18 s). Under a load that does not buckle the model, as one that pulls on it, ccx runs up to that
  limit (5 to 30 times as long) and writes 0 for the factors it does not find, where the default
  gave wrong numbers; the note says so. A model of solids too small for ccx's default number of
  vectors, where it wrote factors of 0, gets as many as it has equations for. A positive minimum
  eigenvalue (`LANCZOS`) is warned, reduced physics; so is a missing number of factors, on which
  ccx stops; a real count (`4.`) becomes an integer. The `--run` digest warns of factors of 0. New
  check `buckle_data_line`.
* **`*BUCKLE` on 2-D elements.** ccx integrates the brick it expands a `CPE4`, `CPS4`, `CAX4`,
  `CPE8R`, `CPS8R` or `CAX8R` into over half the thickness and mirrors the result; in a
  `*BUCKLE` step it leaves out the mirrored half of the stress stiffness of the step's load
  (`e_c3d.f`), so its factors are exactly twice too high (a column: 513.14; the same column in bricks:
  256.57; on 2.23 and 2.24, with or without a preload). The step's `*CLOAD`, `*DLOAD` and `*DSLOAD`
  values and prescribed displacements are now written twice as large, with a note and a comment
  at each card; the displacements, stresses and reaction forces before the modes are doubled
  too. This goes by the deck as written, so elements that `--approximate` retypes (`CPS4R` to
  `CPS4`) and loads that become others (`*CONNECTOR LOAD`, `*CONNECTOR MOTION`) are in. In a model
  with other elements that take stresses, or where one of the step's loads has no number to
  double (a submodel's values, `*BOUNDARY, FIXED`), nothing is doubled and the step is warned
  instead, reduced physics. Elements without stress of their own do not count: masses, springs, a
  rigid body's, and those that `*MODEL CHANGE` removed in an earlier step. New check
  `buckle_plane_elements`.
* **`*BUCKLE` after a preload that changes the temperatures.** ccx solves the buckling load case with the base state's
  temperatures as a load (`arpackbu.c`), so it adds their thermal strain to the stresses the
  factor scales, on every element type: on a column free to expand 3.15 for 121 after heating by 3
  degrees, 193 after cooling by 0.03 (2.23 and 2.24). Now warned, reduced physics, where the
  temperatures differ from the initial ones, or may (a step that solves for them), and a material
  in use has an `*EXPANSION` other than 0. New check `buckle_heated_preload`.
* **`*FREQUENCY` under the pressure of an `NLGEOM` step warned, reduced physics, on faces off
  the global axes.** Abaqus includes the pressure's load stiffness there, and so does ccx, but
  ccx 2.23 and 2.24 add it exactly twice on every face that is not flat and square to a global
  axis. Probed on solids, shells, plane and axisymmetric elements: turning a model by 30 or
  0.001 degrees changes its frequencies, and a ring at half its buckling pressure has 0.383 of
  the unloaded square of the frequency (closed form 0.495). The warning gives the number of
  such faces; a model whose loaded faces are all square to an axis gets none. For shells and
  membranes it looks at the faces of the solids ccx expands them into, which a neighbour, a
  given normal or a varying thickness can tilt. The way round it: load those faces again on a
  `*DLOAD` card in the ccx deck's `*FREQUENCY` step, with half the numbers of the ccx deck's own
  lines (both lines of a shell's pressure), which changes the load stiffness alone (the ring:
  0.500).
  - **Faces at 45 degrees between y and z that contain the x direction** (one in the middle of a
    quarter pipe along x, say): ccx can divide by zero there, in a model of any size. It stops
    without a message (exit 255: `C3D8R`, `C3D20` and others) or gives wrong frequencies (`C3D8`),
    also where the pressure has ended, and half the pressure is no cure. Warned separately; the y
    coordinates times 1.000001 are the cure.
  - **Large models:** ccx takes a component of a face's area vector as zero below a fixed 1e-10.
    With faces of a few hundred to a thousand length units, some thousands from the origin (a
    building in mm), its rounding error is larger, and it can count the term twice on square faces
    too. Warned as that; a larger length unit is the cure. Faces with one integration point
    (`C3D8R`, `C3D4`, `S4R`, ...) are not affected.
  - **After a `*STEADY STATE DYNAMICS` step** ccx holds that step's pressures alone, so the next
    `*FREQUENCY` step has their load stiffness, or none. Warned where they are not those of the
    `NLGEOM` step; the way round it needs `*DLOAD, OP=NEW`.
  - Elements that `*MODEL CHANGE` has removed do not count. `*MATRIX GENERATE` steps are warned
    too. No card changes. New check `frequency_pressure_stiffness`.
* **Steps after a `*BUCKLE` or `*FREQUENCY` step.** At the end of a `*BUCKLE` step ccx holds the
  displacements of the step's load alone (`arpackbu.c`), so the step after a doubled load starts
  from twice as far: exactly what the load itself, given twice as large, leaves behind. The loads,
  boundary values and temperatures do not carry on. Measured on ccx 2.23 and 2.24 on cantilevers,
  against the same deck without the `*BUCKLE` step: a `*STATIC` step with `NLGEOM` ends within 0.2
  % where the buckling load moved the tip by up to a tenth of the length; from a fifth on it can
  stop with 'too many cutbacks' or end off (5.9 % in a step of one increment that holds a
  preload), and so it can after a small buckling load under a strong pressure that turns with the
  surface. A boundary condition of a node that was free ramps from there as well, a new support
  too, so every increment but the last is wrong (-0.0062 for -0.0005, and 0.570 for 0.0054, in the
  first of four), unless it has an `*AMPLITUDE`. Such steps (`*STATIC`, `*VISCO` and (un)coupled
  temperature-displacement, every element type) are now warned of; with such a boundary condition,
  or in a model with contact, also reduced physics. A coupled step without `NLGEOM` is warned of
  only for these two. For `*DYNAMIC` and perturbation `*FREQUENCY` and `*BUCKLE` steps after a
  `*BUCKLE` step, which were warned of before, a note says that a doubled load puts them farther
  off. A `*STATIC` or `*VISCO` step without `NLGEOM` has another problem, after a `*FREQUENCY`
  step too: ccx iterates it for a contact pair or a nonlinear material only until such a step
  (`frequencys.f`, `buckles.f`), then solves it linearly. It is right to the last digit with
  elastic materials and no contact. A tip pushed against a block that stops it at 0.050 ends at
  0.097; a `*HYPERELASTIC` or `*HYPERFOAM` material keeps its initial stiffness (0.0138 for
  0.0044); with a `*DEFORMATION PLASTICITY`, `*MOHR COULOMB` or `*USER MATERIAL` ccx crashes, with
  the first two in a `*BUCKLE` step already. Now warned, reduced physics, up to the next step that
  brings the iterations back (`NLGEOM`, `*DYNAMIC`, heat transfer or (un)coupled); with `NLGEOM`
  on the step the results are right again after a `*FREQUENCY` step, but after a `*BUCKLE` step
  only where its load is small, as above. No converted card changes. New checks
  `buckle_later_steps` and `lost_iterations`.
* **`*BOUNDARY` values in `*MODAL DYNAMIC` and `*FREQUENCY` steps are written as 0.** Abaqus ignores a nonzero
  displacement or acceleration given as a boundary condition in a modal step, as in mode-based `*STEADY STATE
  DYNAMICS`: supports move only through `*BASE MOTION`. It ignores the magnitude in a `*FREQUENCY` step too and holds
  the DOF. ccx 2.23 and 2.24 move the node in the modal step, without a message, also by a value given in the
  `*FREQUENCY` step before it: the end of a solid bar that Abaqus holds went to the prescribed 0.01, and a
  steady-state step answered to the support's motion instead of its force. The DOF is now held at 0, with a warning.
  So is one of a `*BOUNDARY, FIXED` in these two steps and in a `*STEADY STATE DYNAMICS` step: ccx takes the
  displacement at the end of an earlier step for its value.
  The frequencies do not change, and the static steps before and after keep their values.
* **A `*BASE MOTION` ends with its step.** Abaqus holds the supports again in the next step. In ccx 2.23 and 2.24 the
  base motion leaves three things behind on every boundary condition of its direction, without a message:
  * the value of the last general step comes back: a bar's end that a static step had pushed by 0.01 moved by 0.01
    again in a steady-state step after the one with the base motion, and a `*BUCKLE` step took such a value for a load
    (a rigid end moved by 0.03 before: a factor of 2.69 for 1203). A support given only later comes back to where its
    node was, after a `*BUCKLE` or `*MODAL DYNAMIC` step too. The boundary conditions ccx adds for rigid bodies,
    couplings, `*MPC` constraints and corners of shells and beams have such values as well: after an `NLGEOM` step
    they come back with what its last iteration still missed of the rotations, and a `*BUCKLE` step takes that for a
    load too (a folded shell: a factor 3 % off; a rigid end: 3.6 %);
  * after an acceleration, the default type, the supports take no new value and `OP=NEW` does not release them: a
    static step to 0.03 stayed at 0.01, and a `*FREQUENCY` step without a support still held it (58.96 Hz for 38.26).
    A later steady-state step from 0 Hz gives NaN where a value comes back. And `OP=NEW` with the same supports puts
    them in another order than the last `*FREQUENCY` step had them in: a later base motion, of either type and in any
    direction, moves the model by the wrong columns of that step's matrices (the bar of
    `ssd_after_base_bar_reordered_acceleration` moved by 68.8 for 38.2);
  * on a `TIME=TOTAL TIME` amplitude the base goes on moving, in static steps too, until an `OP=NEW` removes the
    supports.

  A prescribed rotation belongs to the direction ccx holds it in: DOF 1 for a beam's, whatever its axis; DOF 1-3 for
  one about x, y, z at a corner of shells or beams and at the reference node of a coupling or rigid body. A shell's is
  set anew in each step.

  Where one of these would act, the later step now ends it:
  * a `*BUCKLE` step, a steady-state step and a `*MODAL DYNAMIC` step get the displaced supports at 0 (not a
    `*MODAL DYNAMIC` step right after a general one, which goes on from that step's state, nor in a direction in which
    conditions ccx adds itself go on moving: they would move against these supports);
  * after an acceleration, where a value would come back, a static or `*FREQUENCY` step changes or releases a support, or
    the `OP=NEW` of a static or `*BUCKLE` step would spoil a base motion that follows before the next `*FREQUENCY` step,
    the step starts with a base motion of 0, which also makes the supports ordinary ones again. Before a step with mass
    and with direct modal damping in a `HARMONIC=NO` step, where ccx takes a base motion of 0 for a motion too, the
    supports follow at 0. A `*FREQUENCY` step with `OP=NEW` before that step gets the base motion of 0 instead where the
    step itself would be too late: that `*FREQUENCY` step stores its matrices with the supports in the new order;
  * the conditions ccx adds for membranes go on moving on a `TIME=TOTAL TIME` amplitude too, and an `NLGEOM` step
    started from that (a folded sheet: wrong, or no result). A steady-state step, or the general step after a `*BUCKLE`
    step, now starts with a base motion of 0 there;
  * a base motion in one direction leaves the others alone, and the boundary conditions ccx adds itself keep their type.
    They get a base motion of 0 only in a steady-state step after an `NLGEOM` step and a base motion in that direction,
    which holds them still (a rigid end after a large rotation: 1 % off without it; a folded shell in a `HARMONIC=NO`
    step with Rayleigh damping: 0.2 %);
  * after a base motion given as a displacement, `OP=NEW` would take rigid bodies, couplings, `*MPC` constraints, trusses
    and corners of shells and beams apart, as the conditions ccx holds them with have become ordinary ones. A
    steady-state step from above 0 Hz right before such a `*FREQUENCY` or `*STATIC` step now starts with an
    acceleration of 0, which protects them, where the step gives the supports of that direction as they are. It stands
    next to a base motion of that step's own in another direction as well. The supports keep its type too: a later step
    that gives them a new value or releases them is flagged. For trusses in DOF 2, where ccx can be right without it, it
    is written only where no such step follows before that type can be ended.

  Warned, reduced physics, where ccx has no cure and its result is wrong or can be:
  * `OP=NEW` in such a model after a base motion given as a displacement without that acceleration of 0, or where
    it releases or changes a support in the direction of an acceleration. Plane strain and quadratic plane or
    axisymmetric elements count as such a model in DOF 3; membranes and the other plane ones do not. Trusses count in
    DOF 2: they can then turn freely, and round-off decides whether a static step comes out right. On macOS the
    same small model was right as given, up to 88 times too far with its nodes moved by 1E-9, and up to 3E12 times with
    its trusses in another order;
  * a base motion after an acceleration and an `OP=NEW` that changed the order of the supports, where a base motion of 0
    before that `OP=NEW` would take such a model apart. A `*FREQUENCY` step right before the base motion clears that; an
    `OP=NEW` in the base motion's own step belongs in that `*FREQUENCY` step then;
  * a static or `*BUCKLE` step after an acceleration that gives a support another value or releases it, where a base
    motion of 0 would itself put the supports in another order than a later base motion needs. That is so where the step
    releases a support, and after accelerations in several directions where ccx's own conditions stand behind the deck's
    (plane strain, quadratic plane and axisymmetric elements, trusses, shells, beams, `*MPC` constraints such as rigid
    links). After an acceleration in one direction it can be so too where an `*MPC` card stands between two `*BOUNDARY`
    cards, or behind the model's while step 1 gives further supports. The later base motion is right then, that step is
    not. The same can go for a `*FREQUENCY` step that releases a support, where a later step adds or releases one again or
    gives them in another order, where base motions and steps with `OP=NEW` take turns behind it, or in models with
    trusses, rigid bodies or kinematic couplings: its modes, and the steps that use them, are then those of the model
    with that support held. A `*FREQUENCY` step right before the later base motion clears that;
  * between an acceleration and such an `OP=NEW`: a `*MODAL DYNAMIC` step where a value would come back, a steady-state
    step from 0 Hz, and a static step with new values in that direction;
  * a `*BUCKLE` step after an acceleration, where a value is new or would come back; one after a base motion on a
    `TIME=TOTAL TIME` amplitude that was an acceleration or acts on such a model, which is right only where all of the
    model moves (its supports stay as they are: at 0 they turned a factor of 486.3 into 1053), and after which the
    general steps start from the moved model too and ccx can stop; and one after an
    `NLGEOM` step and then a base motion, in a model with shells or beams with corners, or a rigid body, kinematic
    coupling or `*MPC` BEAM whose reference node may turn, or for a rigid link (`*MPC` LINK) in the direction its two
    nodes lie farthest apart in. A `*FREQUENCY` step right before the `*BUCKLE` step clears the last;
  * a `HARMONIC=NO` steady-state step with direct modal damping in such a model, where a value would come back after an
    acceleration or on a `TIME=TOTAL TIME` amplitude: ccx stops there;
  * new values in a static step after an acceleration in DOF 1 that also has a shell's prescribed rotation, which a
    base motion of 0 would undo.

  Not covered, and not warned about: a base motion after a later `*FREQUENCY` step and an `OP=NEW` that adds or releases
  a support or gives the supports in another order. It is as wrong as in a deck without the earlier base motion, also
  where that motion's acceleration had kept the supports in place and so the later one right.

  A `*MODAL DYNAMIC` step after a steady-state step with a base motion, and a `*DYNAMIC` or transient `*COUPLED
  TEMPERATURE-DISPLACEMENT` step right after one, are flagged as well: ccx starts them from that motion. The same
  holds after a base motion of 0 that ends an earlier step's in a model with rigid bodies, couplings, `*MPC`
  constraints, trusses or corners. After an `NLGEOM` step and a base motion, such a step after a steady-state step can
  start from that step's velocities too, where the last iteration missed more than 1E-10 on a condition ccx adds itself:
  a bar with a rigid end came out right with one load and moved 0.0135 for 0.0074 with another, a folded shell with a
  held edge 64 % too far. Nothing in the deck tells these apart, so all are flagged, except where every body's rotations
  are held; a `*FREQUENCY` step before the step prevents it. For the same reason ccx can stop in a `HARMONIC=NO`
  steady-state step with direct modal damping after an `NLGEOM` step and a base motion: warned, with the same way out.
  The warnings on steps after a base motion name the step's line in the Abaqus deck. New
  checks `ssd_after_base_displacement`, `ssd_after_base_acceleration`, `ssd_after_base_beam_op_new_acceleration`,
  `ssd_after_base_beam_angle_displacement`, `ssd_after_base_beam_angle_acceleration`,
  `ssd_after_base_body_nlgeom_op_new_acceleration`, `ssd_after_base_body_dynamic_displacement`,
  `ssd_after_base_body_op_new_displacement`, `ssd_after_base_body_direct_damping_displacement`,
  `ssd_after_base_body_released_later_displacement`, `ssd_after_base_bar_reordered_acceleration`,
  `ssd_after_base_bar_stored_acceleration`, `ssd_after_base_body_two_directions_acceleration`,
  `ssd_after_base_trusses_op_new_displacement` and
  `ssd_after_base_body_total_time_buckle_displacement`.
* **`*BUCKLE` and `*FREQUENCY, PERTURBATION` steps after a `*MODAL DYNAMIC` step and steady-state steps.** ccx takes the
  end of the `*MODAL DYNAMIC` step for the base state of such a step also when steady-state steps lie between them,
  in decks without a `*BASE MOTION` too (an `S4` strip: a first frequency of 108.7 Hz for 33.46 Hz, a buckling factor
  of 301.5 for 274.1; after a base motion a factor of 0.98 for 330). Like right after a `*MODAL DYNAMIC` step, the
  converter now writes it without `PERTURBATION` where nothing loads the model before, and flags it where something
  does.
* **Springs in a `*BUCKLE` deck warned, reduced physics.** ccx assembles the stiffness matrix a second
  time for the stress stiffness and adds it to the first; it leaves the elastic part of solids out
  of the second, but not that of springs. So `SPRING1`, `SPRING2` and `SPRINGA` count twice, also
  after a preload step and also those written for connectors with elasticity
  (probed on ccx 2.23 and 2.24, a clamped column with a spring of 20 across its top: 434.6, the closed
  form of a spring of 40, 435.4; of 20: 286.8). With half the stiffness written for linear springs the
  factor is right (286.5) where they carry little of the load. Of a `NONLINEAR` spring ccx takes the
  slope of the table at zero twice, of a `SPRINGA` the slope at zero plus the slope at its preload, where
  Abaqus takes the slope at its preload: once a step has loaded it, no factor on the table is right (a
  table that softens: 434.4 as written and 286.4 with half the forces, for 172.8), but a linear spring
  of half the slope at its preload is (172.6). The loads now written twice as large on 2-D elements
  do not change any of this (a `CPE8R` column: 365.0 for 232.3, 231.9 with half the stiffness). A
  `SPRINGA` that carries load is wrong either way:
  the stiffness of its force enters once, unscaled, so a column that props a pin-ended strut buckles at
  127 for 70.8, and the factor times the load falls from 128 to 79 as the load grows to 60. The
  factors come out too high, which is unsafe. Neither fault has an exact form in ccx, so no card
  changes; the warning gives the half stiffness and, for a loaded `SPRINGA`, an `NLGEOM` `*STATIC`
  step on a slightly imperfect model (70.7). Springs without stiffness, those between held nodes, and
  those a `*MODEL CHANGE` removed in the step or before it are not warned of. New check `buckle_springs`.
* **Plane and axisymmetric models: nodes that only springs, dashpots, gaps, connectors or point masses
  use are held out of the plane** where a spring, dashpot, gap or connector is on them. Held by the
  deck in DOFs 1 and 2 (or on in-plane springs), such a node was free in DOF 3 without stiffness: ccx
  exited with 255 and no message, or gave a point mass a 0 Hz mode. The constraint is model data, repeated
  after a `*BOUNDARY, OP=NEW` that would release it, and acts on whichever local axis lies along z
  under a `*TRANSFORM` (none: warned). It does not depend on the order of an element's nodes, also for
  `DASHPOT1`, `DASHPOT2` and springs on a `*TRANSFORM`, for which the converter writes a node of its own. A
  `*TIE` slave on such a spring, silently wrong before where the far end was loose (displacements of
  4e13), is right now. Left as they are: 3-D models, and a spring that leaves the plane or acts in DOF 3.
  ccx still stops where a constraint moves the node or a force pushes it out of the plane: on a
  `*RIGID BODY`, an `*MPC` `BEAM`, `PIN` or `TIE`, the reference node of a `*KINEMATIC` coupling and an
  `*EQUATION` in DOF 3. The converter now warns of
  these before the run and names the DOFs to hold in the Abaqus deck, with which ccx solves (probed); also of a rigid
  body that such an element reaches only through equations. New check `plane_spring_nodes`.
* **The same deck on every version of Python.** From Python 3.12 on, the built-in `sum()` adds floating-point
  numbers with less round-off, so a model converted there could differ in the last digits of its tie weights,
  coupling equations and positions (20 of about 7,000 test decks). The converter now adds the
  same way everywhere. Where it chooses between numbers that are equal but for round-off (the degree of
  freedom an equation eliminates, the nodes that share a group node, the order of an equation's terms), it takes
  the first one in a fixed order, no longer the one whose last digit is larger. Coupling nodes that all lie at one
  place carry no moment, whatever round-off leaves of the distance between them.
* **Report and test tooling.** The first sentence of the 21 most frequent long messages (over
  the 1052 corpus decks) is now 60 to 110 characters long in its usual form; `--brief` also ends
  a sentence before one that starts with `ccx` or with an option. The 38 rarer messages
  that lost the consequence in ccx or the remedy by this (such as `--ccx-version 2.24` or
  `--approximate`) were reordered, so that it is in the first sentence. Over the corpus
  `--brief` now prints 38 % fewer characters of messages. `ABQ2CCX_CORPUS_SOLVE` is read only by
  the tests that run ccx on the corpus: a mistyped value no longer stops
  `tools/corpus_census.py` or the other corpus tests.
  The CI legs with ccx 2.24 pin conda-forge's build number, as those with 2.23 do, so the cached
  environment is always the build named. `Converter.summary()` gives ten more plans as plain data
  (section axes, free reference nodes, distributing couplings, connector helper nodes, ...), and
  the unit tests read those instead of private attributes.

* **Corpus.** `marcello_gori_with_prestress` is recorded as `reduced_physics`: its `*FREQUENCY` step
  follows a pressure step, where ccx counts the pressure's load stiffness twice on the faces that are
  not square to a global axis (flagged since the frequency warning above). Its converted cards are
  unchanged. The corpus now has 180 decks that solve the deck's own physics and 59 that solve with
  reduced physics.

* **Surface-to-surface tie weights as measured on Abaqus 2026.** On each slave face the master's
  displacement is fitted by the slave face's own shape functions (least squares over the face); a
  node takes the mean of its slave faces' values, weighed by the integral of its function on each. On
  linear faces this is the dual mortar form already written. The largest difference of a weight from
  Abaqus', before and now, the same on ccx 2.23 and 2.24:
  * `C3D8` faces, 3 on 2 and 2 on 3: 1.3e-3 and 1.4e-3, unchanged (Abaqus' own integration).
  * `C3D10` faces whose diagonals cross: 0.51, now 0.026.
  * `CPE4` edges, 3 on 2: 0.084, now 5.2e-4.
  * `C3D10` faces, one on two: 0.87, now 0.050; `C3D10` on `C3D8`: 0.32, now 6.4e-3.
  * `C3D20` faces, 3 on 2: 0.19, now 0.010.
  * `CPE8R` edges, 3 on 2: 0.18, now 7.0e-3.
  * `CAX4` edges, 3 on 2: 0.10, now 5.3e-4 (weighed by the radius; 0.020 without it).
  * `C3D4` faces, `C3D20` faces that halve the master's, node to surface, and two tied cubes: to 4e-4,
    unchanged.

  By analogy, since the manual makes no exception and no run decides: faces of other unlike shapes,
  membranes, solid faces that share nodes with shells or membranes, nodes with a `*TRANSFORM`, plane
  stress and quadratic axisymmetric edges. The note on a tie names the case that measured its kind of
  faces, or says that none did. A uniform pull across 24 pairs of element types and meshes is exact
  (0.9 to 9 % off before with quadratic faces, 0.5 to 4.8 % on plane edges). Nodal
  identities, u = u_m, are kept only where the two surfaces have the same faces: `C3D4` and `C3D6` on
  the nodes of `C3D8` faces are averaged (against the merged mesh, which is itself 7.6 % and 11 % off
  a uniform pull there, up to 3 % off). New check `abaqus_tie_rows`; `tie_unlike_shared_nodes`,
  `tie_node_matching`, `tie_2d_faces` and `tie_slave_trimmed` now compare with Abaqus' rule or its
  numbers instead of a merged mesh.

* **Slave faces beyond the master's edge** (`*TIE`, surface to surface; solid, membrane and plane faces).
  Where half or more of a slave face lies within the position tolerance of master faces less than
  30 degrees off, all its nodes are tied, and beyond the edge the fit takes the nearest master face,
  extended; `ADJUST` moves such a node onto that face's plane instead of leaving it. Abaqus 2026, a
  slave moved 0.3 of a face past the edge: 0.5751, 0.1484 and 1.3 at its nodes; before 0.5740, 0.3 and a
  free node, now 0.5740, 0.1530 and 1.3, on ccx 2.23 and 2.24. 60 variations (element types, corners, gaps,
  tilts) reproduce a linear field to 1e-11. A quadratic master face goes on from its value at the edge by
  its corners' functions, a choice, not measured: its own functions grow with the square of the distance,
  to weights of 91 where a slave face lies on ten masters, now 6.6 at most (`C3D8` 5.0). Under load, a
  slave face 0.6 on `C3D20R` masters eight times finer: its edge moves 0.0057, a fine mesh 0.0046, with the
  nodes left free 0.028. Abaqus 2026 with 0.05 to 0.95 of a `C3D8` face beyond the edge: the outer nodes tied
  up to 0.5 and free from 0.6 on, as now. A face less than half on the master ties no node, but Abaqus still
  counts it in the average of its nodes on the master when 0.4 of it lies there, and no longer at 0.2; the
  converter counts it from 0.3 on, a choice. The node beside the edge is then at most 0.017 off Abaqus' in the
  eight runs. Plane and quadratic faces go by analogy; the note counts the free nodes of such faces apart. Two
  master blocks in one surface that meet below a slave face may overlap by up to a thousandth of it, so the
  last digits of their coordinates do not decide (nearest-point weights before where they overlapped by
  1e-7, 5 and 10 % off in two probes; a gap of 1e-7 gave the averaged ones). New check `abaqus_tie_overhang`.

* **A slave node is tied once.** A slave surface tied to two masters, or two slave surfaces that share an
  edge, could tie a node twice, which also tied the two masters to each other there. The nearest master
  now takes the node (the first line's at equal distances), one on which it lies before one that only
  reaches it by a slave face beyond its edge. The order of the cards decides only for a node as near to both,
  such as one on the joint of two blocks: swapping them changed the displacements there by up to 3.4e-3 of
  0.011 (list the blocks as one surface instead). A node within the position tolerance of two masters is
  warned of: by its manual, Abaqus/Standard enforces one of two ties
  whose rows share a master node, not saying which, and stops with an error otherwise. Not measured.
  A row of five `C3D8` on two masters that meet under one of them, the slave face's displacement beside
  the joint: 2.19e-3, with one surface of both masters 1.99e-3, tied twice 2.56e-3.

* **A shell or beam held by its tied edge or end alone is named.** A tie to solids carries translations
  only (by its manual Abaqus ties rotations where both surfaces have them; not measured for an edge), so a
  shell's edge or a beam's end tied to a solid is a hinge. Where nothing else holds the shell or beam, it
  turns about it: ccx ends without an error and with displacements of 5e10 to 1e13. Now a warning with the
  steps and, in a static step, the reduced-physics flag. The nodes that are tied decide, not the slave
  surface (a plate standing on a block, its whole side the slave), and several ties along one line count
  together. The note on a tied edge of shells with a section `OFFSET` no longer says "Exact".

* **Shells tied half their thickness off a solid face.** Abaqus 2026 ties the shell's side: its rows are
  u + theta x d = sum w_i u_i with the averaged weights, the shell's rotation being held by nothing
  else (the root of a tied strip moves by 0.05 times its rotation, to all digits). The converter writes
  these as equations at knot beams. The weights of an `S4` surface, 3 on 2: 0.12 off Abaqus' before,
  1.3e-3 now. A skin on a cantilever against a tied layer of bricks (static, frequency, buckling):
  2 faces on 3 5.4e-3 / 1.7e-2 / 0.12 before, 2.2e-4 / 1.8e-4 / 1.8e-3 now; across a gap 3.8e-2 /
  8.3e-3 / 4.2e-2 and 3.9e-4 / 2.9e-4 / 4.5e-4, on ccx 2.23 and 2.24. ccx's `*TIE` of the shell's face
  stays where it is that same tie to the printed digits (the side touches the master, like meshes: a
  strip tied at its root 2.9e-3 off Abaqus, ccx's `S4` being stiffer in shear), and, flagged as
  before, where ccx mishandles knots: under `NLGEOM`, in explicit decks, before a `*MODAL DYNAMIC` step
  or a `*DYNAMIC` step after another, and for more than 5000 nodes. New check
  `abaqus_tie_shell_side`.
* **Conditions on eliminated degrees of freedom** (Abaqus/Standard decks). Abaqus 2026 solves without a
  `*BOUNDARY` on the first term of an `*EQUATION`, on the first node of an `*MPC` `PIN`, `TIE` or `BEAM`,
  on the translations of a `*TIE`'s slave node with several master nodes, and on the degree of freedom a
  kinematic coupling eliminates ("Boundary conditions are specified on inactive dof"); a slave node with one master node hands its condition on
  to it. The manual says instead that Abaqus stops on slave nodes whose conditions differ.
  * The converter now drops such conditions by default, from each step's cards, with one warning per
    kind of constraint. For kinematic couplings and `*MPC BEAM` this needed `--approximate`; without it
    ccx stopped (`*ERROR in cascade`), or the coupling was rewritten to keep the condition.
  * Along an `ORIENTATION` axis the eliminated degree of freedom is the global one of the axis's
    largest component (measured for one axis turned 30°); a condition on another one stays, as both hold.
  * By analogy, not measured: the temperature of a tied slave node, nodes with a `*TRANSFORM`, shells tied by
    their side.
  * Kept as before: conditions on nodes of a distributing coupling, on `*RIGID BODY` nodes (moved to
    the reference node) and in Abaqus/Explicit decks; a slave node's with one master node, unless the
    master node has one of its own on that degree of freedom.
  * Where the dropped conditions were all that held a part of the model, the warning says so first and
    names the motions that are now free. In a step without inertia the results are flagged as reduced
    physics: ccx ends without an error there, with displacements of up to 1e14 (18 models probed on ccx
    2.23 and 2.24; the 10 static ones named are free there, the 7 others held). By the same rule nothing
    holds the part in Abaqus either; that was not run. Models free to move for other reasons were: Abaqus
    2026 warns of a "numerical singularity" and goes on.
  * A part that rests in contact on an analytical rigid surface is not named: the surface holds it. Nor is one
    held by something the converter does not follow to the ground (a connector or spring to ground, a user
    element, a contact surface it did not convert, `*INERTIA RELIEF`).
  * A slave node counts as following one master node when it lies within a thousandth of a master face of
    it, so coordinates written with 6 to 8 digits, or moved by an instance, do not cost it its condition
    (each of its other master nodes has a weight under 1e-3; the equation keeps those weights). The same
    limit decides which ties are written as nodal identities, u = u_m (1e-4 before). Where Abaqus draws
    this line is not measured.
  * A step whose only load is such a condition has none, in Abaqus too: warned, no longer flagged as
    reduced physics.
  * Reference cases against Abaqus 2026, before and now, on ccx 2.23 and 2.24: `bc_on_dependent`,
    `bc_on_mpc_pin` and `bc_on_mpc_tie` 1.0e-3 and 0; `bc_on_mpc_beam`, on which ccx stopped, 0; `coupling_axis_bc` 1.4e-2 and 7.4e-4; `tie_held_slave_many` 5.0e-3 and 3.7e-5;
    `tie_held_slave_one` 8.1e-4, unchanged. What is left is the element: Abaqus' `C3D8` averages the
    volume change, ccx's does not; an own finite element model with the averaged one gives Abaqus'
    numbers to 6e-7 or better. New check `abaqus_inactive_bc`; `tie_held_slaves`, `review1_couplings_beams`,
    `step_rules`, `t155` and `connector_elements` now expect Abaqus' answer.
  * Of the 1052 corpus decks three change their cards. One, a bracket whose clamp shares 38 nodes with a
    coupling, stopped ccx and solves now on 2.23 and 2.24; the other two keep their results. 181 decks
    now solve the deck's own physics.

## 1.8.1 (November 2026)

### Overview

Ties are the main change: where the converter can, it now decides a tie itself, as Abaqus
does, instead of leaving it to CalculiX's own tie search.

* **Ties the converter decides itself.** A `*TIE` or a tied contact pair between solid parts,
  and a solid part tied to a shell's face, is now written as equations that tie each slave node
  within Abaqus' position tolerance to its nearest master point, the other nodes free, as
  Abaqus does. CalculiX's own tie search is no longer used for them: it could tie an overhang
  beyond the tolerance, tie nodes through a thin part, across a channel or to a wedge's other
  face, mix the tolerances of a deck's ties, drop the tie at a node with a boundary condition,
  and tie both sides of a shell to one face. Ties of shells, membranes and plane elements keep
  their previous forms.
* **Ties across unlike meshes carry a uniform stress exactly.** A tie written as equations now
  averages the master over each slave node's share of the slave surface, Abaqus/Standard's
  default (surface-to-surface) formulation, where Abaqus uses it: a uniform stress or
  temperature gradient across the tie of two unlike meshes comes out exact, where the previous
  weights (and CalculiX's own tie) were up to 4 % off. Explicit decks, `TYPE=NODE TO SURFACE`,
  node-based slaves, tied contact pairs and quadratic faces keep the node-to-surface weights.
* **Shell skins tied to solids by equations too.** A shell surface tied to the face of a solid
  part (a skin on a block, a shell edge standing on a solid face) is now written as equations
  on the shell nodes' translations, like the solid ties: CalculiX's own tie is no longer used
  there, so a boundary condition on a tied shell node no longer drops the tie at that node, and
  the tie no longer joins the deck's other ties in CalculiX's shared search. The answer is the
  merged mesh's, as before; `NO THICKNESS` now moves the shell nodes onto the solid face, as
  Abaqus does. Shell nodes off the solid face, shells with a section offset, shell-to-shell ties
  and heat-transfer or Abaqus/Explicit decks keep their previous forms. A tie whose slave nodes
  all sit on master nodes (triangles on quadrilaterals, say) now ties each to its master node,
  exactly as a merged mesh; the averaged weights were up to 4 % off there.
* **Counts and messages that match what you read.** The numbers of warnings and notes from
  `--json` and `--summary` are now those the report shows (a message repeated at several places
  counts once). **This changes the numbers a script reads:** `counts.warnings` and
  `counts.notes` can be smaller than before; the earlier numbers are in the new keys
  `counts.warning_entries` and `counts.note_entries`. `--help` lists every `--json` key, and three misleading messages are right: a
  gasket section without a material says that the material is what is missing, and a
  distribution table or film property that nothing uses is no longer reported as lost physics.
* **Five small corrections from the reviews of the last release.** A card on a set that ends
  up empty (a part's set naming no node of its instance, say) no longer stops ccx: it is left
  out with a warning, as are a surface and an equation on such a set. A legacy kinematic
  coupling beside a `*COUPLING` on the same reference node now moves as one body, as in Abaqus.
  The report now says where reaction forces printed at a node held on a tie, equation or MPC
  miss part of the force, and warns where a held tie slave node leaves ccx's model without that
  tie in the held direction. A false warning on connectors held by a connector to ground is
  gone, and a Johnson-Cook damage card beside a contact interaction no longer stops ccx 2.23.
* **Upgrading from 1.8.0.** Results change, on purpose, for decks with a `*TIE` or a tied
  contact pair on solid parts or of a shell skin on a solid: the tie is written as equations
  (the converted deck is larger), and across unlike meshes its weights are the
  surface-to-surface ones. The warning and note counts in `--json` and `--summary` have a
  new meaning (see above).

### Details

* **Shell slaves on solid faces as equations** — `_tie_equation_plan` takes a slave of
  conventional shells' nodes (`_shell_tie_nodes`: every element at a node a conventional shell
  of a read thickness without a section `OFFSET`; the master's own nodes are not tied and not
  looked at) on a master of solid faces in a mechanical Abaqus/Standard deck, the slave nodes no
  knots: rows on DOFs 1-3 only (a solid master has no rotations, so Abaqus ties none), with the
  surface-to-surface weights on linear `SPOS` / `SNEG` faces, node to surface on shell edges
  (noted as such), node-based slaves and tied pairs. Distances are Abaqus': from the shell's
  side (half the thickness off the node) unless `NO THICKNESS` or a node-based slave; a node on
  the face (within a thousandth of the thickness) is tied, one within the tolerance but off the
  face keeps the line on `_shell_tie_slave` (Abaqus ties it through a rigid offset: warned there,
  as before), as does `ADJUST=NO` with such a node; with `NO THICKNESS` the nodes within the
  tolerance are moved onto the face and tied. A line that ties no node warns with the distance
  from the shell's side. 100,000 shell slave nodes on an unlike mesh convert in about 56 s of
  CPU time (node to surface 20 s; the previous `*TIE` 10 s). Validate `tie_shell_skin_equations` (an `S4` skin on a `C3D8`
  cantilever against the merged mesh: static, a BC on slave DOFs, frequency, NLGEOM with a 30°
  turn of the fixed end).
* **Node-matching ties** — `_tie_equation_plan`: a tie line every tied slave node of which lies
  within 1e-4 of the typical master facet diagonal of a master node is written as the nodal
  identities u_s = u_m (the node moved onto it unless `ADJUST=NO`), whatever the face shapes, noted
  "matching nodes"; a partly matching line keeps its weights. The surface-to-surface weights of
  triangles on quadrilaterals smeared such a node over the face (against the merged mesh: an `S3`
  skin on `C3D8` faces 3.5e-3 off in static, 4.5e-2 in frequency; `C3D4` / `C3D6` on `C3D8` 9.9e-3 /
  6.6e-3 static, 3.4e-2 / 3.8e-2 frequency); now 0. Validate `tie_node_matching`.
* **Nearest master points far from the origin** — `face_nearest`'s Newton iteration took a step
  of 1e-13 of the face as converged, but where the coordinates are some 500 times the face size
  or more its last steps are roundoff above that, so a third of such points fell back to the
  nearest edge point: a tie row (unreleased equation ties above) at the wrong point, or a node
  left untied. A step of 1e-9 of the face now counts as converged, and is applied (a point of the
  face is found to roundoff); an iteration that does not converge offers its last point, if on
  the face, beside the edges' nearest points: the nearest is taken. Unit tests
  `test_face_nearest_far_from_the_origin`, `test_face_nearest_applies_its_last_newton_step`.
* **Surface-to-surface tie weights** — `_mortar_weights` (dual mortar): per linear slave face the
  master faces facing it are projected onto its plane, clipped (`clip_convex`) and integrated
  (`polygon_points`, a degree-4 rule on a fan of triangles; `face_natural_2d`), giving
  u_s = Σ (∫ψ_s N_m / ∫ψ_s) u_m with ψ the slave face's dual basis, M and D integrated at the same
  points as the numerators (each row reproduces a linear field on any linear face); ADJUST moves
  such a node onto the point its row reproduces, unless that point lies farther than a quarter of
  the position tolerance from the master (a slave coarser than its curved master): then node to
  surface. A note where the slave's facets are more than 1.5 times the master's (Abaqus advises
  the finer surface as the slave; the surface-to-surface tie is softer there). Applied on linear faces of an Abaqus/Standard deck without `TYPE=NODE TO
  SURFACE` (a tied pair only with `TYPE=SURFACE TO SURFACE`); per slave node, node to surface
  where its projection along the slave normal misses the master (as Abaqus) or its share of the
  slave surface lies partly off it; counted in the tie's note. The tied nodes and ADJUST are
  unchanged. Validate `tie_s2s_weights` (patch tests through and along the interface, a strip, a
  quarter tube); `tie_equations_nearest` checks the nearest-point rows with `TYPE=NODE TO
  SURFACE` and the default weights within 1e-3 of them. 100,000 slave nodes on unlike meshes:
  35 s, the deck about 1.5 times the node-to-surface one.
* **Ties as equations** — a planner (`_plan_tie_equations`, `_tie_equation_plan`) takes every
  `*TIE` line and tied `*CONTACT PAIR` line on solid elements (and a solid slave on a shell
  master's sides) and writes per slave node within the tolerance (given; Abaqus' default; a
  pair's `ADJUST`) one row per tied DOF to its nearest master point (`face_nearest`: Newton on
  3-, 4-, 6- and 8-node faces, the face's edges where the point lies beyond it): u = Σ N_i u_i,
  the temperature too where a step solves for it, a shell master through θ × d at knot beams;
  the node moved onto the point unless `ADJUST=NO`; faces between two solid elements left out;
  a held slave DOF settled by moving the dependent (Abaqus moves such a BC to the master), a
  row whose BCs it cannot satisfy left out and warned as an overconstraint; slave nodes tied by
  their distance to the closest master point alone, as Abaqus does; one note per line with the
  counts and the tolerance (a warning where it ties no node), no reduced-physics flag. Lines the
  rows cannot carry (shell, membrane and plane slaves, `TIED NSET`, `ADJUST=NO` with a gap in an
  `NLGEOM` deck, a tied node with a `*TRANSFORM`, a node of a `*RIGID BODY` or kinematic
  coupling, a slave node within a shell master, an Abaqus/Explicit deck with a shell master) keep the previous `*TIE` and its rules,
  pooled with the deck's other `*TIE` cards only. 100,000 slave nodes on one tie convert in about
  14 s. Validate: `tie_equations_nearest` (the shapes where ccx's search mis-tied, against an
  independent nearest-point projection, and a soft shell master's closed-form slide) and
  `tie_equation_procedures` (merged-mesh twins in frequency, buckling, implicit and explicit
  dynamics, heat transfer, coupled steps). `docs/compatibility.md`: the node-to-surface
  weights' patch-test error on unlike meshes (4.1 %, as ccx's tie).

* **Report counts, `--json` keys, three messages, test and CI fixes** — `--json`'s
  `counts.warnings` / `notes` and the `--summary` column `warnings` count the report's messages
  as listed (`Report.counts()`, the numbers of its head: 45 notes, not 52, on
  `examples/shaker_assembly.inp`). The former numbers, one per element of `entries`, are
  `counts.warning_entries` / `note_entries`; `Report.n_warnings` / `n_notes` still count
  entries. `--help`'s list of keys is made from `JSON_KEYS` (it lacked
  `reduced_physics_ccx_223`, `ccx_223_defects`, `needs_ccx_224` and `ccx_target`), and a unit
  test fails on a written key that it or the user guide lacks. A `*GASKET SECTION` or
  `*COHESIVE SECTION` without an `ELSET` or a `MATERIAL` says which is missing and that ccx
  stops on the elements, which get no section from it (a gasket section with `ELSET` and
  `BEHAVIOR` was told it had "no ELSET/MATERIAL"). A `*DISTRIBUTION TABLE` that no
  `*DISTRIBUTION` names, and a `*FILM PROPERTY` that no `*FILM`, `*SFILM` or `*CFILM` line
  names, are notes: still commented out, but no reduced physics and not among the commented
  cards. `validate_with_ccx.py`: `dynamic_from_stressed_state` measures the defect
  `reduced_dynamic`; `--bugs` exits 1 where a check crashes, and names it.
  `ABQ2CCX_CORPUS_SOLVE` takes `1`, `0` or nothing; any other value is an error. The CI cache
  key of each CalculiX environment holds its spec. `docs/generate_reference.py` writes the
  README's number of checks, and `--check` fails on a wrong one; the keyword reference names
  ccx 2.22 to 2.24.

* **Small correctness follow-ups** — (1) A set that `_emit_set` leaves unwritten because none of
  its labels names a node or element of the converted model (a part's set beyond its
  instance's labels, a `GENERATE` range over no label, an element set of connectors alone) had
  its `*BOUNDARY`, `*CLOAD`, `*DLOAD`, `*TEMPERATURE`, `*INITIAL CONDITIONS`, `*SURFACE` lines and
  its sections, `*TRANSFORM` and output requests written, and ccx 2.23 and 2.24 stopped on the
  undefined set: a final pass (`_empty_set_lines`) leaves those lines and cards out, one warning
  per set saying why it is empty (Abaqus' documentation does not say what Abaqus does there; a
  set the converter made itself gets a note). A `*SURFACE` whose lines all named such sets goes
  too, with every `*TIE` / `*CONTACT PAIR` line, surface load line and card that names it (a
  `*TIE` of a surface without lines made ccx loop without end), and an `*EQUATION` on such a set
  is left out.
  (2) ccx's RF at a held node leaves out what a deck's own `*TIE` (at its master nodes),
  `*EQUATION` or `*MPC` (at either side) carries to it (probed: 0 for (-4, 0, 2)); the warning
  on short reactions now names those nodes where a held DOF is one the constraint uses (a
  tie's or a PIN / TIE MPC's translations one by one, a LINK's along its line), not where
  every term of that DOF is held, nor for MPCs the converter does not write. A
  `*BOUNDARY` on a slave node that the written tie ties (its position tolerance, or ccx's
  default) makes ccx generate no tie equation in the held DOF (`gentiedmpc`; the node's other
  DOFs stay tied), where Abaqus moves the boundary condition onto the master node or stops:
  warned, reduced physics.
  (3) A legacy `*KINEMATIC COUPLING` whose members couple different rotations, beside a
  `*COUPLING` of the same translations on one reference node, stayed two couplings (warned,
  2.35 times |u| off one card): the cards now become one legacy card of every member's DOFs,
  one coupling of the translations with each member's rotations tied on its own (a member
  without listed rotations stays a hinge); exact against one card on ccx 2.23 and 2.24.
  (4) The warning on a connector whose local directions follow a node without rotations of its
  own counts a connector to ground that leaves the node no rotation (an `ALIGN`, a `REVOLUTE`
  with its rotation fixed), and says what it counted. (5) ccx 2.23 counts a
  `*SURFACE INTERACTION` as a material after the deck's own and gave it the Johnson-Cook
  `*DAMAGE INITIATION` card ('no equivalent strain is calculated'): for 2.23 the card is left
  out with the reason, for 2.24 kept and marked as needing 2.24. New validation checks
  `empty_instance_set_cards` and `legacy_coupling_beside_coupling`.
## 1.8.0 (November 2026)

### Overview

This release follows a review of the whole converter against CalculiX 2.24, which came out in
November 2026.

* **CalculiX 2.24 is supported and is the default.** A deck is now written for ccx 2.24 (what
  `conda install calculix` gives since November 2026). **For ccx 2.23, convert with
  `--ccx-version 2.23`**; with `--run` the converter asks the ccx it runs for its version.
  Decks from earlier abq2ccx versions went wrong on ccx 2.24 without a message in two common
  cases, both repaired: contact with friction ran frictionless, and rubber materials with a
  zero D2 or D3 (the usual Abaqus Yeoh card) stopped ccx. A deck written for 2.23 is warned
  where 2.23 computes something wrongly that 2.24 computes right, and the report says how many
  such items ccx 2.24 would not have.
* **More correct answers.** Many conversions ran in ccx but gave another answer than Abaqus,
  most of them without a message; they now give Abaqus' answer, or the report says what
  differs. Among them: decks read other than Abaqus reads them (a comment after a blank data
  line, non-ASCII names, a part's generated set reaching into the next instance); rotational
  springs, and equations on the rotations of shell and beam nodes, which ccx ignored;
  kinematic couplings that share a reference node; shells with an offset on solid faces; ties
  on plane and axisymmetric elements; ties without a tolerance, as Abaqus/CAE writes them;
  Abaqus/Explicit contact pairs, whose surfaces ccx took the other way round; contact that sank
  in because ccx takes its stiffness from the deck's first material; material data that ccx
  reads in another order; `Z RECTANGULAR` orientations; and eigenfrequency cards written for
  another eigensolver.
* **Fewer ccx failures.** Many kinds of input on which ccx stopped, crashed or ran without end
  now convert to a deck that runs, or are left out with the reason: point masses held only by
  constraints, heat transfer steps beside frequency or buckling steps, contact enforcement
  options, tied pairs that share nodes, spherical orientations and more. Faulty input that
  ended the converter itself in an internal error now gives a deck or a message.
* **Honest labels.** More cases in which ccx solves a weaker model than the deck describes are
  marked as reduced physics, and several marks that were wrong on exact conversions are gone.
  `--strict` therefore fails on some decks it passed before, and passes others it failed.
* **Reaction forces.** Where the converter ties extra nodes to a support (layered solids,
  incompatible-mode plane elements and others), the printed reaction total is now the full
  reaction. Where ccx itself leaves part of a reaction out, the deck is warned.
* **Easier to use.** The report gives its messages in one order on the terminal, in the `.log`
  and in the deck's header, gives a repeated message once, and `--brief` shortens it. The
  converter no longer overwrites a file it did not write, and reports a misspelled keyword with
  a suggestion. Some exit codes changed, which matters for scripts: see "Safer command line"
  below.
* **Faster on large models.** Wide set ranges, thousands of springs or connectors, many load
  lines and many materials convert in about a second where they took up to half a minute.
* **Tested on both ccx versions.** The validation suite (157 checks) and the continuous tests
  run on ccx 2.23 and on ccx 2.24. Of the 1052 public Abaqus decks the tests use, the 467 that
  are run in ccx give the same outcome on both versions: 246 solve (181 of them the deck's own
  physics, as before) and 221 mesh-only decks are accepted. One deck that failed on ccx 2.24
  with 1.7.0, because its friction was lost, solves again.
* **Upgrading from 1.7.0.** Results change for some decks, on purpose: the deck is written for
  ccx 2.24 unless `--ccx-version 2.23` is given; contact whose stiffness ccx took from a soft
  or converter-made first material is stiffer; a tie may now carry Abaqus' default tolerance;
  the two surfaces of an Abaqus/Explicit contact pair may be written the other way round; and
  constraints on shell and beam rotations that ccx ignored now act.

### Changes by area

The same changes in more words, grouped; each bullet is one change as it was made.

#### Using the converter

* **CalculiX 2.24 is the default.** ccx 2.24 (what `conda install calculix` gives since November
  2026) is now supported, and the converter writes for it unless told otherwise. **On ccx 2.23,
  convert with `--ccx-version 2.23`.** A deck written for 2.24 marks the few cards that 2.23
  handles differently with a `** abq2ccx: needs ccx 2.24` line and the report lists them, but
  ccx 2.23 runs them to other results without an error, and the deck lacks the warnings about
  2.23's own defects. With `--run` the converter asks the ccx for its version and writes for
  that one; it also finds upstream's `ccx_2.24` / `ccx_2.23` on `PATH`, says which ccx it runs,
  and warns, naming those cards, when the ccx is older than the version the deck was written
  for. The deck's header, the report's first line and `--json` say which version that is.
* **Safer command line.** The converter no longer overwrites a file it did not write (with
  `-o`, or two inputs writing one output name), no longer converts its own output again, and
  reports a misspelled keyword such as `*BOUNDRY` as unknown (with a suggestion). Another
  program's `<output>.log` and `<output>.ccx.log` are kept too, `-o -` is refused, and a
  Fortran comment such as `*STEP, uses` no longer ends a `*USER SUBROUTINE`'s source (a line
  read so that names a card is warned). Scripts:
  a failed ccx run now exits with 5 (was 1), a model without a node or an unmatched file pattern
  with 1, and `--json` adds `exit_code`, the run's error and unmatched or skipped inputs. The
  full list is below.
* **Python API.** `convert_text` writes no temporary file (it works in a read-only folder and
  gives the same text each time), and `max_ply_elements` and `result.reduced_physics` are new.
* **A report that is easier to read.** The terminal, the `.log` and the converted deck's header
  now give the messages in the same order: what ccx solves differently first, then the
  warnings, then the notes. A message that applies at several places is given once, with the
  places listed. `--brief` shows each message's first sentence only. The ten long messages that
  converted decks print most are short now, with a link to the evidence in the documentation.
  Some exact conversions are no longer marked as reduced physics or warned, so `--strict` no
  longer fails on them: a velocity boundary condition on a node with local axes, a `C3D8T`
  element, a spring between two corners of a shell edge, and connector behaviours the
  connectors carry.
* **Terminal report on Windows.** The report's lines no longer reach the terminal's last column,
  where Windows Terminal lost the line break after them, so the next line ran on from them; the
  report is wrapped to the width of the terminal it is shown in.
* **Clearer reports.** Rotation lines of a kinematic coupling on solid nodes (what Abaqus/CAE
  writes for a partial DOF selection) no longer raise a false "rotations are NOT coupled"
  warning. Connectors without a section, sections without connectors, an undefined connector
  behaviour and a behaviour on a `LINK` connector's rotations are now warned instead of
  dropped silently. A spring connector between nodes without rotations under NLGEOM is now
  written instead of commented out.
* **Faster on large models.** Very wide set ranges (`1, 9999999` for "all nodes"), thousands of
  springs, dashpots or connectors, many distributed load lines, large coupling constraints and
  many materials now convert in about a second or less where they took up to half a minute, and
  wide ranges no longer need gigabytes of memory. A Python program that converts many decks no
  longer keeps memory after each. Gaps in a `GENERATE` range are now a note, not a warning, and
  labels in a range that name nothing no longer reach the conversion: a `*TIE`, `*NFILL`,
  `*EQUATION` or initial condition on such a set acts on, and warns of, the existing ones only.
  `*ELCOPY` now copies its set once, as Abaqus: a copy whose number the set also named was
  copied again. Copies that replace existing elements are warned.

#### CalculiX 2.24 and 2.23

* **Friction was lost on ccx 2.24.** With earlier versions of abq2ccx, every contact with
  `*FRICTION` ran frictionless on ccx 2.24, without a message: the converter left the stick
  slope to ccx, and 2.24 no longer fills one in. The slope is now written, the value ccx 2.23
  used, so results on 2.23 do not change and 2.24 gives the same.
* **Hyperelastic materials with a zero D2 or D3** (the usual Abaqus Yeoh card, and Ogden or
  polynomial forms of order 2 or 3) stopped ccx 2.24. Such a D is now written as 1e30, so its
  term vanishes as in Abaqus. On ccx 2.23 this changes results: 2.23 put a stiffer default in
  its place (a Yeoh cube squeezed 20 % without lateral room: stress -68.9 before, -40.7 now,
  the closed form's value).
* **More ccx 2.24 fixes.** Loads, temperatures and initial conditions on nodes the model lacks
  are left out with a warning (ccx 2.24 stops on them); `*EXPANSION, TYPE=SHORT FIBER` is
  commented out (2.24 stops on it); `*INITIAL CONDITIONS, TYPE=SOLUTION` with more than 6 state
  variables is written in the layout ccx reads (no ccx read the old one; ccx 2.23 still reads
  only 6 per point, warned); explicit output intervals use 2.24's stable increments when
  writing for 2.24; `--run` names a diverged step that ccx 2.24 ends without an error line.
* **Contact that was soft and barely held on ccx 2.23 either.** ccx takes a contact's default
  stiffness (Abaqus' "hard" contact) and its friction stick slope from the first constant of
  the deck's first material, whichever that is. Where that is a material the converter adds
  (the soft one of the knot beams for rigid couplings), has no stiffness, or is below 1 % of the
  bodies in contact, the surfaces sank into each other and slid far before friction held.
  Both are now taken from the softest body in contact there, giving what ccx gives with that
  material first, with a note giving the old values; results on ccx 2.23 change for such decks
  (3 of the corpus decks).
* **Messages true for ccx 2.24.** Writing for ccx 2.24 (now the default), the converter no
  longer warns about ccx 2.23 bugs that 2.24 fixed, and no longer marks such decks as reduced
  physics: thermal expansion in turned material axes under NLGEOM, `*BOUNDARY, FIXED` on nodes
  with a local coordinate system, a `*HYPERFOAM` with N=1, and the Abaqus-UMAT interface's
  missing start-of-increment stretch. `*DAMAGE INITIATION` is kept on each material for 2.24,
  which reads it there (2.23 gave every card to the last material). One case is newly flagged
  for 2.24: a rigid coupling of some translations on a shell or beam reference node, which 2.23
  refused and 2.24 runs without coupling it reliably. Results for 2.23 do not change.
* **What ccx 2.24 can do is used, and its own defect is warned.** Writing for ccx 2.24, now the
  default, accelerations are written in dynamic steps of models with penalty contact (ccx 2.23
  wrote none). Warned:
  dynamics on models made only of reduced-integration shells, plane elements or B31R beams,
  whose results ccx 2.24 makes depend on unrelated memory (upstream's build and conda-forge's
  alike). Writing for 2.23 (`--ccx-version 2.23`), Johnson-Cook plasticity on shells and beam
  normals are warned: 2.23 stops on them.
* **Clearer warnings for ccx 2.24 as conda-forge builds it.** A model whose dynamic step follows
  another step and moves a beam node or a knot is warned that ccx may crash at that step's start
  (a ccx defect: at random, in one to two of five probed runs on macOS and in every probed run
  of conda-forge's 2.24 on Linux and Windows). A
  face-to-face contact with a tabular pressure-overclosure curve is no longer flagged for ccx
  2.24, which conda-forge's build reads correctly.
* **ccx 2.23 defects that 2.24 fixes are now flagged.** Written for ccx 2.23, a deck is warned
  and marked as reduced physics where 2.23 computes it wrongly and 2.24 right: implicit dynamics
  that starts from a loaded state on reduced-integration elements, explicit dynamics on S4, B31
  and C3D8I elements, heat conduction in reduced-integration elements, surface-to-surface contact on
  quadratic faces, two modal-step cases, user materials under a local orientation at large
  strain, temperature-dependent foams and `*TEMPERATURE, OP=NEW` after an amplitude. The report
  ends with how many of its reduced-physics items ccx 2.24 would not have (`--json` lists them),
  so the choice of ccx version is visible per deck.

#### More correct answers: reading the deck

* **Deck reading.** Several decks were read other than Abaqus reads them, some without a word:
  a comment after a blank data line lost the blank (a beam then took its section points as its n1
  direction, so deflections came out wrong), a UTF-8 byte-order mark or UTF-16 text destroyed the first
  card or the whole deck, non-ASCII names merged, an element whose line goes on lost nodes, a
  `*PARAMETER` division of integers kept the fraction, and a part's `GENERATE` set reaching past
  its labels took the next instance's nodes, so loads and BCs acted there. These now read as in
  Abaqus; a few other slips are warned (a parameter given twice, an `*NGEN` increment that misses
  the end node, a zero-length `*INSTANCE` rotation axis, a model with no free DOF).

#### More correct answers: constraints, couplings and ties

* **More correct answers.** A kinematic coupling of rotations only (`*KINEMATIC` lines such as
  `4, 6`) on shell or beam nodes now couples them. The line was dropped, so those rotations
  stayed free and a moment or rotation on the reference node reached nothing.
* **More correct answers.** Kinematic couplings on one reference node whose members couple the
  same translations now make one coupling even where the members couple different rotations
  (solid nodes with `1, 3` lines beside shell nodes with `1, 6`, shells of both kinds, or a
  legacy card beside a `*COUPLING`). They became two couplings, which ccx does not move as one
  body: 22 to 30 % off.
* **More correct answers.** `*EQUATION` terms on the rotations of shell and beam nodes now act.
  ccx ignored them without a message: two beams joined by equations on all six DOFs behaved as
  if hinged (deflection 40 instead of 8.75), two shell strips as a mechanism. Two legacy
  `*KINEMATIC COUPLING` cards on one reference node (or one and a `*COUPLING`) that couple the
  same DOFs now move their nodes as one rigid body, as in Abaqus; they were 35 % off.
* **More correct answers.** A shell with a section offset whose nodes are also nodes of a solid
  (a skin merged with a block's face) is now joined to the solid at its reference surface, as in
  Abaqus: ccx joined the shell's midsurface, 11 % off in bending for a skin of a fifth of the
  block's depth, without a message. A `*TIE` with `TIED NSET` now ties exactly the slave nodes
  of that set, as Abaqus does; the parameter was dropped, so every slave node was tied (or,
  beyond ccx's default tolerance, none).
* **More correct answers.** A shell with a section offset tied by its nodes to a solid face (a
  `*TIE` or tied contact pair of an offset skin on a block) is now tied at its reference surface
  and carries loads there, as in Abaqus. Tied by its offset face, a skin's loaded edge stayed
  untied in ccx (twice the block's deflection, or none in a second step), and other offset skins
  were up to 10 % off; now the answers equal the skin merged with the block.
* **More correct answers.** A `*TIE` or tied contact pair whose slave surface is the faces of
  plane or axisymmetric elements now ties them. ccx tied none of those faces' nodes, so the model
  was singular (answers some 1e14 times too large). Such a tie that should carry temperatures, or
  move slave nodes onto the master, is warned and flagged: ccx does neither for these elements.
* **More correct answers.** A `*TIE` without a position tolerance, as Abaqus/CAE writes it, now
  gets Abaqus' default (10 % of the typical master facet size, 5 % node-to-surface). ccx's own is
  10 to 20 times smaller: two blocks 0.01 apart were not tied at all, and the answers were some
  1e12 times too large, without a message. The report counts slave nodes beyond the tolerance,
  which neither code ties. Where ccx would use that tolerance to tie nodes to the wrong face
  (both faces of a thin plate in the master, a wedge, a channel), the tie is written as before,
  without it, and the report says so (reduced physics). In a deck of more than one tie, whose
  master faces ccx searches together, the tolerance is not written; a tie with slave nodes that
  ccx's own default does not reach is reported the same way.
* **Leaner tie output.** Tied contact pairs get the slave-surface trimming that `*TIE` got in
  1.7.0: the same answers without a ccx warning for every slave node away from the master.
* **More correct answers.** Shells joined at a knot (where the converter attaches a small helper
  beam, for example to carry a load in a modal step) are now held against their free twisting
  about the shell's normal in more cases: off the global axes in models with a modal transient
  step, on nodes with a local coordinate system, and where a boundary condition holds them in
  some steps only. Without that hold ccx found spurious buckling factors (0.93 for 3.18), gave
  a plate 0.36 of its deflection, or stopped. Models with a modal transient step whose
  constraints act on such knots are now warned that ccx may crash at random there.
* **More correct answers.** `*BOUNDARY, FIXED` on a translation of a node with a `*TRANSFORM`,
  where earlier loads moved it, now holds the node where the step finds it. ccx held it at the
  wrong value (the global component read as the local one), with a warning.
* **More correct answers.** An `*EQUATION` or a `*TIE` on a node with a `*TRANSFORM` and a
  boundary condition of its own now holds after a later `*BOUNDARY, OP=NEW`. ccx let go of it
  there without a message (a gap of a third of the motion in a test cube).

#### More correct answers: contact

* **More correct answers.** Abaqus/Explicit contact pairs now get the roles Abaqus gives them: a
  rigid or analytical surface the master, a node-based surface the slave, `WEIGHT` as given. The
  line was written as it stood, which ccx reads as slave, master, so a rigid plate named first
  (as Abaqus/CAE writes it) passed through the block it was pushed onto. Pairs Abaqus weights
  both ways are one-way in ccx (warned). `*CONTACT PAIR, OP=DELETE` now removes the pair; it
  added it a second time.

#### More correct answers: springs, dashpots and connectors

* **More correct answers.** Rotational springs (`SPRING1` / `SPRING2` on DOFs 4-6), which ccx
  ignored without a message, now act. A spring on a constrained node (an `*EQUATION`, rigid body
  or coupling) now feels a prescribed displacement on the constraint's other nodes, which ccx's
  linear solve dropped.
* **More correct answers.** A rotational spring (`SPRING1` / `SPRING2` on DOFs 4-6) in a part
  whose instance is rotated now acts about the part's turned axes. It acted about the global axes
  and was flagged (a beam tip 1.7 times too far); on solid nodes it is left out without the flag.
* **More correct answers.** A nonlinear dashpot (`*DASHPOT, NONLINEAR`), which ccx does not
  have, damped with the table's last force as its coefficient (twice too much for a table of
  slope 2 ending at a velocity of 2). It is now a linear dashpot of the table's slope at zero
  velocity: right for a straight table through zero on both sides of it while the velocity
  stays within the table, warned for any other.
* **More correct answers.** A connector spring or dashpot (`*CONNECTOR ELASTICITY` / `DAMPING`)
  turned or moved further than the model's size, in a nonlinear or dynamic step, no longer flips
  its force: a 0.11 rad turn on a 5 cm model came out 1.8 times too large in one direction.

#### More correct answers: loads, boundary conditions and steps

* **More correct answers.** In a static perturbation step with `*LOAD CASE`s after a loaded
  base state, a later load case that holds a node at zero (its base-state position, in Abaqus)
  now holds it there: ccx held it where the previous load case left it (in a test cube, off by
  nearly the load case's whole response). A load case's own output requests no longer carry
  into the later load cases, and a card Abaqus does not allow inside a load case is warned.
* **More correct answers.** In a coupled temperature-displacement analysis, changing a
  concentrated load with `*CLOAD, OP=NEW` (what Abaqus/CAE writes) also removed the
  concentrated heat fluxes in ccx, and a step after a frequency or buckling step lost the heat
  loads: the temperatures fell to their boundary values without a message. They are now given
  again.
* **More correct answers.** A load on a composite continuum shell (written as one solid per
  ply) that a later step gives again now replaces the earlier one, as in Abaqus; ccx got both.
* **`*MODEL CHANGE` on a layered element.** Removing (or adding) a composite element split into
  plies by its number took its first ply only; it now takes every ply (2.6 % off on a two-ply
  strip).
* **More correct answers.** A rotation prescribed on a shell node about two axes at once in a
  geometrically nonlinear step now turns the shell as the rotation vector Abaqus reads it.
  ccx read the same values as other angles: a test strip's turned edge came out 3-7 % off.
* **More correct answers.** A `*FREQUENCY` data line written for the subspace eigensolver
  (number of vectors, iterations) gave wrong frequencies (0.01 Hz for 62,776 Hz), and a Lanczos
  shift point stopped ccx: ccx reads other fields there. Only the fields ccx reads are written
  now. A lower frequency bound, which makes ccx list fewer modes than Abaqus, is warned.

#### More correct answers: materials and orientations

* **More correct answers.** A model whose elastic, density or expansion data depend on
  temperature, without initial temperatures, is now read at temperature 0 as in Abaqus: ccx
  took the data's first row (a test cube came out twice as soft), without a message.
* **More correct answers.** Some material data reached ccx in a form it reads differently,
  without a message; they are now written as ccx reads them:
  - An anisotropic heat conductivity (`*CONDUCTIVITY, TYPE=ANISO`): ccx reads its constants in
    another order, so heat flowed along the wrong directions.
  - A two-term Ogden or polynomial rubber written `N=2, OGDEN`: ccx ran it as a one-term one.
  - Johnson-Cook materials whose names agree in their first nine characters, such as Abaqus/CAE's
    `Material-1` and `Material-2`: ccx gave them all the first one's data, so all but the first
    are renamed.
  - Creep and hyperelastic data that depend on field variables: they are now read at the field's
    value, as other material data are.
* **More correct answers.** An `*ORIENTATION` with `SYSTEM=Z RECTANGULAR` now gives the axes it
  defines. ccx read its points as a rectangular system's, so the material had other axes without
  a message (an orthotropic block moved 0.4 times as far as it should). A cylindrical system
  turned by an additional rotation keeps the turn on solids; it was dropped.

#### Output and reaction forces

* **Output that matches Abaqus'.** History node output at nodes with a local coordinate system is
  printed in global axes, as Abaqus prints it. Beam section forces (`SF`, `SM`), the reaction flux
  `RFL`, `COORD` and an Abaqus `*SECTION PRINT` now reach ccx; rotations and moments at a rigid
  body's reference point are printed from the node that carries them. Abaqus variables that only
  share their first four letters with a ccx label (`PEEQT`, `MAXECRT`) are no longer printed as
  that other quantity, and `*RESTART, READ` says what it needs.
* **Reaction forces at supports the converter ties extra nodes to.** Where the converter gives a
  node copies tied to it (`CPS4I` / `CPE4I` slabs, composite elements split into plies, a truss
  end moved off a beam node, embedded elements, quadratic membranes), ccx's reaction at that
  node left out the copies' share: a `CPS4I` edge printed half its reaction, a layered solid's
  support a wrong total. A `*NODE PRINT` of RF over a node set now prints those copies with the
  set, so its total is the applied load; where a copy is tied to nodes outside the set too, or a
  spring or connector acts through a helper node, the converter says the total is short.

#### Fewer failures (ccx and the converter)

* **Fewer ccx failures.** Fourteen kinds of Abaqus input on which ccx stopped or crashed, with
  no word from the converter, now convert or are commented out with the reason: rate-dependent
  yield other than Johnson-Cook, trusses without an area, `*NORMAL` lines naming sets, combined
  and cutting-plane surfaces and beam-end surface labels, `*STEP, PERTURBATION, NLGEOM`, welded
  or beam connectors between B21 beams, Marlow and user hyperelasticity, rotary inertia off a
  rigid body, step data before the first step, collapsed M3D4 membranes, element types such as
  C3D10I, S4RS and DS4, a film coefficient given as a `*FILM PROPERTY`, a name quoted in one
  place only, and ccx's own `*SUBMODEL, INPUT=`.
* **Fewer ccx failures.** A deck with initial temperatures and a point mass tied by
  `*EQUATION`s, and one with set-based equations on node sets with names such as `E1` or `E2`,
  no longer stop ccx.
* **Fewer ccx failures.** A point mass on a node that only `*EQUATION`s or a `*KINEMATIC
  COUPLING` tie no longer stops ccx.
* **Fewer ccx failures.** A tied contact pair whose slave surface shares nodes with its master
  no longer makes ccx loop without end; the shared nodes stay out of the tie, as Abaqus leaves
  them, as for a `*TIE`.
* **Fewer ccx failures.** A `*GAP CONDUCTANCE` written before its interaction's `*SURFACE
  BEHAVIOR` no longer stops ccx: it is written after it.
* **Fewer ccx failures.** A model with a heat transfer step whose other steps are only
  frequency, buckling or modal steps no longer stops ccx where shells or beams carry a moment
  or a rotation constraint, and plane, membrane and truss models no longer get frequencies
  near zero without a message: ccx set such a run up as heat transfer alone, with no rotations
  at the shell and beam joints and without the ties it builds those elements with. A heat
  transfer step is no longer taken for one that turns those joints, so such models are no
  longer flagged for it.
* **Fewer ccx failures.** A model with a static step and then a heat transfer step, and no
  initial temperatures, no longer crashes ccx in the heat step. Shell or beam models with
  rotation constraints or moments, where ccx still stops in such a heat step after a linear
  step, are now warned.
* **Fewer ccx failures.** `*SURFACE BEHAVIOR` with `PENALTY`, `AUGMENTED LAGRANGE`, `DIRECT`, `NO
  SEPARATION` or `PRESSURE-OVERCLOSURE=SCALE FACTOR` (hard contact in Abaqus), and a
  surface-to-surface contact pair with a node-based slave, no longer stop ccx. A deck whose
  contact pairs are of two types is warned: ccx uses the last card's type for all of them.
* **Fewer ccx failures.** A spherical orientation on solids whose material depends on its axes,
  and an orientation whose additional rotation angle is a `*DISTRIBUTION`, no longer stop ccx:
  each element gets the axes at its centre, as Abaqus takes them. An orientation that an Abaqus
  user subroutine defines (`SYSTEM=USER`), which ccx cannot call, is commented out and flagged
  where the material depends on it. A `*TRANSFORM` that Abaqus would reject (no node set, or no
  data line) is commented out with a warning; ccx stopped on it.
* **No more crashes on faulty input.** Inputs that ended the converter in an internal error now
  give a deck or a message: a `JOIN`, `HINGE` or `CARTESIAN` connector section before a `BEAM`
  or `WELD` one, an `*EQUATION` with a zero coefficient, and numbers such as `1e400` or `nan`
  where a count, coordinate or angle is expected. A deck whose elements name a node it does not
  define is no longer converted (exit code 1): Abaqus stops on it too, and the message names the
  element and the node. If the converter still fails, the message now names the card and line, or
  the pass, so that the deck can be cut down.
* **Review follow-ups.** Inputs on which ccx stopped now run: a dashpot card whose elements were
  all left out, a composite solid section on an untwisted cylindrical orientation or with layers
  naming another orientation, and the contact laws HERTZ, JKR and SCALE FACTOR (written as hard
  contact; HERTZ and JKR marked as reduced physics). Two inputs that gave wrong answers without
  a word now give the deck's own: a plastic table over temperature in a model without
  temperatures (ccx yielded at the table's first row), and a Mohr-Coulomb material that was not
  the deck's last (ccx gave the Mohr-Coulomb data to another material). Membranes in an explicit
  step and a modal base motion on beams or shells, which ccx gets wrong, are now marked as
  reduced physics, and a mode count that is not a whole number is warned.

#### Honest flags and new warnings

* **Honest flags for weaker physics.** The converter now says so where ccx runs a model with
  weaker physics than the deck's: creeping shells, plastic or creeping continuum shells (ccx
  bends them at 2 points through the thickness), stabilized `*VISCO` and coupled
  temperature-displacement steps (ccx has no stabilization), a strain-free `*MODEL CHANGE, ADD`
  in a step ccx reads as linear (where ccx stops), and `--approximate`'s general contact where
  bodies' faces end flush.
* **Shell strips flagged in linear models too.** An `S8R` strip one element wide is now
  flagged in every model, not only where ccx iterates: its displacements carry a spurious pinch
  through the thickness (up to twice the true largest displacement), and `*BUCKLE` can find
  spurious modes at buckling factors 4-5 times too low; its stresses, reactions and frequencies
  are right. `--approximate` writes such strips as `S8` in every model.
* **Continuum-shell stacks judged by their middle.** A plastic or creeping continuum shell is
  now flagged where the middle of its stack's thickness crosses it: alone through the thickness
  (1.155 times the fully plastic moment) or the middle one of an odd stack (1.017 for 3), not in
  an even stack, nor in two shells bonded by a cohesive layer.
* **Honest flag for nonlinear springs.** A nonlinear spring (`*SPRING, NONLINEAR`) in a static
  step without NLGEOM is now warned: ccx solves such a step linearly and takes the spring's
  initial stiffness (0.6 where 0.7 is right).
* **Honest flags for weaker physics.** A model with truss elements and a heat transfer step is
  now warned where a step depends on the mass (frequency, modal and dynamic steps): ccx runs
  trusses with another mass there (a truss grid's first eigenvalue 2.4 times too high), while
  static results stay exact.
* **Honest flags for weaker physics.** A dropped `*VISCOELASTIC` now says which stiffness ccx
  keeps and how much stiffer Abaqus' instantaneous response is, and is flagged only where that
  changes an answer. A time-hardening creep law that
  counts creep time (`TIME=CREEP`) after a step without creep is warned with the factor on the
  creep strain.
* **New warnings.** Two ccx traps around nodes with a `*TRANSFORM` are now reported: in a
  dynamic step, holding such a node along one of its turned axes after it has started moving
  gives a different motion than in Abaqus (flagged as reduced physics); and in a model with a
  kinematic coupling, ccx stops at a `*BOUNDARY, OP=NEW`.
* **New warning.** In a dynamic step, moving such a node along one of its turned axes by a
  prescribed displacement gives a slightly different motion than in Abaqus (under 1 % in a test
  cube); flagged as reduced physics.
* **New warnings.** Initial velocities with a modal dynamic step (ccx starts it at rest when the
  frequency step is in the same deck); `*STATIC, LONG TERM` with viscoelasticity (and ADIABATIC,
  FULLY PLASTIC where they act); `*CONTACT DAMPING` given as a fraction of critical damping
  (commented out: ccx would read it as a coefficient); a BC released in a step whose amplitude
  Abaqus ramps, in a model whose answer depends on the path (plasticity, creep, a user material
  with state variables, contact, inertia; Abaqus ramps its reaction off, ccx frees it at once); a
  base state solved again in one static step after a base step that is not static, or with such a
  material.

#### New under `--approximate`

* **New `--approximate` form.** Surface-to-surface contact pairs with a `TABULAR` or
  `EXPONENTIAL` pressure-overclosure law are written node-to-surface. ccx's face-to-face contact
  carried no force with a `TABULAR` law and did not converge with `EXPONENTIAL`; node-to-surface
  contact gives Abaqus' force.
* **Shell strips under `--approximate`.** An `S8R` strip one element wide drifts in ccx's
  nonlinear solver (up to many times its deflection); `--approximate` now writes it as `S8`,
  which keeps the right answer.

#### Testing and tooling

* **Testing on ccx 2.23 and 2.24.** The validation suite now also runs on ccx 2.24 and says
  which ccx it runs, as the corpus test does. A new tool, `tools/corpus_census.py`, shows
  which test decks change their outcome or results between two ccx binaries.
* **Test and release tooling.** The tests now run from the source release, and a release is
  installed and tested before it is uploaded. The validation suite goes on after a check that
  crashes, can run checks in parallel, and can say which of the ccx defects it measures a ccx
  still has.

### Details

* **Test and release tooling** (task 188) — `MANIFEST.in`, and `tools/check_dist.py` (the wheel
  installed into a fresh environment, the tests run from the unpacked sdist) in a CI job and in
  `release.yml` before the upload; actions pinned by commit with Dependabot, cached conda
  environments, an optional macOS validate leg. `validate_with_ccx.py`: a check that raises
  counts as a failure and the run goes on; a folder per check; `--jobs N`, `--times`, `--bugs`
  (`@check(bug=...)`, `bug_seen`); `review1` split into the 14 checks of a group; the
  `one_point_m3d4r` and `incompressible_cylinder_c3d8` meshes moved off their limits. Under
  pytest the corpus tests that run ccx need `ABQ2CCX_CORPUS_SOLVE=1`. A `sha256` per corpus
  deck; `corpus/fetch.py --verify`, and it writes the bytes fetched; `tools/pin_corpus_urls.py`.
  `Converter.summary()` (plain data for tests and tools). `docs/generate_reference.py --check`,
  rows for the handled keywords that had none, the list of checks in `docs/testing.md`.
  `tools/build_ccx_umat.py` sets U0 only where the source lacks it (ccx 2.24 sets it), names
  its cache by ccx version and links OpenMP's runtime, without which ccx 2.24 did not link.
* **Input reading** (task 191) — `read_blocks` keeps the blank data lines of positional cards
  (`BLANK_LINE_CARDS`: `*BEAM SECTION`, `*SPRING`, `*DASHPOT`, `*SURFACE INTERACTION`,
  `*CONNECTOR SECTION`, `*ORIENTATION` (a blank first line warned: no points), `*CONTROLS`,
  `*INSTANCE`) across comment lines; a blank `*CONTROLS` line is written `,` (ccx drops blank
  lines). `*INSTANCE` lines that a blank or further line moved are read by their shape (noted),
  the rest warned (`_positioning_lines`).
  `_read_lines` reads UTF-8 with or without a byte-order mark, UTF-16 (by its mark) and
  Latin-1 lines; `_one_case_names` writes non-ASCII letters in names as capitals (ccx folds
  ASCII only) and renames names over 80 UTF-8 bytes. A short element record goes on only
  after a trailing comma or a line of 16 entries (an orientation beam's node may follow on its
  own line); other short ones are left out with a warning. `*PARAMETER` divides integers as Python 2 does (noted); a
  keyword parameter given twice, a `*NGEN` increment that does not divide, a zero-length
  `*INSTANCE` rotation axis and a repeated instance name are warned; `*NSET`/`*ELSET,
  INSTANCE=` members naming the instance's sets resolve; an instance's and its assembly sets'
  labels outside the instance are left out (`_own_labels`); midside nodes added to a node
  surface take the mean of their ends' weights; a model whose nodes are all held through rigid
  bodies (BCs in the model data or the first step) is warned (ccx prints zero reactions). Check `input_comment_blank_lines`.
* **CalculiX 2.24: target version** (task 177) — `Options.ccx_version` / `--ccx-version
  2.23|2.24` (`CCX_TARGET_DEFAULT`: 2.24 since task 194, below); with `--run` and no `--ccx-version` the
  binary's `-v` decides before the conversion (`ccx_target_for`: an unknown or `Version
  DEVELOPMENT` build gets the default, an older one 2.23, a newer one 2.24).
  `Converter.ccx_at_least` asks it. The header's first line ends "for CalculiX <version>",
  `--json` has `ccx_target`. `CCX_VERSIONS` is ("2.23", "2.24") (2.22 dropped: nothing runs it);
  `CCX_INSTALL` is unpinned. `find_ccx` takes `ccx`, then `ccx_<version>[_MT]` on `PATH` newest
  first, then `CalculiX`; `--run` names the others it found. The version warning tells a newer
  or unknown ccx apart from an older one and gives install advice only for an older one.
* **`*FRICTION` stick slope** — `_friction_slopes`, a pass over the written deck: a `*FRICTION`
  line without a stick slope gets ccx 2.23's default, `elcon(1,1,1) / 2` (frictions.f): half the
  first constant of the deck's first `*MATERIAL` (`ccx_first_material`: the first value of its
  last `*ELASTIC`, `*HYPERELASTIC`, `*HYPERFOAM`, `*USER MATERIAL` (not `TYPE=THERMAL`) or
  `*DEFORMATION PLASTICITY` card; D1111 for ENGINEERING CONSTANTS; 0 without one), which can be
  a material the converter writes first (the knot beams'). ccx 2.24 applies the default only
  once the contact type is known, and reads `*FRICTION` before `*CONTACT PAIR`: the slope stayed
  0 and the friction force 0. Checked against the default 2.23 printed for ten first materials.
  Where that constant is not positive (a first material with no elastic card), 2.23's slope was
  0 too: warned, reduced physics. Corpus: 31 decks gain the slope (the three Marcello Gori
  contact decks now give 2.23's numbers on 2.24: peak contact pressure 103.627, and `job_1_4`
  solves), 1 is flagged.
* **`*HYPERELASTIC` D2 / D3** — a zero or blank D2 / D3 of YEOH and of OGDEN, POLYNOMIAL and
  REDUCED POLYNOMIAL with N 2 or 3 is written as `1.E30` (`hyper_higher_ds`): ccx 2.24 stops on a
  D_i below 1e-30 ("compressibility coefficient D2 is smaller than 1.e-30"); ccx 2.23 replaced it
  by (0.1 / mu0)^i. The D1 warning follows the target: 2.23 replaces |D1| < 1e-10, 2.24 D1 < 1e-30
  (negative ones too) (`HYPER_D_MIN`). A negative D2 / D3 (an input error) is warned, as given.
* **Explicit stable increment** — `COURANT_FACTORS` per version: 2.24 raised C3D8R's factor from
  0.625 to 0.938 and C3D8I's from 0.125 to 0.9 (calcstabletimeincvol.f), so for 2.24 the output
  FREQUENCY of explicit steps is set from increments 1.5 (C3D8R, S4R, CPS4R, CPE4R, CAX4R,
  B31R) and 7.2 (C3D8I, S4, B31, B21, trusses) times larger. The CIRC-beam and rigid-contact
  caps and the mass-scaling plan do not use the factors.
* **Lines on nodes the deck lacks** — `_orphan_node_lines`: `*CLOAD`, `*TEMPERATURE` and
  node-based `*INITIAL CONDITIONS` lines on a node number no `*NODE` card of the written deck
  defines are left out, warned (ccx 2.23 skipped them with a warning, 2.24 stops: "does not
  exist"). `*EXPANSION` with a TYPE other than ISO / ORTHO / ANISO (SHORT FIBER) is commented out.
* **`*INITIAL CONDITIONS, TYPE=SOLUTION`** — written as ccx reads it (`_solution_layout`, a pass
  over the written deck): element, point, 6 values, then 8 a line up to ccx's number of state
  variables (`ccx_state_count`: the largest `*DEPVAR`, raised to 9 by `*FRICTION`, to 13 or 20
  by `*PLASTIC`, to 14 or 20 by `*CREEP`, and by a few other cards). The converter wrote all
  values on one line, 16 to a line, which ccx 2.24 read as values of the next record and 2.23 as
  nothing after point 1's sixth value. Where those cards raise the count above the deck's
  `*DEPVAR`, the largest `*DEPVAR` is written as that count (`_state_depvar`): ccx sizes the
  state array from `*DEPVAR` and widens it with zeros afterwards, which lost the values (one
  count for all materials, so nothing else changes). Abaqus' continuation lines keep their blank
  fields (a trimmed one shifted the values after it). For 2.23, whose reader stops reading the
  card after a point's first line, each point gets its own card, its further lines only where
  they hold a value: 2.23 then has the first 6 at every point (warned, reduced physics, where
  later values are not 0), 2.24 all. Corpus: 79 parse-only decks (UMAT) change layout, 48 of
  them gain that flag.
* **`--run` and a diverged step** — ccx 2.24 ends a diverging step of fixed increments with
  " Divergence due to exceedance of CETOL" and exit code 201, no `*ERROR`: `--run` names that line.
* **Validation** — `friction_stick_slope` (a block pushed sideways under pressure: tangential
  reaction mu N), `hyperelastic_zero_higher_d` (a Yeoh cube with D2 = D3 = 0 in confined
  compression against the closed form) and `explicit_increment_by_version` (ccx's printed
  increment for C3D8R and C3D8I bars against the converter's for the binary's version, and the
  C3D8R bar's 20 frames against wave theory); all pass on ccx 2.23 and 2.24. Every corpus deck's
  header now names the target version.
* **CHANGELOG** — the Unreleased overview's heat-transfer entry had its last sentences twice.

* **Terminal report wrapping** — lines are wrapped one column short of the terminal's width: a
  line that fills the last column wraps there by itself, and Windows Terminal (120 columns by
  default) then lost the line break after it, so the next line ran on ('... NUMBER INTERVAL /
  TIME    INTERVAL / TIME POINTS ...'). The width is `COLUMNS` where set, else that of the terminal stderr
  writes to (the report's; it was stdout's), else 100 columns; the header lines are wrapped too,
  a long path moving to an indented next line. The instance map, which keeps each 'old -> new'
  pair on one line, counted the pair's ' -> ' as one character while wrapping, so its lines ran
  3 characters per pair past the width (80 at 80 columns): it counts all four now, in the deck's
  header too, where a line can break one pair earlier. Widths are counted in terminal cells, not
  characters: a path with CJK characters (two cells each) no longer runs a line past the edge;
  a no-break or ideographic space in a path is shown as it is. A warning's or note's place in
  the deck (a path with blanks can be long) is wrapped like its text. `__version__` is 1.7.1.dev0.

* **Kinematic couplings of rotations only** — a `*COUPLING` + `*KINEMATIC` or a `*KINEMATIC
  COUPLING` whose lines hold only rotations (DOFs 4-6) of shell/beam nodes becomes `*EQUATION`
  ties θ(node) = θ(reference node) between each node's knot and a `ROT NODE` that carries the
  reference node's rotation (its rotational BCs, moments, equation terms and connector rows
  move there), or, where a coupling of translations shares the reference node, the node's own
  DOFs 4-6. Where a rigid body, `*MPC`, rigid connector, spring or distributing coupling also
  uses the reference node's rotation, the line is still dropped (reduced physics, the reason
  said). Where the members are flat shells, the reference node's turn about their normal moves
  only the knots' drilling rotations and is held (ccx did not converge on it under NLGEOM); a
  moment about that normal is warned. In a deck with a `*MODAL DYNAMIC` step the ties are
  warned: ccx crashes at random on equations that eliminate knot rotations. A rotation line
  beside a translation line no longer reports its rotations as not coupled (they were tied
  already). Under NLGEOM a coupling of some rotations, not all three, is warned as reduced
  physics: Abaqus turns the coupled axes with the reference node. `validate_with_ccx.py
  kinematic_rotation_only`: a strip turned rigidly by a rotation vector, twins and closed forms,
  linear and NLGEOM.

* **Rotational springs** — `SPRING1` / `SPRING2` on DOFs 4-6 become a helper node whose DOF 1 an
  `*EQUATION` ties to the rotation (a rigid body's ROT NODE, a kinematic coupling's or U1 node's
  DOFs 4-6, or a knot; a shell/beam node gets a knot beam), with a `SPRINGA` from it to a held
  node, scaled so that the helper reaches that node only past 100 radians: exact for small
  rotations (a beam node's knot holds its section rigid there, so a coarse beam is a little
  stiffer: 3 % with one element, 0.03 % with four); under NLGEOM `[APPROX]` (`--approximate`),
  else left out and warned. On a node with no rotations in ccx the spring is left out (it carries
  no load).
* **Springs on constrained or transformed nodes** — a `SPRING1` / `SPRING2` on a node that a
  constraint names, or on a local DOF of a `*TRANSFORM` node, is a `SPRINGA` to a node that
  `*EQUATION`s keep on the DOF's line, also under NLGEOM. A rigid-body member in a deck with
  NLGEOM keeps its spring (warned where a small-strain step would mishandle it). In a deck with an
  NLGEOM, explicit or `*DYNAMIC` step that held node, and `DASHPOT1` / `DASHPOT2`'s, is 100 model
  spans away (at one span, compressing one by more than a span flipped its force).
* **Point masses** — a node on `MASS` elements alone that `*EQUATION`s tie gets a zero-stiffness
  `SPRINGA` to a held node where it needs one; one tied in some translations only, with the
  others free in a static step, is warned. A `*KINEMATIC COUPLING`'s mass-only members get the
  massless tetrahedron that `*COUPLING` members already got.
* Validate check `spring_dofs_masses` (rotational springs against rigid levers and θ = M / k, and
  at ±0.11 rad on a 0.05 m model; constrained springs against `SPRINGA` twins and pushed five
  spans; point masses against zero-spring twins).

* **Offset shells on solid nodes** — ccx 2.23 ties a shell node that it shares with a solid to
  the mean of the node's expanded top and bottom, the midsurface, whatever the section's
  `OFFSET`; Abaqus joins the solid to the node, a point of the reference surface. Each such
  node of a shell with a nonzero `OFFSET` now gets a force-free knot beam, which makes it a
  knot: the solid is joined at the node and the shell's section turns rigidly about it, its
  rotation about the normal held. Probed: the skin as a layer of the shell's own expansion
  elements exactly (S4, S4R; also NLGEOM, frequencies, dynamics), S8R within 7e-4
  (`validate_with_ccx.py tie_leftovers_offset_top` / `_bot`; before 11 % off). They turn linearly
  where ccx iterates a step without NLGEOM (plastic, coupled), but finitely in a `*DYNAMIC` step
  (7e-3 at 0.17 rad), warned there as for other knots. In a deck with an explicit step or U1
  beams, which stop ccx with knot beams, it is warned as reduced physics.
* **`*TIE, TIED NSET`** — the line's slave becomes a node surface of the slave nodes in the set
  (none of the master's), with a `POSITION TOLERANCE` that reaches each of them: Abaqus ties
  those nodes whatever their distance from the master, and ccx's `ADJUST` moves them onto it as
  Abaqus' does; an instance-qualified set (`U1.TN`) resolves. A set with no slave node ties
  nothing (a comment); an undefined one is warned. Set nodes beyond the master's edge, which
  Abaqus ties to its nearest point, ccx ties to nothing ('no opposite master face'): warned as
  reduced physics.
  `validate_with_ccx.py tie_leftovers_nset` / `_nset_skin` / `_nset_plane`: the set's nodes
  merged (tied by equations with `ADJUST=NO`), exactly. On plane, axisymmetric, membrane or beam
  elements ccx's `ADJUST` moves a node but not the solid it expands the element to (9-11 % off),
  so a set node off the master there is warned as reduced physics unless `ADJUST=NO`.
* **Offset shells tied to solids** — a `*TIE` / TIED `*CONTACT PAIR` whose slave shell nodes lie
  on solid master faces, of shells with a nonzero section `OFFSET`, now ties a node surface of
  those nodes and gives each a force-free knot beam, as for offset shells merged with solids: the
  node is the reference point. ccx 2.23 ties a plain shell node's midsurface, and the SPOS / SNEG
  face at the reference surface (the converter's form since task 129) is no cure: a force, BC
  or equation on a plain shell node makes ccx take the node's SNEG-side expanded node as its own
  MPC's dependent, so the tie skips it ('DOF 3 of node ... is not active; no tied constraint'),
  and the force acts at the midsurface. `validate_with_ccx.py tie_offset_knots_sneg` / `_spos`
  (the PR #8 reviewer's skin, loaded at its edge): the block as under the skin merged with its
  nodes, knotted, exactly; before 1.9x off with the loaded edge untied (a second step all zero)
  for SNEG, 0.5-10 % for SPOS. Other offsets, which were warned as reduced physics, are exact the
  same way; in a deck with an explicit step or U1 beams they still are. The warning now names why
  no knot beams were added (an explicit step, U1 beams, or a `TIED NSET` slave, which gets none).
* **Ties of plane and axisymmetric faces** — a `*TIE` / TIED `*CONTACT PAIR` whose slave is the
  faces (S1-S4) of CPS / CPE / CAX elements now ties a node surface of those edges' nodes (none
  of the master's), with Abaqus' position tolerance. ccx 2.23 ties none of the face nodes of the
  solids it expands such elements to ('DOF ... is not active; no tied constraint') and the model
  is singular. `validate_with_ccx.py tie_2d_faces` (CPS4 strips, by a tie and a tied pair; CAX4;
  nu 0): the strips merged, exactly (CAX4 1.6e-4, its wedge); before 7e14 x the displacements. At
  nu 0.3 plane strain stays exact and plane stress is 5e-3 off, where ccx's merged nodes share the
  expanded thickness. A plane slave that shares nodes with its master, left out before, now ties
  its other nodes. Warned as reduced physics: a step solving for temperatures (ccx ties the 2-D
  node through the middle node of its expansion, whose temperature its elements do not use:
  CPE4T strips in a coupled step 14x off), and slave nodes off the master within the tolerance
  where Abaqus' `ADJUST` moves them (a `*TIE` unless `ADJUST=NO`, a tied pair with `ADJUST`): ccx
  does not move their elements (2-4 % off for strips 0.02-0.04 apart; `ADJUST=NO` exact). The gap
  is measured to a quadratic master edge's curve, not its chord. `tie_2d_faces` also runs CPE4 and CAX8R at nu 0.3.
* **Tied contact pairs sharing master nodes** — a `*CONTACT PAIR, TIED` written as a `*TIE` gets
  the `*TIE`'s step for a slave surface that shares nodes with the master's faces: a node surface
  of its other nodes (Abaqus ties no shared node; ccx 2.23 ties each to the face it lies on and
  loops without end, 'zero coefficient on the dependent side'). `validate_with_ccx.py
  tied_pair_shared` (C3D8 blocks sharing a node line): the blocks merged, exactly; before ccx
  looped. A slave tied to several masters (several lines or cards) also leaves out, on each
  line, the nodes of its other masters, but not those lying on this line's master (within the
  position tolerance), which Abaqus ties to it (ccx looped on a node of one master tied to another;
  `tied_pair_shared_multi` / `_edge`: exact).
* **Tied contact pairs trimmed** — a `*CONTACT PAIR, TIED` on deformable surfaces, written as a
  `*TIE`, gets the `*TIE`'s trimmed slave surface (`validate_with_ccx.py
  tie_leftovers_pair_trimmed`: the same answer, 16 'no tied MPC' warnings instead of 112).

* **Knot drilling holds** — the drilling rotation of a knot beam's knot on a smooth shell node is
  now held by a `*BOUNDARY` on the global rotation with the largest component along the normal,
  wherever the normal lies: off the axes that fixes only how much of the rotation vector lies
  along the normal, which moves nothing while the rotations are small or nothing acts on the
  knot's rotation (probed: the same answers as `n . theta = 0` in static, `*BUCKLE`,
  `*FREQUENCY` and `*MODAL DYNAMIC` steps, and under `NLGEOM` with forces only; ccx writes no
  rotations). Eigenvalue and modal steps after a step ccx solves nonlinearly are not right with
  it off the axes (frequencies squared 0.3-1.0 % low on a strip bent 0.45 rad), nor with the
  equation, which ccx gets wrong there too: warned, as the equation was. It replaces the equation, which ccx 2.23's `*MODAL DYNAMIC` step crashed on at
  random (26 of 100 runs; the BC: none of 100), which would act in every step where BCs hold
  the knot in some (ccx stops on a BC on its dependent DOF), and which ccx misreads on a node
  with a `*TRANSFORM` (ccx reads a rotational BC on a knot about the global axes there). So
  knots off the axes in decks with a `*MODAL DYNAMIC` step, knots on `*TRANSFORM` nodes and
  knots with rotational BCs in some steps only (the BC on a rotation each such step holds) are
  held now. The equation stays under a moment about the normal, which the BC would turn partly
  into the shell's plane, and where ccx turns the knot finitely (`NLGEOM`, its nonlinear
  solver) under a moment, a rotational BC or a rotation tie, where the BC's share along the
  normal changes the answer (a strip off the axes bent 0.5 rad by an in-plane moment: 10 % off,
  then ccx stopped); it is warned where it cannot be written (`validate_with_ccx.py
  knot_buckle`, `knot_transform`, `knot_moment`, `released_knot_oblique`; before: `*BUCKLE`
  factors 0.93 for 3.18, 0.36 of the plate's deflection, ccx stopped). The spurious `*BUCKLE`
  factors at loaded knots noted earlier (0.596 before 4.988) were this free rotation.
* **MPCs on knots in `*MODAL DYNAMIC` decks warned** — ccx 2.23 crashes at random in a `*MODAL
  DYNAMIC` step (heap corruption; exit -6 / -10 / -11 in 3-25 % of runs) when an MPC eliminates
  a DOF of a knot: a kinematic coupling or rigid body on shell nodes, its rotation ties, an
  `*EQUATION` on a knot. A coupling of shell nodes needs the knots and ccx makes the reference
  node's rotations dependent itself, so no form avoids it; one of about 300 runs that finished
  printed other results. Such decks are now warned (rerun a crash, compare two runs).

* **Creeping and continuum shells** — ccx 2.23 integrates an expanded shell's section through
  the thickness at its brick's Gauss points and runs a continuum shell (`SC6R`/`SC8R`) as one
  `C3D8I`/`C3D6` solid, 2 Gauss points through the thickness; Abaqus takes the section's
  points (5 Simpson by default). In Norton creep bending 2 points give 0.71 / 0.52 times the
  exact steady curvature rate at stress exponent 3 / 5 (5 Simpson points 0.98), and a plastic
  continuum shell carries 1.15 times its limit load (probed on a strip in 4-point bending). A
  creeping `*SHELL SECTION` (a nonlinear creep law in a deck that creeps; judged on the shells
  as written, after `--approximate`'s `S4R` / `S3` rewrites), a plastic or creeping continuum
  shell the middle of the thickness crosses (one element through it, or the middle one of an
  odd stack: see below), and a composite section whose plastic or creeping layer the middle crosses (continuum shells too)
  are now reduced physics, as plastic sheet shells already were; linear creep and a `SECTION
  INTEGRATION=GAUSS` rule with ccx's points are not.
* **Continuum-shell stacks** — continuum shells stacked through the thickness are now judged
  by the middle of the stack: 2 Gauss points per element integrate the fully plastic stress
  exactly in an element on one side of it, so k equal elements carry 1 + 0.155 / k^2 times the
  fully plastic moment for odd k and exactly it for even k (probed in pure bending, 1-5
  elements: 1.1547 / 1.0000 / 1.0172 / 1.0000 / 1.0062; in creep, 3 elements bend at 0.97 / 0.94
  times the exact rate at stress exponent 3 / 5). The element the middle crosses is flagged with
  the section's factor (an odd or unequal stack included); a stack whose middle lies between
  two elements is not, and an element of no stack the converter can follow (a branching column,
  one of no thickness) counts as alone through the thickness. A stack runs on through solid
  hexes joined face to face, such as a sandwich's core: skins on a soft core carried 1.0005-1.0010
  of the fully plastic moment and are not flagged. The stack's middle assumes plane sections
  through the whole stack, not a core so soft that each skin bends about its own middle. Elements joined through a cohesive layer (`COH3D8` / `COH3D6`) count as
  one stack: two `SC8R` bonded by a thin glue layer carried 0.9999 of the fully plastic moment
  and were flagged before (`validate_with_ccx.py sc_stacks`).
* **Stabilization on `*VISCO` and coupled steps** — `STABILIZE`, `FACTOR`, `ALLSDTOL` and
  `CONTINUE` on `*VISCO` and `*COUPLED TEMPERATURE-DISPLACEMENT` went to ccx, which ignores
  them; they are now dropped with a warning, and a stabilized step ccx iterates is reduced
  physics, as on `*STATIC`. (`*SOILS` and `*STEADY STATE TRANSPORT` have no ccx counterpart.)
* **Strain-free `*MODEL CHANGE, ADD`** — ccx 2.23 adds elements strain free (`ADD`, as in
  Abaqus, or `ADD=STRAIN FREE`) only in a step it runs nonlinearly and stops otherwise ('a
  strain-free addition of elements ... is only possible for nonlinear calculations'), judged by
  ccx's own flag as it reads the deck (set by NLGEOM, a nonlinear material, a contact pair or an
  `*MPC`, turned off by a `*FREQUENCY` or `*BUCKLE` step); such a card is now warned, naming
  `ADD=WITH STRAIN`, which runs.
* **Flush faces in general contact** — under `--approximate`, slave nodes of the generated pairs
  that lie on an edge where their master's faces end, straight off those faces (a lid on a
  block of the same footprint, stacked blocks, or a conformal mesh line right under a block's
  edge), are now warned of: ccx's node-to-surface
  contact can miss them (two blocks: 81 % of a hand-written pair's force, 12 % with the coarser
  mesh the slave, which a hand-written pair misses too; three stacked blocks 87 % of the exact
  force).
* **`S8R` strips as `S8`** — an `S8R` with two opposite edges no other shell shares (a strip one
  element wide, a lone element) in a model with a step ccx iterates drifts along its
  `C3D20R`'s zero-energy mode (warned since 1.6.0). `--approximate` now writes such elements as
  `S8` (`C3D20`), which stays on its linear answer (to 2e-6 under NLGEOM on strips, a plate's
  appendix, an L of strips; as written up to 86 times off) and bends 2–7 % less than `S8R`
  on a strip of 4 elements (elements 5–50 thicknesses wide), 11–17 % on one; composite and
  plastic or nonlinearly creeping sections stay `S8R`, and strips of a `*RIGID BODY` are left
  alone (`validate_with_ccx.py s8r_strip_s8`).
* **`S8R` strips in linear steps** — the `C3D20R`'s zero-energy mode shows in linear answers
  too, as a pinch through the thickness at the free edges' midside nodes (probed on cantilever
  strips of 1 x 1 to 8 x 1 elements against `S8` and four elements across): the top and bottom
  surface nodes there move apart by up to twice the true largest displacement, under any load
  and in every mode shape (the largest |U| 1.5-10 times the true one), and `*BUCKLE` can find
  spurious modes of it, depending on round-off (a strip in axial compression: 0.66-0.80
  against 3.28 on macOS arm64; the true factor on Linux x86_64); stresses,
  reactions, eigenfrequencies and corner-node displacements are right. Such strips are now
  warned and flagged as reduced physics in every mechanical model (a flag of its own in a model
  with a `*BUCKLE` step), and `--approximate` writes them as `S8` there too (the strip buckles at
  3.35-3.46). `validate_with_ccx.py s8r_strip_s8` gains a `*BUCKLE` case: as written 9.3, `S8`
  61.2, four elements across 56.2.

* **`*BOUNDARY, FIXED` on `*TRANSFORM` translations moved by loads** — where the held value is
  unknown, the node now gets a helper node without a `*TRANSFORM`, tied to its local DOFs by
  `*EQUATION`s, and FIXED goes on the helper. Every `*BOUNDARY` on the node's translations is
  written on the helper: with a BC of the node's own on another local DOF, a later
  `*BOUNDARY, OP=NEW` step leaves ccx's equations unmet. Exact against the model turned into the
  node's axes (`validate_with_ccx.py fixed_helper`: a cube with `*FREQUENCY` and restore steps,
  an S4 plate). Not where the node has rotational BCs or other constraints, elements other than
  solids, CPS3/CPS4/CPS4R, CPE3/CPE4/CPE4R, S3/S4/S4R or B31/B31R (shells and beams: not knots,
  no `*DYNAMIC` step), an initial velocity, a converter midside node next to it or a
  `*TRANSFORM` inside a step, or in decks with explicit or modal dynamics: those keep the
  warning. In an implicit `*DYNAMIC` step the held value is right, but ccx answers a BC that
  stops a moving DOF along an oblique axis otherwise than one along a global axis, as with its
  own BCs on transformed nodes (one C3D8: the model 3-21 % of its peak displacement off, the
  node's free local DOFs up to 38 %): warned as reduced physics.
* **`*TRANSFORM` node BCs before `*BOUNDARY, OP=NEW`** — ccx 2.23 writes a BC on a transformed
  node's local translation as an equation with an extra node carrying the value, substitutes it
  into every other linear constraint holding the DOF it eliminates, and on a later
  `*BOUNDARY, OP=NEW` deletes those constraints with the BC (where they eliminate a DOF of the
  node) or leaves them on the freed extra node: a deck or converter `*EQUATION` on the node,
  either side, and the slaves tied to it as a `*TIE` master come loose, silently (probed, ccx's
  current source too; not with OP=NEW in step 1, a BC sharing no global component with the
  equation's terms, or `*RIGID BODY`). Such nodes now get the helper node form of `*BOUNDARY,
  FIXED` above: every BC on their translations on an untransformed helper node tied to them.
  Exact against each step solved alone (`validate_with_ccx.py opnew_helper`: an equation, a
  tie). Where that form does not apply (the guards above), a warning and reduced physics.

* **Connector springs past the model's span** — a connector component's spring and dashpot act
  between a helper node, which an `*EQUATION` ties to the component, and a held node a model
  span away. Where ccx takes a `SPRINGA`'s current length (NLGEOM, `*DYNAMIC`, explicit, and
  steps it iterates for plasticity or contact) the helper passed that node once the component
  exceeded the span read as a length, and the force flipped: a rotation of 0.11 rad on a 0.05 m
  model gave 2.199e-3 and -4.001e-3 for moments of ±110, a translation of five spans 0.07 for
  0.05. There the helper now moves s = span / 100 times the component with stiffness k / s² and
  damping c / s² (a second helper where a `*CONNECTOR MOTION` / `LOAD` sits on the first), as
  rotational `SPRING1` / `SPRING2` do: the same forces, up to 100 radians or spans. The
  translational spring form's held node is also 100 spans away in decks with such iterated
  steps. `validate_with_ccx.py connector_large_motion`: ±2.198817e-3 (the deck `SPRING1`'s
  answer), also by a `*CONNECTOR LOAD`, and ±0.05.

* **Nonlinear springs in linear steps** — ccx 2.23's springs never switch on its nonlinear
  solver, so in a `*STATIC` or `*VISCO` step it solves linearly (no NLGEOM, no plastic, creep or
  hyperelastic material, no contact; not a linear perturbation step) a `*SPRING, NONLINEAR`
  acts with its table's slope at zero (probed: `SPRING1` and `SPRINGA` softening from 100 to 50
  at 0.5, pulled by 60: 0.6 where 0.7 is right; NLGEOM 0.6994). Such a card is now warned and
  reported as reduced physics, unless its table is one straight line through zero.
* **Later load cases holding a DOF at zero** — a zero `*BOUNDARY` in a static perturbation step
  holds a DOF the base state leaves free at its base-state value: `*BOUNDARY, FIXED`, which ccx
  holds at the end of the step before. For the second and later `*LOAD CASE`s that step was the
  previous load case's ccx step, so they were warned and flagged as reduced physics. Now a
  general step that solves the base state again (the base state's loads, BCs and temperatures)
  goes before such a load case, after a general step and where the case's step holds a DOF at
  zero, and the load case's step uses FIXED. The step is marked in the deck and named in the
  load-case note. Its time counts in ccx's total time only, so `TIME=TOTAL TIME` amplitudes
  later get the shift for it. A load case's own output database requests stay in its ccx step:
  each later load case carries what the first one carries (it carried the previous case's). A
  card other than `*BOUNDARY`, `*CLOAD`, `*DLOAD`, `*DSLOAD`, `*INERTIA RELIEF`, `*BASE
  MOTION`, `*CONNECTOR LOAD`, `*CONNECTOR MOTION` or an output request inside a load case is
  warned (Abaqus rejects it) and kept as that case's own. `validate_with_ccx.py review1
  load_cases_hold`: the second load case holds node 6's y at 0.02175, both ccx case steps equal
  the hand-written single-case steps (0.0 apart; the old form 2.2e-2 off).
* **`*TRANSFORM` BC warnings** — in an implicit `*DYNAMIC` step, a `*BOUNDARY` on a translation of
  a `*TRANSFORM` node whose local axis is not the positive global axis of its number, new after
  the node could move (after a step that moves the model, not *FREQUENCY steps alone, or with
  an initial velocity), stops the DOF otherwise than the model turned into the node's axes in
  ccx 2.23: probed on one C3D8, held at the value it had reached, 55 % of the peak displacement
  off at 20 increments a step, 6 % at 80, 13 % for axes along permuted global ones, 5-9 % along
  negative ones; exact for local axes equal to the global ones and for a BC held from a rest
  start, driven from it or released. ccx starts the
  extra node that carries the BC's value from the node's global displacement (bounadd.f); no
  exact form is known (the helper node form is off there too). Warned, reduced physics.
  `*BOUNDARY, OP=NEW` in a deck with a `*KINEMATIC` coupling and any `*TRANSFORM` stops ccx
  2.23 ('*ERROR reading *BOUNDARY'): it registers the coupling's reference-rotation equations
  under DOFs 4-6 but writes their first terms on 5-7 (couplings.f), and OP=NEW re-indexes the
  equations by their first terms when the deck has a `*TRANSFORM` (probed: the `*TRANSFORM` on
  the reference node, a coupled node or an unconnected one, OP=NEW in step 1 or later). Warned.
* **Prescribed motion on `*TRANSFORM` axes in `*DYNAMIC`** — a `*BOUNDARY` that moves a translation
  of a `*TRANSFORM` node along a local axis other than the positive global one of its number in
  an implicit `*DYNAMIC` step (a value other than the one in force, from rest too, or a deck
  amplitude) is driven through the equation ccx writes for it, a little otherwise than an SPC:
  probed on one C3D8 against the model turned into the node's axes, 0.4 % of the peak
  displacement for 0.01 from rest at the start, 0.1 % for a ramp from rest, 0.9 % for a changed
  value; a helper node is worse (1.0 / 0.4 / 1.6 %). Warned, reduced physics.

* **Heat transfer runs with eigenvalue steps** — ccx 2.23 decides from the procedure cards
  alone, before any step, whether a run is mechanical: a `*HEAT TRANSFER` card with no
  `*STATIC`, `*VISCO` or `*DYNAMIC` card after it (`*FREQUENCY`, `*BUCKLE` and the modal
  procedures do not count) sets it up as heat transfer alone. Its shell and beam knots then get
  no rotational DOFs, and ccx stopped on a rotational BC, moment or equation on one ('*ERROR in
  gen3dboun / gen3dforc / gen3dmpc: ... do not have rotational DOFs'): the converter's knot
  beams, their drilling holds, a `*RIGID BODY` of knotted shell nodes. A `*STATIC` card now
  goes right before the first `*FREQUENCY` or `*BUCKLE` card after the first `*HEAT TRANSFER`
  card; ccx runs the step's last procedure card, so the step is unchanged (the same eigenvalues
  and buckling factors to every digit), and the run is mechanical too. Where the eigenvalue
  steps all come before the heat step, a warning. The heat-only setup also leaves out the
  mechanical ties ccx expands plane, membrane and truss elements with, and a `*TIE` ties
  temperatures alone (CPS4, CPE4, CAX4, M3D4, T3D2 strips and two tied C3D8 bars: first
  eigenvalues near 0 for about 1e10, without a message). The card is written in every such run
  (where nothing needs it, ccx runs alike either way); its note and the warning name the
  elements, ties or knots that need it (knot beams, rigid constraints or moments on shell/beam
  nodes, nodes ccx makes knots), and say nothing elsewhere. The plane, membrane and tied
  models then give the heat-free eigenvalues (a truss with a heat step differs from a
  heat-free run either way, a separate matter). The warning on drilling holds off the global
  axes in eigenvalue steps after a nonlinear step no longer counts a `*HEAT TRANSFER` step,
  which turns no knot (the eigenvalues after one are those without knots); the warning on
  equations on knots still does (a rigid body of knotted tip nodes: 61 kHz for 462 Hz after a
  heat step). `validate_with_ccx.py shell_knot_limits knot_heat`: a strip off the axes with
  heat transfer, frequency and steady-state dynamics steps runs; its frequencies equal those
  without knots (before: ccx stopped).

* **Temperature-dependent material data without initial temperatures** — Abaqus' temperature
  is 0 where none is given, and temperature-dependent `*ELASTIC`, `*DENSITY`, `*EXPANSION`,
  `*HYPERELASTIC` and `*HYPERFOAM` data are read there; ccx 2.23 without any temperature takes
  the table's first row. Every node now gets an initial temperature of 0 in such a model (ccx
  wants one at every node once any is given). `validate_with_ccx.py table_temperatures`: a cube
  with E 1000 at -100 and 3000 at 100 deflects as with E 2000 (0.0 apart; before: twice as
  much).
* **Trusses in a run with a heat transfer step** — ccx 2.23 sets a run with a `*HEAT TRANSFER`
  step up as thermal and mechanical, and then runs truss elements with another mass: a T3D2
  grid's first eigenvalue 1.356e10 for 5.566e9, the same with a real `*STATIC` step and with the
  heat step at 0, while its static deflection is exact. Warned, reduced physics, where a
  `*FREQUENCY`, modal, steady-state or `*DYNAMIC` step reads the mass.
* **Nonlinear dashpots** — ccx 2.23 has no `*DASHPOT, NONLINEAR`: it warns of the parameter and
  reads each 'force, velocity' line as 'coefficient, frequency', damping with the last line's
  force (probed: a table of slope 2 to (4, 2) damped as 4). The card is now written as a linear
  dashpot of the table's slope at zero velocity, per temperature. That is Abaqus' damping for a
  table that is one straight line through zero on both sides of it, while the velocity stays
  within the table (Abaqus holds the end forces beyond it; `validate_with_ccx.py
  dashpot_nonlinear`). A table on one side of zero (Abaqus: no damping the other way), a
  one-line table (a constant force), a bent one, or a temperature table without a step
  `*TEMPERATURE` (ccx's dashpots then damp at temperature 0) is warned as reduced physics; one
  with field variables is left as it is, warned. The cure for dashpots at nodes a BC drives
  takes the written slope. Nonlinear connector springs and
  dashpots were and are not written (their connector is commented out, warned), so the
  nonlinear-spring warning has none to catch.
* **Static, then heat transfer** — ccx 2.23 counts a `*STATIC`, `*VISCO` or `*DYNAMIC` card
  before the `*HEAT TRANSFER` card in its run type only where initial temperatures are given;
  otherwise it sets the run up as heat transfer alone, solves the static step and crashes in the
  heat step (exit 250). Every node now gets an initial temperature of 0, the default of Abaqus
  and ccx (ccx wants one at every node once any is given), so the run is mechanical too.
  Where plain shell or beam nodes have rotational BCs or moments and a step ccx solves
  linearly comes before the heat step, ccx then stops in the heat step on the mean-rotation
  MPCs it makes of them ('*ERROR in meanrotmpc: MPC has wrong number of terms', or an abort):
  warned (after an NLGEOM or `*DYNAMIC` step it runs). `validate_with_ccx.py static_then_heat`: a cube's static step, then a heat
  step, both run, the static step as alone (0.0 apart), the heat step at 20 everywhere.
* **Rotational springs in rotated instances** — a part's `SPRING1` / `SPRING2` on DOFs 4-6 whose
  turned DOFs have no global form (an axis along no global one, a `SPRING2` whose two axes turn
  to opposite senses, a nonlinear spring whose axis turns to its opposite) now gets the
  instance's axes (`ORIENTATION=`), as translational ones already did, and the converter writes
  it about them (the rotational spring form takes an orientation's axes): exact. It was left
  about the global axes with a warning and reduced physics, also on solid nodes, where it is
  left out exactly; there neither the instance's axes nor a note that it is turned is written now
  (`validate_with_ccx.py spring_rotated_instance`: tips 0.01156509 / 0.002013496 in instances
  turned 30 degrees about z and 40 about (1, 1, 1), as unturned; before 0.01997954 / 0.001319979
  at 30 degrees).
* **Finite shell rotation BCs** — Abaqus/Standard reads a shell node's rotational BCs in an
  NLGEOM step as the components of its total rotation vector; at a shell node that is no knot
  ccx 2.23 holds, by two mean-rotation MPCs, the angles of the shell normal projected about the
  first BC's axis e1 and about n x e1. The same to first order; about two axes at once the
  edge of a strip turned (0.1, 0.2, 0) came out 0.4 % of max |u| off, (-0.5, 0.25, 0) 6.5 %.
  Where a step's BCs hold all three rotations, or the two off the normal, the values are now
  written as the angles of the normal turned by that rotation vector: exact at the end of each
  step where all three are held (ccx ramps the angles, so the path in between differs a
  little); with the rotation about the normal free, to first order (Abaqus' normal turns with
  it too, which ccx's shell node lacks). On an amplitude, before a `*DYNAMIC` step (where ccx
  makes the node a knot, which reads the values as Abaqus does) or carried on from a linear
  step, warned as reduced physics.
  `validate_with_ccx.py shell_finite_rotation`: a cantilever's tip turned by (0.3, -0.4, 0),
  also off the global axes, as through a rotation-only coupling (3e-7, 5e-7; before 3 %, 7 %).
* **`*GAP CONDUCTANCE` card order** — Abaqus takes an interaction's cards in any order; ccx
  stops on a `*GAP CONDUCTANCE` before the interaction's `*SURFACE BEHAVIOR` ("should be preceded
  by a *SURFACE BEHAVIOR card"). Such cards are now written right after the `*SURFACE BEHAVIOR`
  (a note says so). `validate_with_ccx.py contact_property_tables gap_conductance_first`: heat
  flux 49.75124 across two pressed cubes, Abaqus' 100 / (2 + 1/100) (ccx stopped before).
* **Face-to-face TABULAR / EXPONENTIAL contact under `--approximate`** — ccx's surface-to-surface
  contact reads no `TABULAR` table (no contact force) and only its own exponential law; its
  node-to-surface contact reads both. Where a `SURFACE TO SURFACE` pair's interaction has such a
  law (other than a `TABULAR` line through the origin, written as `LINEAR` exactly),
  `--approximate` writes every surface-to-surface pair `NODE TO SURFACE` ([APPROX]; ccx takes
  one `TYPE` for all pairs), except where a self-contact pair needs surface-to-surface contact.
  Without the option the warning names it. `validate_with_ccx.py contact_property_tables
  contact_tabular_s2s_approx` / `contact_exponential_s2s_approx`: 754.67 for Abaqus' 754.72 (was
  0) and 431.20 for 431.41 (ccx's own law did not converge).
* **Ties without a position tolerance** — a `*TIE` line without `POSITION TOLERANCE` gets
  Abaqus' default, 10 % (surface-to-surface, Abaqus/Standard's default) or 5 % (node-to-surface:
  `TYPE=NODE TO SURFACE`, a node-based slave, Abaqus/Explicit) of the typical master facet
  diagonal ("Mesh tie constraints"); ccx's default, 2.5 % of a master triangle's centroid-to-edge
  distance, tied nothing across a gap of 0.01 to 0.02 on unit blocks (exit 0, displacements
  1e12, on 2.23 and 2.24). Where both surfaces are on solids, the slave nodes farther than the
  tolerance from the master are counted in a note: neither code ties them. Where ccx's search
  could misuse that tolerance, the tie is written without it, as before, warned and flagged
  (reduced physics): ccx starts at the nearest master face centre and ties a node to the face its
  walk ends on, Abaqus to its nearest point, and with the larger tolerance ccx tied a block's
  nodes through a plate 0.05 thick onto its fixed far face, a sharp wedge's or a stadium's other
  side (up to 80 % off) and a tongue across a channel (ccx stopped). Such a tie has a slave node
  with a master face within the tolerance that is more than 60 degrees off its nearest face, not
  joined to that face through faces within the tolerance, or shared by two solid elements; or a
  slave node farther than the tolerance from the master that ccx would tie all the same: its walk
  turns back at a convex master edge and accepts the triangle it stands on by the distance to
  that triangle's plane (gentiedmpc.f, the same in 2.23 and 2.24), followed node by node here; a
  tongue 0.5 outside a channel was pulled onto it (ccx stopped), a lap joint 0.005 apart and a far
  overhang 0.02 apart tied their overhang onto the edge (8 % / 17 % off). Only
  a master of solid faces or of element sides (SPOS / SNEG) is tested; any other keeps ccx's
  default, noted. The walk is followed on solid faces only: on element sides a slave node beyond
  the tolerance makes the tie ambiguous too. A quadratic face concave towards a node counts its
  midside nodes' offsets against the tolerance (measured to the flat corner facet, a node 0.16
  from the face, which Abaqus leaves free, was taken as within 0.14, and ccx tied it); a face
  listed twice is one. The tolerance is written only in a deck whose ccx tie triangulation holds
  one tie: ccx triangulates the master faces of every `*TIE` (tied contact pairs written as such
  included, cyclic symmetry and multistage ties not) together (tiedcontact.c), its walk crosses
  from one tie's master onto another's, and its allowance (2.5 % of a triangle) is averaged over
  them all — two ties tied 5 + 3 overhanging nodes 3.5 times the tolerance away, a tie beside a
  side tie 4 nodes at 1.2 times, a second tie of large faces 5 nodes at 2.8 times. With more than
  one, a tie is written without it, warned with the counts and flagged where a slave node lies
  farther than ccx's own default from its master (within Abaqus' tolerance ccx leaves it untied,
  beyond it ccx's search can tie it); one whose slave nodes all lie within that default needs no
  tolerance. The check takes a node's nearest triangle centre from a k-d tree and follows only
  the nodes beyond the tolerance (a slave of 2601 nodes reaching far past a small master took
  234 s; 0.7 s again). Cyclic symmetry ties
  keep ccx's own matching tolerance; a tied `*CONTACT PAIR` keeps its `ADJUST` as the tolerance
  (Abaqus ties only the nodes in contact without one). The tie cascade (membrane node surface,
  shell form, shared nodes, trimmed slave) of `*TIE` and tied contact pairs is one helper now.
  The note that a node-based master stops ccx is printed only for a node-based master.
  `validate_with_ccx.py tie_default_tolerance`: blocks 0.02 apart against the merged mesh, 5e-15
  (was 3e14); a thin plate, a clamp, a butt joint, a sharp wedge of 70 degrees, a wedge of 120
  degrees with its tip face, a thin quarter ring and a tongue between two plates: written as
  before, flagged.
* **Abaqus/Explicit contact pairs** — the data line is "first surface, second surface", the roles
  set by the surfaces and `WEIGHT` ("Contact formulations for contact pairs in
  Abaqus/Explicit"); ccx reads slave, master. Each line is written slave, master: a node-based
  surface the slave; a rigid surface the master (kinematic contact; an analytical one with
  penalty contact); `WEIGHT=1` makes the first surface the master, `WEIGHT=0` the second; with
  kinematic contact a continuum surface the master of a shell or membrane one. A pair Abaqus
  weights both ways (balanced) is one-way in ccx, the master the rigid, driven, non-yielding or
  coarser surface, else the first named (warned, reduced physics), each surface keeping one role
  where the pairs allow it, a rigid surface the master (ccx loses contact on a slave that is a
  master elsewhere; a surface the pairs leave with both roles is warned, reduced physics); a
  surface that is the slave of two or more pair lines is warned too (ccx crashes on it: exit
  246 / 250 on 2.23 and 2.24). `OP=DELETE` →
  `*MODEL CHANGE, TYPE=CONTACT PAIR, REMOVE` in that step (probed in explicit dynamics on 2.23 and
  2.24: the block springs back); a pair defined again later is left out, warned (after `*MODEL
  CHANGE, ADD` ccx's explicit solver kept the elements' increment and blew up); a delete of no
  active pair is commented out. ccx reads every `*CONTACT PAIR` before the first step, so a pair first defined
  in a later step is warned (active from step 1). `validate_with_ccx.py
  explicit_pair_rigid_first`: a rigid plate named first presses the block by 0.0984 as when named
  second (it passed through it: u3 = 0).
* **Contact cards ccx stopped on** — `*SURFACE BEHAVIOR` without a pressure-overclosure law ccx
  reads (`PENALTY`, `PENALTY=LINEAR` with its data line, `AUGMENTED LAGRANGE`, `DIRECT`, `NO
  SEPARATION`, `PRESSURE-OVERCLOSURE=SCALE FACTOR`) → `PRESSURE-OVERCLOSURE=HARD`, Abaqus'
  default; the enforcement is ccx's own (also dropped beside a law ccx reads). `NO SEPARATION` is
  dropped from any card (warned,
  reduced physics; the message said ccx ignores it, where the card then stopped ccx). A `TYPE=
  SURFACE TO SURFACE` card whose slaves are node-based → `NODE TO SURFACE`, as Abaqus runs it
  (ccx: 'element slave surface does not exist'). Contact pairs of more than one type are warned
  (reduced physics): ccx takes the last card's type for every pair (counting only the lines
  written).
* **Equations on rotations, legacy couplings, connector leftovers** — `*EQUATION` terms on DOFs
  4-6 of shell/beam nodes: ccx takes them only at knots, so those nodes get force-free knot
  beams, as `*MPC TIE` nodes do (`validate_with_ccx.py equation_rotation_joint`: -8.775 as the
  `*MPC TIE` twin and beam theory's -8.75, was -40.0 on 2.23 and 2.24); in an explicit deck
  warned, reduced physics. Legacy `*KINEMATIC COUPLING` cards on one reference node become one
  card, and with a `*COUPLING` + `*KINEMATIC` of the same DOFs one coupling of all their nodes
  (`kinematic_coupling_cards_merged`: the one-card answer exactly, also with CAE's per-DOF lines
  and with `1, 3` and `1, 6` cards on solid nodes, was 35 % off). Rotation lines
  on members without rotations: a note, no warning or flag. Connectors: a behaviour, motion or
  load on the rotation components of a `LINK` or rigid `AXIAL` connector is warned (reduced
  physics; the notes said it was written); connector elements without a section, a section on
  a set without connectors and `BEHAVIOR=` naming no behaviour are warned and flagged; under
  NLGEOM a component in local directions of a node without rotations is written with those
  directions fixed (Abaqus gives the node connector-only rotations and asks for BCs on them),
  warned, where it was commented out — not where the deck turns those rotations (a nonzero
  BC, a moment, an equation or MPC on them, a motion or load of another connector at the node:
  commented out, as before); knot beams of connectors that are left out are noted as
  such; the springs note only for connectors with springs or dashpots; springs on
  connector-only rotations are noted. `*MPC` lines starting with 0 continue the line before
  (they were read as user MPC type 0); two `*RIGID BODY` cards on one REF NODE and a `*COUPLING`
  without `*KINEMATIC` / `*DISTRIBUTING` (now commented out: ccx stops on it) are warned.

* **Step cards and loads ccx reads differently** (task 184).
  - `*FREQUENCY`: the data line holds number, lower and upper frequency (`_frequency_line`): ccx
    takes a 4th field as a selective mass scaling increment. Abaqus' fields per eigensolver
    (Keywords *FREQUENCY, `_FREQ_FIELDS`): LANCZOS's shift point, block size and steps, AMS's
    cut-off multipliers and residual-mode lines, SUBSPACE's shift point, vectors and iterations
    are dropped (noted); SUBSPACE's maximum frequency, raised by 12.5 % as Abaqus does, is ccx's
    upper bound (it was blanked). A positive shift point (Abaqus: the eigenvalues nearest it) and
    a positive lower bound (Abaqus: the number asked for above it; ccx: that many lowest, listed
    above the bound) are warned, reduced physics.
  - `*CLOAD, OP=NEW` zeroes every concentrated entry in ccx, fluxes too (`cloads.f`): after the
    deck's own one the `*CFLUX` lines in force (the step's own before it too) are given again at
    the end of the step (`_flush_heat`, `EmitState.flux_wiped`). The base-state restore after
    perturbation steps gives back the heat loads ccx lost (`_heat_again`): all of them after a
    `*BUCKLE` (or modal dynamic / steady-state dynamics), the `*CFLUX` ones after `*STEP,
    PERTURBATION` or under its own `*CLOAD, OP=NEW`.
  - Initial velocities with a `*MODAL DYNAMIC` step: warned, reduced physics (ccx removes them
    during the deck's `*FREQUENCY` step; its 2.24 manual says to run that step in a deck of its
    own).
  - `*CONTROLS, PARAMETERS=FIELD` with a FIELD other than DISPLACEMENT or GLOBAL (TEMPERATURE in a
    heat transfer step) commented out: ccx has one set and the last card wins.
    `*CONTACT DAMPING, DEFINITION=CRITICAL DAMPING FRACTION` commented out, reduced physics.
    `*STATIC, LONG TERM` / `ADIABATIC` / `FULLY PLASTIC` warned with reduced physics where the deck
    has `*VISCOELASTIC` / `*INELASTIC HEAT FRACTION` / `*DEFORMATION PLASTICITY`. A transient
    `*COUPLED TEMPERATURE-DISPLACEMENT` without DELTMX and CETOL gets DIRECT (Abaqus: fixed
    increments), as `*HEAT TRANSFER` did.
  - `*BOUNDARY, OP=NEW` that releases DOFs in a general step after the first whose amplitude
    Abaqus ramps (its default per procedure, Analysis 6.1.2, or `*STEP, AMPLITUDE=RAMP`: static,
    steady-state coupled, quasi-static dynamic): noted (Abaqus replaces a removed BC by its
    reaction and takes that off over the step; ccx frees the DOF at once), warned with reduced
    physics with plasticity, creep or a user material with state variables (`*DEPVAR`) in a
    material a section uses, contact, friction or a `*DYNAMIC` step. DOFs a node lacks in Abaqus
    (3-6 in a plane model) carry no reaction and are not counted.
  - The ccx step that solves the base state again before a load case is flagged as reduced
    physics after a base step that is not static (a linear `*GEOSTATIC` one counts as static) or
    with plasticity, creep or a user material with state variables in a material a section uses.
  - A static perturbation step before a general step: the warning and the "base value is added"
    note say that ccx's results there are the base state plus the perturbation.
  - `validate_with_ccx.py`: `frequency_card_fields` (SUBSPACE and LANCZOS lines against the plain
    card's eigenfrequencies; SUBSPACE's maximum as the upper bound) and `heat_loads_kept` (the top
    temperature of a heated cube across a `*CLOAD, OP=NEW`, a `*FREQUENCY` and a `*BUCKLE` step:
    1.0, was 0).
  - Corpus: 4 Abaqus verification decks lose a negative LANCZOS shift point from the data line;
    7 decks get `*CONTROLS` of other fields commented out; 7 decks get the released-BC message (5
    of them, parse-only, the warning and its flag).
* **Output requests (task 182)** — each was wrong in ccx or dropped needlessly:
  * History `*NODE OUTPUT` (and a `.frd` set printed to the `.dat`) at `*TRANSFORM` nodes: `*NODE
    PRINT, GLOBAL=YES`, Abaqus' global axes (ccx printed local ones, without a word from the converter),
    unless the card says `GLOBAL=NO`. `validate_with_ccx.py history_output_global_axes`.
  * One note where element tensors go to the `.frd` in a model with an orientation on a solid
    section or with shells: ccx writes global components, Abaqus the orientation's (or the
    shell's local) ones. `GLOBAL=NO` is not written: ccx turns each element's values into its
    own axes and then averages them at a shared node, keeps the undeformed axes under NLGEOM,
    and in 2.24 gives an element without an orientation wrong values.
  * `RFL11` -> ccx's `RFL` (was dropped). Output labels must be exact ccx labels (and `SDVn`,
    `CDISP` / `CSTRESS`): ccx reads only the first four letters, so `PEEQT`, `PEEQMAX`, `MAXECRT`
    and `MAXSCRT` printed `PEEQ` / `MAXE` / `MAXS`; dropped, the note naming the variable ccx
    would have read.
  * `UR` / `RM` on a set holding a rigid body's reference node: a `*NODE PRINT` of its rotation
    node too (U the rotation, RF the moment); a coupling's reference node is noted.
  * Abaqus' `*SECTION PRINT` (it went to ccx raw: warnings on its parameters and lines, its
    `FREQUENCY` lost) is planned as `*INTEGRATED OUTPUT` is; `SOH` -> `FLUX` in heat transfer
    (exact: the closed-form heat flow through a bar).
  * `*RESTART, READ` warned with the next steps; the note on a dropped `OVERLAY` says why (ccx
    reads it, but 2.23 then errors renaming its temporary restart file).
  * `COORD` on `*EL PRINT` -> `COOR`.
  * Beam `SF` / `SM` -> `*EL FILE, SECTION FORCES, OUTPUT=2D` where ccx writes them right:
    straight members only (ccx averages the members at a node, so a frame's corner, an n1
    that changes at a node and two members numbered in opposite directions are wrong), beam
    models whose `.frd` element output is only that,
    from the first step, no linear later step, no knot beams; a note gives ccx's component
    order. Elsewhere dropped with the reason. `validate_with_ccx.py beam_section_forces`.
  * A line of section point numbers on `*ELEMENT OUTPUT` is no longer reported as dropped
    variables; the `POSITION` note on `*EL PRINT` says it prints integration points; a history
    `*CONTACT OUTPUT` and a `*CONTACT PRINT` of one pair no longer print `CFN` twice.
  * The output planning computes ccx's linear steps once and keeps the card notes it makes
    (no converted deck changes from that).
* **Test tooling for two ccx versions** — CI runs `validate_with_ccx.py` and `--run` on
  conda-forge's calculix 2.24 too (legs that may fail without failing the workflow; every
  validate leg keeps its `validate.log`), runs the unit tests also under pytest and the offline
  corpus tests, runs on pull requests and pushes to `main` only, and cancels a pull request's
  older run. `validate_with_ccx.py` and `tests/test_corpus.py` print ccx's version and warn
  outside `CCX_VERSIONS`; `inclined_shell_expansion` expects the full stretch under NLGEOM from
  ccx 2.24 on (or an unreadable version); ccx runs with one thread (a shell's
  `OMP_NUM_THREADS=4` failed a buckling check) and eigenvalues of two decks are compared to
  1e-6. The unit-test script shows every failure's traceback and runs the other tests;
  `test_corpus_solves` names every failing deck. `tools/corpus_census.py` runs the gated decks
  in each given ccx, one result file each, and compares verdicts and result fingerprints.
  `corpus/fetch.py` fetches a deck's companion files from subfolders on Windows too (it asked
  for `sub%5Cmesh.inp`).
* **Cards that stopped ccx without a word (task 180)** — each now converts, or is commented
  out with a warning and a reduced-physics flag:
  * `*RATE DEPENDENT` other than TYPE=JOHNSON COOK (POWER LAW, Abaqus' default, and YIELD RATIO;
    ccx: 'TYPE=JOHNSON COOK is lacking') is commented out, the yield then rate independent. The
    Johnson-Cook spellings (JOHNSON COOK, JOHNSON-COOK, JOHNSONCOOK) are read by one helper, so
    `HARDENING=JOHNSON-COOK` with its own `*RATE DEPENDENT` no longer gets a second one.
  * `*SOLID SECTION` on trusses without a data line or with a blank area gets Abaqus' area 1.0,
    as plane elements get thickness 1.0 (ccx: 'first thickness ... is zero').
  * `*NORMAL` lines naming an element set and a node set (Abaqus allows both) become one line per
    element and node, for ccx and for the converter's own readers (node normals, midside nodes);
    a line naming nothing is left out, warned.
  * `*SURFACE, COMBINE=UNION / INTERSECTION / DIFFERENCE` is the faces or nodes it combines, a
    face two sources share once (it was commented out, its line read as a set and a face;
    `validate_with_ccx.py surface_combine_union`); TYPE=CUTTING SURFACE is commented out
    under its own message (reduced physics where a card other than an output request uses it);
    beam-end labels END1 / END2 become a node surface of the end nodes; any other face label ccx
    does not read (S1-S6, SPOS, SNEG) is left out, warned.
  * `*STEP, PERTURBATION, NLGEOM` is written with NLGEOM first, CAE's order: ccx stopped on the
    other ('mutually exclusive'); both orders gave the same frequencies and buckling factors.
  * A CONN2D2 BEAM / WELD connector between B21 nodes (a `*RIGID BODY` in ccx) keeps its nodes
    out of the converter's planar node set, as an `*MPC BEAM` does: ccx stopped on the
    converter's own BC, and the same joint now solves alike (0.0659).
  * `*HYPERELASTIC, MARLOW` and `USER` are commented out with the reason (ccx ran a material
    without stiffness, or stopped: 'no elastic constants').
  * ROTARYI elements off a rigid body ('*ERROR reading *ELEMENT') are left out with their
    `*ROTARY INERTIA`: with a note where no step is dynamic or a frequency step and no rotary
    body load acts, else warned and flagged.
  * Step-only cards before the first `*STEP` — `*MODEL CHANGE`, `*BASE MOTION`, and the history
    data ccx reads anywhere or not at all (`*CONTROLS`, `*FIELD`, `*CONNECTOR LOAD`, `*INERTIA
    RELIEF`, `*SELECT EIGENMODES`) — are commented out as other step data there are; `*RESTART`
    and `*CONNECTOR MOTION`, model data in Abaqus too, stay.
  * Collapsed M3D4 / M3D4R membranes are warned, and written as M3D3 under `--approximate`; the
    collapsed-shell table goes by ccx type for types it does not list, and any other collapsed
    4-node shell or membrane is warned (ccx: '*ERROR in gen3dnor').
  * Element types C3D10I, C3D8S, C3D8HS -> C3D10 / C3D8; S4RS, S4RSW, S3RS -> S4R / S3; CAX4I ->
    CAX4; B31OS, B32OS -> B31 / B32R (warping DOF dropped; B31OS may be ccx's U1 beam like B31);
    DS3, DS4, DS6, DS8 -> S3 ... S8 (ccx segfaulted on DSn; the S4 form gives the exact
    temperatures), each with what it loses. An unknown type takes its node count from its name
    (C3D27: 27) before its first line, which read C3D10I's two-line elements as 8 nodes.
  * An element-based `*FILM` or a `*SFILM` whose film coefficient names a `*FILM PROPERTY` gets
    the property's coefficient where every row gives the same one; else the line is left out
    with one reason in both forms (the element-based line stopped ccx).
  * A quoted name that needs no quotes ("O1", "NALL") is written without them in every card:
    Abaqus reads it as the unquoted name, ccx did not ('nonexistent orientation').
  * INPUT= is no longer inlined on the cards whose INPUT= ccx reads itself (`*SUBMODEL`,
    `*CRACK PROPAGATION`, `*HCF`, `*VIEWFACTOR`): `*SUBMODEL, INPUT=<global .frd>` keeps it, so
    the submodel runs; every other card's INPUT= file is inlined as before.
* **Connector sections in either order** — `_plan_connectors` reused the name of the dict that
  counts a node's rotating connectors for a connector's components, so a `JOIN`, `HINGE` or
  `CARTESIAN` section before a `BEAM` or `WELD` one on solid nodes raised `AttributeError`.
  Either order gives the same constraints.
* **Zero coefficients in `*EQUATION`** — the converter raised `ZeroDivisionError` on a zero
  coefficient where `*BOUNDARY` cards held the equation's other terms; a term whose coefficient
  vanishes is never chosen as the eliminated one now. ccx 2.23 and 2.24 stop (exit 255, no
  message) on a zero coefficient on the first term (a blank one too) and on an equation of
  zeros (which, before another equation, they take instead and hold its first DOF at 0): the
  first is written without its zero terms, the second dropped (both noted). A zero on
  a later term, which ccx takes, stays as written.
* **Elements on undefined nodes stop the conversion** — a beam or shell deck with one raised
  `KeyError` in a planner after a warning. Every deck with one now stops with exit 1 and no
  deck, naming the element and node (the instance's labels in an assembly), as Abaqus stops;
  `convert_file` / `convert_text` return a result that is not `ok`. Where the converter cannot
  read the records for certain (an element type whose node count it does not know, a gasket or
  cohesive element's `*ELEMENT, OFFSET=`), it warns and goes on.
* **Non-finite and oversized numbers** — `inf`, `nan` and `1e400` in mesh-generation cards
  (`OverflowError`), a `PERIODIC` amplitude's N, a `*SPRING, NONLINEAR` with no line holding both
  a force and a displacement, node coordinates (1e100 or more included), `*TRANSFORM`,
  `*INSTANCE` placements, orientation angles, distribution and rotary-inertia values, analytical
  surfaces, output frequencies and a `*NSET` / `*ELSET` `GENERATE` range of a billion members are
  now reported or left out with a warning, not raised.
* **Crash reports name their place** — the message and the `.log` of an internal error name the
  card (`*KEYWORD at file:line`) and the pass.
* **Initial temperature of the tied point mass's spring node** — added after the temperature fill,
  it had none and ccx stopped in `checktemp`; it now gets the default 0 (on a point mass tied to
  a cube corner, the same displacements as the load on that corner).
* **Set-based `*EQUATION`s on numeric-looking set names** — node sets named `E1`, `E2` passed for
  node numbers and went to ccx unexpanded, which stops on them; they are now expanded.
* **RF over node sets with tied copies** (task 193) — ccx's RF at a node of an element is its
  elements' forces alone, without what an `*EQUATION` carries there (a node of no element but a
  `MASS` gets the whole reaction). The routes that tie converter nodes to deck nodes register
  them (`_rf_ties`: slab top nodes, ply interface nodes of composite solids, continuum-shell
  edges and 20-node plies, truss end copies and hubs, pre-tension cut copies, quadratic
  membrane solid nodes; embedded nodes from `_embed_rows`). A `*NODE PRINT` of RF over a set
  prints `<set>_RF` instead: the set and every copy whose ties reach only its nodes of an
  element (`_rf_print_set`, noted); the BCs keep the deck's set. Copies tied to the set and to
  other nodes, and nodes a helper's scalar DOF carries a force to (springs and connector
  components through helper nodes, `_rf_lost`), are warned. Where the deck asks for RF, held
  nodes with such copies get one note (the `.frd`'s RF there is the node's own share); it
  replaces the quadratic membranes' warning. `validate_with_ccx.py tied_node_reactions`: the
  totals balance the applied load to 1e-13 on five routes (were 50 %, 120 %, 50 %, 48 % and
  100 % off), on ccx 2.23 and 2.24.
* **Split elements named by number** — `_element_pieces` maps a deck element's label to the
  ccx elements it became (the plies of `_plan_ply_split`); `*MODEL CHANGE, TYPE=ELEMENT` data
  lines use it (`_pieces_data`), as do element-labelled initial conditions and body loads.
  `validate_with_ccx.py ply_model_change`: a split element removed by label equals the plies
  written by hand (0 difference; was 2.7e-2).
* **Material cards ccx reads differently** — `*CONDUCTIVITY, TYPE=ANISO` is written in ccx's
  constant order (k11, k22, k33, k12, k13, k23; Abaqus gives k11, k12, k22, k13, k23, k33): a cube
  under a uniform gradient conducted 28, 97, 124 where the closed form is 23, 54, 101, on 2.23 and
  2.24 alike. `*ELASTIC` (`ANISOTROPIC`, `ORTHOTROPIC`, `ENGINEERING CONSTANTS`), `*EXPANSION`
  (`ORTHO`, `ANISO`) and `*CONDUCTIVITY, TYPE=ORTHO` were checked the same way and were right.
  `*HYPERELASTIC` gets its model keyword before `N` (ccx applies the parameters in order, a model
  keyword resetting N to 1: 0.463 for 0.585 on a two-term Ogden cube); `MODULI` is dropped from
  `*ELASTIC`, `*HYPERELASTIC` and `*HYPERFOAM`. Materials ccx stores under a prefixed name
  (Johnson-Cook: `JOHNSONCOOK<name>`; orthotropic with a user creep law: `ANISO_CREEP<name>`) and
  finds for a section by 9 characters of the name are renamed `M<k>_<name>`, all but the first of
  those that agree in 9 characters, after the converter's own material copies (two Johnson-Cook
  cubes yielded at 241 where one should at 838). `*CREEP`, `*HYPERELASTIC` and `*HYPERFOAM` with
  `DEPENDENCIES` are collapsed to the field's value as the other material cards (a creep law at
  field 0: CEEQ 0.1 for 1e-3). `*CREEP`'s `TIME` is dropped: Abaqus' default `TIME=TOTAL` is ccx's
  law; `TIME=CREEP` after a step without creep is warned with the factor (0.733 after a static step
  of period 1 before a `*VISCO` step of 10, m = −0.5) and flagged. A dropped `*VISCOELASTIC` says
  which moduli the material keeps (the `*ELASTIC` as given: long-term ones by default,
  `MODULI=LONG TERM`) and the factors 1/(1 − Σg_i), 1/(1 − Σk_i) of the instantaneous ones, and is
  flagged where a step of the deck uses another stiffness (Abaqus' static steps the instantaneous
  moduli, `*STATIC, LONG TERM` the long-term ones, other mechanical steps the viscoelastic
  response; frequency-domain data only in steady-state dynamics steps). `validate_with_ccx.py conductivity_aniso_order`, `hyperelastic_parameter_order`,
  `johnson_cook_material_names`.
* **Orientation systems** — ccx 2.23 and 2.24 read `SYSTEM=C...` as cylindrical and every other
  system as rectangular, point a on local x. `Z RECTANGULAR` (a on local z, b in the local x-z
  plane) is written as the rectangular card of the same axes (x = b less its z part, y = z x x),
  with `DEFINITION=COORDINATES` or `NODES`, an origin and the additional-rotation line; it passed
  as it was (5.65e-4 where the rectangular twin gives 1.41e-3). A `SPHERICAL` system, a
  `CYLINDRICAL` one with a nonzero additional rotation, and an additional rotation whose angle is a
  `*DISTRIBUTION` (`3, ANG`), where only plain `*SOLID SECTION`s name them, become a
  `*DISTRIBUTION` orientation of each element's axes at its centre, the rotation applied; a system
  goes this way only where a section's material depends on its axes, as isotropic ones lose nothing
  on the global axes written before. The angle distribution and its table get no card. A spherical
  card made ccx exit 255 (its centre, point a, at the origin), a distribution angle stopped it
  ('expected angle of rotation'), and a turned cylindrical system lost its rotation (reduced
  physics). The axes are one set per element, at its centre: where the system turns them by more
  than 5 degrees across an element (Abaqus takes them at each integration point), that is warned
  and flagged, as for shells; an element centred on the system's axis keeps the axis direction,
  defined there, and takes the others along the global axis least aligned with it, and one around a
  sphere's centre takes the axes at its first node, warned that no single set of axes represents it
  (both flagged). Composite `*SOLID SECTION`s whose orientation is the section's or the one every
  layer names take the per-element axes too: the ply split turns them by the layer angles about the
  orientation's rotation axis, which the per-element card keeps, as it keeps the system for `STACK
  DIRECTION=ORIENTATION` (with axis 1 the layers turned about the wrong axis, 0.25 to 0.47 off with
  CAE's `3, 0.`), and a system given by `DEFINITION=NODES` keeps its card (it was commented out).
  Where a shell or membrane section, another composite layer or another card names the orientation
  too, the solid sections get a copy of their own (`<name>_SOLID`; the shared card was written
  rectangular and ccx exited 255), and a distribution angle is left out for the others, warned and
  flagged. A spherical card that no card ccx reads names any more is commented out, and so is one
  whose points give no axes read as a rectangular system's, flagged where a card still names it: no
  degenerate card reaches ccx. A Z RECTANGULAR system given by a `*DISTRIBUTION` of points has each
  line converted (it was read as rectangular points, 0.716 off), one given by `DEFINITION=OFFSET TO
  NODES` is converted once, and a quoted `SYSTEM="Z RECTANGULAR"` is read as such. `SYSTEM=USER`
  (an ORIENT subroutine) is commented out and its sections name no orientation (reduced physics
  where their material depends on the axes); it went out without data and ccx stopped ('nonexistent
  orientation'). `LOCAL DIRECTIONS=n` is removed with its direction lines, noted. One reader each
  for `SYSTEM` and `DEFINITION` (`orientation_system`, `orientation_definition`) and for a
  distribution line's label (`_dist_targets`; no corpus deck changes by them). The
  additional-rotation note no longer names a ccx version and is not printed for a zero angle (every
  CAE deck has `3, 0.`). A `*TRANSFORM` without `NSET`, with an undefined or empty node set, with a
  `TYPE` other than R, C or S, or without a data line is commented out with a warning.
  `validate_with_ccx.py z_rectangular_orientation`, `spherical_orientation_solid` (twins with the
  axes written per element by hand; exact on both versions).
* **No output overwrites a file abq2ccx did not write** — `-o` equal to an input, or naming any
  existing file without the converter's header (an empty file aside), is a usage error (exit 2;
  `abq2ccx deck.inp -o deck.inp` replaced the deck); a default output `<input>_ccx.inp` that
  holds something else is not written (that deck fails, exit 1). Inputs whose outputs share a
  name (`a/m.inp b/m.inp --outdir out` left one) are a usage error, names compared as the file
  system compares them (case-sensitive macOS volumes included); an input given twice is
  converted once.
* **Converted decks are not converted again** — an input with the converter's header (a rerun of
  `'*.inp'` wrote `one_ccx_ccx.inp`) is skipped with one line (status `skipped`), or fails with
  exit 1 when it is the only input.
* **Unknown keywords** — a keyword that is none of Abaqus' or ccx's (before, "has no CalculiX
  equivalent", exit 0) is reported as unknown with the closest keywords, commented out and
  flagged (`unknown keyword *X`), and `--json` lists them (`unknown_keywords`); with `--strict`
  the exit code is 3, as for any finding. `*USER SUBROUTINE` is a keyword, and the lines of its
  Fortran that begin with `*` (continuations, comments) stay its data. A bare `*END` that ends a
  deck is dropped with a note. The `kinematic_all_dofs` example's heading no longer starts a
  line with `*KINEMATIC`, which was read as a keyword.
* **Exit codes** — a `--run` that could not run ccx or did not solve the deck exits with 5 (was
  1). In a batch a pattern no file matches now fails (exit 1, with a `--json` line and a summary
  row; was 0). A converted model without a node (an LS-DYNA deck, a part file without an
  `*INSTANCE`, a `*PART` without `NAME`) has status `empty`, exits with 1 and is not run (was
  "converted", 0); its deck is still written. When every input is skipped
  or unmatched the exit code is 1. A batch exits with its most serious code: 4, else 1, else 5,
  else 3. `--help` and the user guide list the codes.
* **`--json`** — every line has `exit_code`; a failed run has `run.error`; `ok` is false for any
  failure. `--summary /dev/stdout` (or stdout's file) with `--json` is a usage error (the CSV
  rows mixed into the JSON lines). The batch line counts converted, failed and skipped decks,
  failed ccx runs and decks with findings.
* **Flags that did nothing say so** — `--check` with `--run`, `-o` with `--outdir` and `--ccx`
  without `--run` print a line; `--strict --run` says why ccx was not run; a negative
  `--max-ply-elements` is a usage error.
* **Logs, `-o -` and Fortran comments** — a `.log` that abq2ccx did not write is not
  overwritten, with a message (its own: the whole first line of its logs and crash logs; a log
  from before 1.7, the report alone, only beside a deck it wrote); nor `--run`'s
  `<job>.ccx.log` unless it starts as `--run` writes it ("abq2ccx --run: ccx's output of
  <job>", new) or holds ccx's banner: ccx then runs without a log; `-o -` is a usage error
  (it wrote files named `-` and `-.log`); a keyword line ends a `*USER SUBROUTINE`'s source
  only with the keyword right after the `*` and, when it gives parameters, one the keyword
  takes or a value (`*     NODE, element numbers` and `*STEP, uses` are comments), and one
  warning names a line that starts with a keyword but is read as source.
* **Unreadable inputs** — a folder, a file without read permission or a binary file now fails
  with "cannot read …: why" (was "no Abaqus keywords found", with binary bytes echoed).
  Control characters and bytes that are no UTF-8 reach the terminal as escapes.
* **API** — `convert_text` reads the text through `read_blocks(name, report, text=, base_dir=)`
  instead of a temporary file in `base_dir`; the report names it `<text>` (`name=`).
  `Options`, `convert_file` and `convert_text` take `max_ply_elements`; `Result.reduced_physics`
  lists what `report.reduced` does. A second `convert()` on one `Converter`, which gave another
  deck, raises `RuntimeError`.

* **Speed and memory on large models** — the converted deck is unchanged except where said.
  A set whose `*NSET` / `*ELSET, GENERATE` ranges name labels the mesh lacks is not written
  out: each time it is read it holds the labels its ranges name then, in the places they would
  have written out (the converter's own nodes and elements too), so a range's length changes
  nothing (1e7 on 8 nodes: 7.6 s and 2.1 GB, now under 0.01 s; 1e9 converts). The labels of
  its ranges that name nothing are a note naming their number, each counted once (labels
  listed one by one that name nothing are still a warning); no planner sees them any more, so
  a `*TIE` slave surface on such a set is trimmed as on any other, `*NFILL` bounding sets no
  longer put nodes at the origin for them, no `*EQUATION` is written for them, and
  `*INITIAL CONDITIONS` no longer warn of them. `*ELCOPY` copies the elements its old set holds
  when the card is read, each once (Abaqus: those "that belong to this set at the time this
  option is encountered"); a set that named a copy's label had it copied again (`*ELSET`
  "5, 399999" shifted by 100: 16 000 elements for 4). A copy onto a label an element already has
  replaces that element, as Abaqus uses the last definition, with a warning per card. New node and element
  labels come from one counter (1 600 grounded connectors on 32 000 elements: 13.6 s → 1.1 s;
  4 000 springs on transformed nodes: 2.7 s → 0.5 s). Converted loads are looked up by node DOF
  (16 000 beam line loads: 22 s → 0.8 s), the equation pass no longer rescans an equation's
  terms or every later `*BOUNDARY` (a distributing coupling on 10 000 nodes: 11 s → 0.6 s), the
  material planners apply their card changes in one pass (2 000 materials: 4 s → 0.3 s), and the
  deck reader leaves no reference cycle (a conversion of a 35 000-node deck kept 6 MB).
* **Ply faces** — a surface or face load line naming a split continuum shell or composite solid
  by element number now names its ply solids by their numbers, and a set's face gets one element
  set, where each line made a set of its own (a 19 600-element deck: 3 `*ELSET` cards instead
  of 19 603). Loads and boundary faces are the same (same results on ccx 2.23 and 2.24); but a load
  a later step gave again on such a face or element, which went to ccx beside the earlier one,
  now replaces it (a two-step strip: step 2 was 48 % off).
* **Messages and flags that follow the target ccx version** (task 189, items A5 and A6). For
  a 2.24 target (`ccx_at_least("2.24")`), each probed on both versions:
  - no warning or flag for a turned ORTHO or an ANISO `*EXPANSION` under NLGEOM
    (`_check_nlgeom_expansion`: 2.24 computes both right) nor for an `*ELASTIC` beside an
    expansion that the converter cannot rewrite (`_fit_elastic_to_expansion`); the rewrites stay,
    exact on both, their notes say 2.24 reads both forms;
  - `*BOUNDARY, FIXED` on `*TRANSFORM` translations: the "held at the global component" warning
    and flag are 2.23's only (2.24's `bounadd.f` reads the local value); the helper node stays;
    the implicit-dynamic warning stays (2.24 answers an oblique BC the same way, probed);
  - `*DAMAGE INITIATION` kept on each material, one card per material (`_plan_material_cards`);
  - `*HYPERFOAM`, N=1 that cannot be rewritten: no flag (2.24 gives N=1 its stiffness); the
    `--abaqus-umat` U0 warning is 2.23's (the user guide's U0 step says so);
  - notes that say 2.24 does it right where the converter's form stays for both: the initial
    temperatures before `*TEMPERATURE, OP=NEW`, trusses numbered below the beams, the `*VISCO`
    initial increment below 1e-6 of the period, rigid couplings' knot beams;
  - `*ELASTIC` types ccx has not (TRACTION, LAMINA, SHEAR): 2.24's "unknown type" stop; 2.23's
    "ccx will reject TYPE=LAMINA" now says that 2.23 reads it as isotropic.
  - A `*KINEMATIC` of some translations on a shell/beam reference node: ccx 2.23 stops, 2.24 runs
    it but does not couple it reliably; warned and flagged reduced physics for 2.24
    (`_warn_rigid_unsupported`).
  - `validate_with_ccx.py`: `rigid_partial_shell_ref` (new, branches on the running ccx);
    `inclined_shell_expansion` converts for the running ccx.
  - Corpus: unchanged for 2.23; for 2.24, 56 decks' reports change in wording, no flag.
* **conda-forge's ccx 2.24 build** — it carries patches upstream's 2.24 sources lack:
  face-to-face contact reads a `PRESSURE-OVERCLOSURE=TABULAR` table (upstream's reads the point
  count from `plconloc(81)` and gives no contact force; probed: 4.29 against 0 on 2.23 and the
  tag), a rotational SPC on a plane-element node is ignored with a warning (a load there stops it),
  and malformed input ends in an `*ERROR`. For a 2.24 target the TABULAR warning names the builds
  and no longer flags reduced physics (still for 2.23); the plane-element rotation note names the
  builds that crash. New warning: a `*DYNAMIC` step after another step whose `*BOUNDARY` holds a
  knot or a beam node (any DOF) or a shell node's rotation, in a deck with an amplitude (the
  converter writes one for Abaqus' ramp): ccx's `knotmpc.f` leaves the amplitude numbers of the
  knot's SPCs unset and `tempload.f` reads them at the step's start, a crash wherever that memory
  holds a positive number (2.23 and 2.24 sources alike; macOS at random, 1-3 runs in 10; conda-
  forge's 2.24 on Linux and Windows every time in CI, `transform_knot_dynamic`). No corpus deck has
  the pattern. `docs/testing.md` says how to run the suite on that build (macOS arm64: every check
  passes).

* **ccx 2.23 defects that 2.24 fixes, flagged for a 2.23 target** (task 189, item 3, section E
  of the November review; nothing for 2.24), each with its rule in the docstring and probed on
  both versions:
  - E1 `_warn_223_dynamic_start`: a step ccx runs as implicit dynamics (`*DYNAMIC`, transient
    coupled) after a step that can leave stress (a load, a temperature, a heat load, a nonzero
    or moving BC; not a heat transfer step) or with initial stresses, on C3D8R, C3D20R, S4R, CPS4R,
    CPE4R, CAX4R, M3D4R or B31R (`E1_TYPES`; C3D8, C3D20, S4, S8R, CPS4, CPE4, CAX4, CPS8R,
    CPE8R, CAX8R, M3D4 right on both);
  - E2 `_warn_223_explicit_mass`: an explicit step with C3D8I, S4, B31 or B21 (SC8R written as
    C3D8I);
  - E3 `_warn_223_c3d8r_conduction`: two or more C3D8R, CPS4R, CPE4R, CAX4R or S4R elements and a
    step that solves for temperatures (one C3D8R is exact; C3D8 is no exact cure, so nothing is
    rewritten; a CPE4R square under a point flux converges to twice the temperature on 2.23);
  - E4 `_warn_223_f2f_quadratic`: a pair ccx gets as face-to-face whose surface has midside
    nodes;
  - E5 `_warn_223_modal_steps`: a modal step's `*CLOAD` on an `*EQUATION`'s dependent DOF with
    another MPC in the deck; a `*MODAL DYNAMIC` base motion or amplitude BC whose motion starts
    with a velocity jump (an acceleration, `*BASE MOTION`'s default, has none);
  - E6 `_warn_223_umat_orientation`: an ABAQUSNL material (`--abaqus-umat`) under an
    `*ORIENTATION` (`*DEFORMATION PLASTICITY` is written without its orientation already);
  - E7 `_warn_223_hyperfoam_temperature`, `_warn_223_temperature_op_new`.
  - Item 6: `Converter._reduces_223` / `Report.reduced_223` record the flags 2.24 would not
    have (also part 1's and PR 44's 2.23-only ones); the report's last line counts them,
    `--json` has `reduced_physics_ccx_223`.
  - `validate_with_ccx.py dynamic_from_stressed_state` (E1, converted for the running ccx).
  - For a 2.24 target an explicit-step hold or a zero velocity on a `*TRANSFORM` node's
    translation is written FIXED (`_holds_for_target`; 2.24 reads the local value), and cards
    that rely on 2.24 (that FIXED, a `*DAMAGE INITIATION` 2.23 would give to the last material)
    carry a "** abq2ccx: needs ccx 2.24" line; `--run` warns once when the ccx is older than the
    deck's target (a build that says "Version DEVELOPMENT" cannot be told, as before).
  - Corpus, default target: 11 decks get a flag (E3 7, E1 2, E2 1, E4 1), all parse-only; 48
    decks with the `TYPE=SOLUTION` flag get the count line.

* **Review follow-ups** (task 197; the list with each item's state is in the hand-over)
  - `handle_dashpot`: a `*DASHPOT` card whose DASHPOT1 / DASHPOT2 elements were all left out is
    commented out (ccx stopped on the empty set).
  - Composite solid sections on the per-element orientation route: on a cylindrical system
    without a turn (`3, 0.` or no rotation line), those whose layers turn the axes by an angle
    (`_layers_turn`; layers naming the section's orientation or leaving it blank keep ccx's own
    `CYLINDRICAL` card, exact), and a layup whose layers name another orientation (ccx exited
    201 on both).
  - `_check_mode_count`: a `*FREQUENCY` / `*BUCKLE` count that is not a positive whole number is
    warned (Abaqus rejects it, ccx stops).
  - `_warn_explicit_membranes`, `_warn_structural_base_motion`: membranes in an explicit dynamic
    step (a strip in free fall drops 0.36 of g t^2 / 2 on 2.23 and 2.24) and a modal
    `*BASE MOTION` on beam or shell nodes (no response on either) are flagged.
  - `_overclosure_as_hard`: `PRESSURE-OVERCLOSURE=HERTZ / JKR` (flagged) and `SCALE FACTOR` (a
    note) are written as HARD; ccx stopped for want of a law.
  - `handle_normal`: `*NORMAL, TYPE=CONTACT SURFACE` is commented out with what it is (it was
    reported as lines naming an element or node set).
  - `_table_temperatures` / `temperature_dependent` cover `*PLASTIC` (not Johnson-Cook or user
    hardening): without temperatures every node gets 0, so ccx reads the table at 0 as Abaqus
    (yield 10 at -100 and 30 at 100: 10 before, 20 now, on 2.23 and 2.24).
  - `_mohr_coulomb_last`: ccx gives `*MOHR COULOMB` to the last material it counts, so the
    Mohr-Coulomb material is written after the others (-100 before, -17.32 now on 2.23); with a
    `*SURFACE INTERACTION` (a material for ccx, counted after them) or two used Mohr-Coulomb
    materials it cannot be, warned and flagged. A Mohr-Coulomb material no section uses: its
    Mohr-Coulomb cards commented out (a note). ccx 2.23 gives `*DAMAGE INITIATION` to the last
    material too: for a 2.23 target another material's Johnson-Cook card is left out with its
    `DUCT` output (`_mc_last`), for a 2.24 one it is marked as needing 2.24.
  - `by_size` / `size_key`: equation terms ordered by size to 10 significant digits, equal ones
    in their given order (symmetric coupling nodes came in another order on Windows).
  - No false weights flag on the sources of a `*SURFACE, COMBINE` that only a distributing
    coupling reads (the combined lines carry the weights).
  - docs/compatibility.md: the unverified "rotation line from about 2.15" claim is removed.
  - Corpus: 2 decks change cards, neither gated: idaholab_fundation_norsand and
    idaholab_hopper_hypoplastic, whose Mohr-Coulomb material no section uses (its cards
    commented out: ccx gave them to the NorSand user material, and to a surface interaction);
    2 more only in a note's wording; no flag changes.

* **ccx 2.24 is the default target** (task 194) — `CCX_TARGET_DEFAULT = "2.24"`; a build that
  says "Version DEVELOPMENT", or whose version cannot be read, gets it too (the git sources have
  been 2.24 or later since its tag). A deck written for 2.24 and run on 2.23:
  - every card of the 2.24 deck that 2.23 runs to other results carries "** abq2ccx: needs ccx
    2.24", saying what 2.23 does with it: newly `*INITIAL CONDITIONS, TYPE=SOLUTION` in 2.24's one-card layout
    where 2.23 would lose values (more than one point, or state variables after the 6th that
    are not 0), and an explicit step's output `FREQUENCY` from 2.24's stable increment where
    2.23's gives another (`_group_control`: C3D8R-based elements 1.5 times, C3D8I-based 7.2
    times as many frames on 2.23; probed on a bar: 32 / 158 frames for 20); since task 189 the
    explicit-step FIXED on a `*TRANSFORM` translation and a `*DAMAGE INITIATION` 2.23 gives to
    the last material;
  - `Report.needs_224` (`_needs_224_cards`) lists those cards; the report notes them once,
    `--json` has `needs_ccx_224`, and `--run` on an older ccx warns once with them and
    `--ccx-version 2.23` (on a ccx whose version cannot be read: if it is a 2.23); the
    terminal's and the `.log`'s first line say the target.
  - Unit tests convert for 2.23 unless they name a version (the harness' `Opt.ccx_version`);
    `validate_with_ccx.py` (`TARGET`), `tests/test_corpus.py` (`gate_target()`, 2.23 without a
    ccx) and `tools/corpus_census.py` (per binary) convert for the ccx they run.
  - Corpus (1052 decks) and examples (76) against the 2.23 default: 0 errors; 85 decks change a
    card, the same 85 as converting one abq2ccx.py for both targets (50 `TYPE=SOLUTION`, 35
    explicit output `FREQUENCY`); 107 decks carry a mark: 78 of those 85 (in 7 the 2.24 form
    adds a line of zeros to one point's card, which 2.23 skips: no mark) and 29 whose one-point
    `TYPE=SOLUTION` card is the same for both targets, values 7+ not 0; 59 decks lose a 2.23-only flag (`TYPE=SOLUTION` 48, E3 7, E1
    2, E2 1, E4 1), none gains a 2.24-only one, 2 keep the hyperelastic D1 flag under 2.24's
    limit; no gated deck's flags change.
* **Kinematic couplings grouped by translations** — handle_coupling groups a *KINEMATIC COUPLING
  card's members by the translations they couple (a member of rotations only keeps a group of
  them) and ties each member's rotations on its own (_rotation_ties, as before per group): solid
  `1, 3` lines beside shell `1, 6` lines, in one card or two, and shells of `1, 6` and `1, 3`
  lines are one coupling (they were two: 27 % / 30 % off). _plan_shared_ref_couplings merges
  cards whose members couple the same translations and whose members with rotations the same
  rotations (a solid member's DOFs 4-6 match anything), writing the merged *KINEMATIC lines of
  those DOFs: a legacy card of solid and shell members beside a *COUPLING of the other shell node
  is one coupling (was 22 % off). The split warning no longer quotes "probed: 1-2 %" (such
  splits were 22-35 % off); the warning on a connector's fixed directions names the steps that
  leave node a's rotations free. `validate_with_ccx.py kinematic_coupling_cards_merged`: three
  more cases against the node-set card, 0 difference on 2.23 and 2.24.

* **ccx 2.24's own defects and what it reads that 2.23 did not** (task 189, items 4 and 5):
  - `_warn_224_dynamic_sizing` (A9 b): a 2.24 target (the default), an implicit dynamic step
    and only elements whose 2.24 `ipdyn` is below 8 with one of S4R, CPS4R, CPE4R, CAX4R, M3D4R,
    B31R (`IPDYN_224`, from allocation.f): warned, reduced physics; no cure is written (an
    unconnected held C3D8 makes 2.24 repeatable, but no reference tells 2.23's from 2.24's
    answer). The tag build and conda-forge's 2.24 give the same numbers to every digit (an S4R
    cantilever's tip 0.25028 alone, 0.50761 with the unconnected element; CPS4R 4.418e-3 /
    5.295e-3). Issue draft in the task notes. A9 (c): unit test of the split DOF ranges; A9 (d): the converter
    writes no `*COMPLEX FREQUENCY`.
  - A10 for 2.24 (the default): `A` kept in `*NODE FILE` / `*NODE PRINT` of a `*DYNAMIC` step in a deck with a
    penalty contact pair, the last pair card being ccx's type for the run (`_penalty_contact`).
    `*MPC LINK` under NLGEOM on rotating (beam or shell) nodes stays commented out and flagged
    for 2.24 too (`_link_mode`): 2.24 accepts the distance MPC there but stops (exit 201) as
    soon as the link turns (PR 66's review: B31 out of plane, S4, a pair at 0.4 % of the
    load). For 2.23: `_warn_223_jc_sections` where a shell, beam or membrane section is
    written (not a continuum shell's solid section), the `*NORMAL` beam warning in
    `handle_normal`. `CF` on a node-to-surface pair stays dropped (2.24 writes nothing there
    either, with a warning).
  - From PR 56's review: E1 and E7 as above (E7 compares the nodes the sets hold); E3 covers
    the reduced 2-D and shell elements; E4 counts C3D10T (the `TYPE=SOLUTION` mark and the single
    `--run` warning went into task 194).
  - From PR 63's review: an interaction whose material-1 constant is between 1 % and 3 % of the
    softest contacting body's (`STICK_SLOPE_WARN`, set by PR 66's review; not repaired: 2.23's
    value stays) is warned and flagged where it uses ccx's defaults (probed: a steel block
    pressed and slid, at 2 % the friction force at Abaqus' elastic slip 2.48 of mu N 3 and the
    block sinking 3.7 times as far as with the steel first, at 5 % mu N and 2.0 times); in the
    corpus the two louisepb dry-fibre decks (1.5 %). A HARD or LINEAR card
    with data whose K or tension is not positive takes them from the repaired body too; the
    `ELASTIC SLIP` / `SLIP TOLERANCE` note says what replaces them; a first constant that is no
    number is named so; a user material first is named as such; a multi-point `TYPE=SOLUTION`
    card whose state variables after the 6th are lost on 2.23 in any form says so.
  - From PR 66's review: E1 counts every load card the converter handles that can leave stress
    (`*SFILM`, `*SRADIATE`, `*DSFLUX` and the connector cards were missing) and any
    temperature-displacement step of a deck with `*HEAT GENERATION` (alexasafonov_pultrusion
    regains its flag); wording: `*NORMAL` at one node "varies by deck", the A9 (b) numbers "for example",
    the warning for a first constant that is no number no longer says "frictionless".
* **Report: one order, grouped texts, `--brief`, false flags** (task 192)
  - `Report.groups()`: the terminal (`console`), the `.log` (`text`) and the deck header
    (`header_comment_lines`) give the reduced-physics summary, then the warnings, then the
    notes, each in the order reported; an equal text is one item with its places
    (`places_text`: "f.inp: lines 5, 9, 12 and 2 more"); `summary()` counts those items. The
    JSON `entries` keep one entry per report call.
  - `--brief` / `Options.brief` (`Report.brief`): on stderr each message's first sentence
    (`first_sentence`) and a line saying where the full text is.
  - Ten long messages (assembly flattening, the PRESELECT energy totals, fixed mass scaling, the
    explicit coupled step, `*KINEMATIC` without DOF lines, loads not exact under NLGEOM, the
    planar model, redundant equations, rigid-element skins, `*ELASTIC, DEPENDENCIES` with field
    variables) end with their `docs/compatibility.md` row (`DOCS_ROWS`), the evidence moved
    there.
  - No warning or flag on exact conversions: a velocity / acceleration BC on a `*TRANSFORM`
    node (ccx 2.23 and 2.24 follow each DOF's own amplitude there; probed: two amplitudes on
    local DOFs 1-2, exact); `C3D8T` -> `C3D8` (a note: the step decides); a spring, dashpot,
    gap, connector or point mass between two corners of an upgraded shell edge
    (`EDGELESS_TYPES`); `<x> used but not defined` from `*HEADING` text. `*CONNECTOR BEHAVIOR`
    and `*CONNECTOR MOTION` cards the connectors carry, or that change nothing, are commented
    without counting as commented cards (`_commented(counted=False)`).
  - Notes left out where nothing is lost: `*END ASSEMBLY dropped` (the flattening's note says
    it), XFEM output variables in a deck without `*ENRICHMENT`.
  - Already gone on main: the `*KINEMATIC` rotation-line flag (PR 49), the heading of
    `kinematic_all_dofs` (reworded; Abaqus too reads a line whose first non-blank character is
    `*` as a keyword), the springs note on connectors without springs, the `*EL PRINT`
    POSITION note, the additional-rotation note; the `*TIE` node-based-master note goes with
    the tie work.
  - Test: the bundled examples carry only the flags and warnings their names or headings show
    (`EXAMPLES_WITH_FINDINGS`, with their counts); every other example passes `--strict`.
  - Corpus (1052 decks) and examples (76) against 8cb2305: no card changes (the decks compared
    without their comment lines); 964 decks change only in their report (order, grouping,
    wording); no reduced-physics flag changes; 60 decks lose the coupled-element (`T` suffix)
    warning, now a note, and one of them now passes `--strict`.
* **Contact defaults repaired where ccx's material-1 value is degenerate** (task 195) —
  `_contact_defaults` (was `_friction_slopes`) writes the stick slope ccx 2.23 takes,
  `elcon(1,1,1) / 2`, but where material 1 is one of the converter's force-free helpers
  (`HELPER_MATERIALS`: `ABQ2CCX_KNOT`, `ABQ2CCX_RIGID`), its first constant is not positive
  (one that is no number, a template's `#E`, is left: ccx stops on it), or it is below
  `STICK_SLOPE_FLOOR` (1 %) of the smallest first constant of the materials under the
  interaction's `*CONTACT PAIR` surfaces (`_contact_bodies`; helpers and `*USER MATERIAL`s are
  no reference), both of ccx's material-1 defaults come from that softest body (no such body:
  the deck's softest own material): the slope half its first constant, and a
  `PRESSURE-OVERCLOSURE=HARD` card without data (ccx: LINEAR, K 50 elcon(1,1,1), a tension
  elcon / 70000, c0 1e-3; surfacebehaviors.f, the same in 2.23 and 2.24, set before the pair
  type is known) written as LINEAR with those constants. One note per interaction names ccx's
  values and the ones written (for a 2.23 target: the results change against earlier
  versions). An interaction no pair names, a deck's own LINEAR / EXPONENTIAL / TABULAR / TIED
  card and a HARD card with data stay. `ccx_material_constants` reads every material's first
  constant as ccx does (`ccx_first_material` uses it). Probed (a block pressed and slid,
  slopes 1e-3 to 1e13 on 2.23 and 2.24): the friction force is slope x slip x area up to mu N
  on both; a slope of E / 210 reaches mu N within 20 Abaqus elastic slips, E / 2100 reaches 75 %
  of it after a tenth of the element; a large slope stopped node-to-surface contact only
  beyond 5e3 x E; with a soft first material (K 50 x 0.21) the block sank in by p / K and
  rocked on its normal springs, whatever the slope. A twin with the materials in the other
  order gives the repaired deck's numbers to every digit (node-to-surface and
  surface-to-surface, 2.23 and 2.24). `validate_with_ccx.py friction_slope_knot_first` (new): a
  block on HARD contact, the knot material first, against that twin: normal approach 1.19e-6,
  side movement 2.1e-5 under half its friction limit, mu N sliding, all the twin's, on 2.23 and
  2.24; the converter before stopped on both ("too many cutbacks": the block sank in and slid
  off). Corpus: 3 decks change, none gated: `torkian_tennis_surfcav` (the knot material first:
  slope 0.5 -> 50, K 50 -> 5000; it stops on both ccx anyway, explicit with knot MPCs),
  `sahmotaman_coldforging` / `_upsetting` (a one-constant user material first: slope 0.5 ->
  105000, K 50 -> 1.05e7; a stock ccx stops on the user material). `wang_s_lab_kirisoro`
  (5e-21) and `jasiuk_research_group_boundarycond_2` keep theirs: no contact pair uses their
  interaction (their general contact is dropped); `lcharleux_indentation_axi_target` (`#E`)
  is left.
* **PR 60's review on a 2.24 target** — `_check_223` runs the `_warn_223_*` checks (E1-E7) for a
  2.24 target as for 2.23, takes their warnings and flags back and keeps what they found in
  `Report.would_223`: one note "On ccx 2.23 this model would hit k known defect(s) ...: convert
  with --ccx-version 2.23 to see them", `--json` `ccx_223_defects`. A one-point
  `TYPE=SOLUTION` card with state variables after the 6th (the same card for both targets: 2.23
  loses them in either) is marked "in any form" and gets no advice to convert for 2.23
  (`Report.needs_224_any`). The note on marked cards and `--run`'s warning say per kind what
  2.23 does (`Report.needs_224_effects`: for an explicit output FREQUENCY only more frames).

## 1.7.0 (November 2026)

### Overview

* **More correct answers.** A base excitation's scale factor (`*BASE MOTION, SCALE=`), which ccx
  ignored, now reaches ccx: a shaker run at 45 g responded as to 1 mm/s². A connector load or
  motion whose connector cannot be converted is now left out with it, and reported, instead of
  being written onto a node attached to nothing, where ccx dropped it without a message.
* **Steady-state dynamics.** A frequency response after a preload now uses the prestressed modes,
  as in Abaqus (ccx needs `PERTURBATION` on both steps; the converter dropped it). A step with
  several frequency bands computes all of them (ccx read the first only), a range from 0 Hz
  under a base acceleration no longer gives NaN, and Abaqus' total displacement `TU` is
  written (ccx's `U` there is the total one; a request for the relative `U` is warned).
* **Fewer ccx failures.** Models whose part, instance, material or set names hold a comma (as
  CAD imports often name parts) now run: ccx read such a name only up to the comma, so sets of
  different parts merged and ccx stopped, or silently used one part's section for another's. A
  point mass on a distributing coupling's reference node (a test mass on a shaker table) no
  longer stops ccx.
* **Leaner tie output.** A `*TIE` whose slave surface reaches far beyond its master (a whole plate
  tied to a small shroud) is written with only the slave faces near the master: ccx printed a
  warning for every other slave node (87541 of them, 15 MB of output, for one shaker model) and
  tied none of them, as Abaqus does not either. The answers are unchanged.
* **A readable report.** The terminal report now opens with the converter's version, the
  model's size and where the full report is, lists the reduced physics, numbers the warnings,
  puts each entry under its place in the deck and wraps it to the terminal, and shows repeated
  output-variable notes once. The `.log` names the version too.

### Details

* **Terminal report** — stderr shows a header (`abq2ccx <version>: wrote <output> from <deck>`,
  the node and element counts, the warning / note / commented-card counts, the `.log`), the
  reduced physics as a list, the warnings numbered and then the notes, each under its
  `file:line` and wrapped to the terminal's width (60 to 120 columns), entries `Output variable
  X <the same rest>` of one card as one `Output variables X, Y, ...`, and the instance map with
  each `old -> new` pair on one line. The `.log` keeps one line per entry, now under a line with
  the version; the deck's `**` header is unchanged.
* **`*TIE` slave surfaces trimmed** — ccx 2.23 ties only the slave nodes it finds a master face
  for within the position tolerance, and prints 'no tied MPC generated ... no opposite master
  face' for every other one; Abaqus ties none beyond the tolerance either. A tie whose slave
  surface (on solid elements, or a node surface) has faces with no node near the master now
  uses a surface of the others: a node is near where it lies in a master facet's bounding box
  grown by the tolerance (none given: the facet's extent), a tenth of the facet (ccx's in-face
  tolerance) and a shell master's half thickness and offset, outside which no point is within
  the tolerance of the facet (`validate_with_ccx.py tie_slave_trimmed`: the same answer, 16
  warnings instead of 112). The master must be on solids or on conventional shells with a
  section thickness (not `NODAL THICKNESS`), whose expanded faces that bounds; the deck's own
  surface stays for other cards.
* **Names with a comma** — Abaqus reads a comma inside a quoted name as part of the name
  (`*Part, name="COLD PLATE, ASSY-11"`); ccx 2.23 splits a card at every comma, quotes or not,
  and read `ELSET="PLATE, A"` as set `"PLATE` plus an unknown parameter. Names that agree up to
  their comma became one set: a solid and a shell part stopped ccx on their sections, two solid
  parts ran with the later section on both. The converter's own data-line readers split there
  too. Every quoted name with a comma is now written with `_` for it (and the blanks around it),
  the same in every card that names it, before the conversion reads the deck; a name another
  quoted name already has gets `_2`. `*HEADING` text and file names stay as they are
  (`validate_with_ccx.py assembly_comma_names`).
* **A mass on a distributing coupling's reference node** — the coupling is written as
  `*EQUATION`s, and ccx 2.23 stops on a node with `MASS` elements alone that only equations tie
  ("coefficient should be 0": `add_sm_st` in a static step, `add_sm_ei` in `*FREQUENCY`). Such a
  node now gets a `SPRINGA` of stiffness 0 to a new node held in DOFs 1-3 (again after
  `*BOUNDARY, OP=NEW`), as connector nodes already did; it changes nothing (the same static
  displacements as without the mass: `validate_with_ccx.py distributing_mass_ref`).
* **Large distributing couplings with a mass or spring warned** — ccx eliminates such a
  coupling's reference node through its `*EQUATION`s, so an element on the node couples every
  pair of the coupling's n DOFs: a dense block of about n² / 2 matrix entries, which ccx stores
  and factors in full (a test mass on a 6480-node coupling: 189 million entries, more than the
  rest of the model, and out of memory before the solver). Above 10 million entries the report
  now warns with the numbers, and names a coupling on fewer nodes, or a `*KINEMATIC` one where
  the attachment is stiff, as the remedy.
* **`*BASE MOTION, SCALE`** — Abaqus multiplies a base motion's amplitude by `SCALE`; ccx 2.23
  reads no such parameter and ignored it with a warning, so a steady-state or modal base
  excitation ran at the amplitude alone (a shaker deck at `SCALE=441292`, 45 g in mm/s², came out
  441292 times too small). The card now names a copy of its amplitude scaled by the factor: the
  point-wise forms' SCALEY and SHIFTY, the analytic forms' (PERIODIC, MODULATED, DECAY) amplitude
  terms. One without an amplitude, or on a definition the converter cannot scale, is warned, as
  reduced physics.
* **Steady-state dynamics on prestressed modes** — ccx 2.23's `*STEADY STATE DYNAMICS` reads the
  modes of a perturbation `*FREQUENCY` step when its own `*STEP` card has `PERTURBATION` too; the
  converter dropped `PERTURBATION` from the frequency step instead (the preload's stress
  stiffness lost, as reduced physics). It is now kept, and written on the steady-state steps that
  read the modes (`validate_with_ccx.py ssd_prestressed_bar`: a bar stretched under NLGEOM, 83.15
  Hz against 53.72 Hz unstressed, superposed by the steady-state step). Modal dynamics, where ccx
  2.23 segfaults with it, and complex frequency steps keep the old behaviour.
* **Steady-state frequency ranges** — ccx reads one `*STEADY STATE DYNAMICS` data line and
  neither `FREQUENCY SCALE` nor `INTERVAL`; a step with several ranges (resonance bands) computed
  the first only. Such a step now becomes one step per range, with the step's loads, base motion,
  damping and output requests; the two parameters are dropped, noted (ccx divides each range at
  the eigenfrequencies inside it, where Abaqus' `INTERVAL=RANGE` spreads the points evenly).
* **Base motion output and 0 Hz** — ccx's `U` in a steady-state step with `*BASE MOTION` is the
  total displacement, base included (Abaqus' `TU`; Abaqus' `U` is relative to the base). `TU` is
  now written as `U` and a `U` request warned; a range from 0 Hz under a base acceleration starts
  at 1e-3 of its upper bound, as ccx's total displacement is infinite at 0 Hz (it wrote NaN).
* **A shaker-table example** — `examples/shaker_assembly.inp`, a small model in the form of an
  Abaqus/CAE export with the features of a real shaker deck: C3D10 parts whose names hold a
  comma, an S8R + `STRI65` shroud tied to the plate, `AXIAL` bolts on kinematic couplings with an
  `INFLUENCE RADIUS` preloaded under NLGEOM, a test mass on a distributing coupling, a Lanczos
  `*FREQUENCY` step and `*STEADY STATE DYNAMICS` steps under `*BASE MOTION`
  (`validate_with_ccx.py shaker_assembly`: both conversions solve every step, the preload acts
  with `--approximate`, and the base excitation's scale reaches ccx).
* **Connector loads and motions of connectors left out** — a history `*CONNECTOR LOAD` or
  `*CONNECTOR MOTION` became a `*CLOAD` / `*BOUNDARY` on a helper node, which the connector's
  `*EQUATION`s tie to its component. Where the connector itself was commented out (an `AXIAL`
  bolt with a preload under NLGEOM, say), the helper was tied to nothing and ccx dropped the
  load without a message. The lines are now left out with the connector, warned, and the deck
  counts the lost load or motion as reduced physics.

## 1.6.0 (October 2026)

### Overview

* **More of a deck converts.** Features that were left out now convert: initial soil
  (geostatic) stresses, geometric imperfections, embedded reinforcement such as rebar and fibres,
  springs and dampers in connectors, material data that depends on field variables,
  element-by-element orientations and property values, integrated section forces, stiffness and
  mass matrix export, centrifugal and rotary-acceleration loads, and mass scaling. With
  `--approximate`, Abaqus general contact and explicit coupled thermal-structural steps now run
  as approximations.
* **More correct answers.** Many models that ccx ran without a message but with a wrong answer
  now give the right one, or are clearly flagged. The fixes cover temperatures in shells and
  beams, point masses, shell nodes joined to beams or rigid parts, trusses next to clamped beams
  and shells, ties between shells and solids, contact pressure and heat-conductance tables,
  damping, boundary conditions in local axes, several load cases in one step, and loads on
  quadratic plane and axisymmetric elements. Shells the converter upgrades to quadratic elements
  now follow the curved surface instead of forming flat facets.
* **Clearer labels.** Elements that ccx runs stiffer than Abaqus (bricks with creeping or nearly
  incompressible material, triangular shells, plastic shell sections) are now marked as reduced
  physics, each with an `--approximate` alternative. So are creep laws that ccx quietly speeds
  up when the deck's units make the creep constant very small.
* **Fewer ccx failures.** More inputs on which ccx stopped, crashed or printed without end are
  now written in a form it runs, or warned about. Creep analyses with high stress exponents run
  to the end instead of stopping.
* **Easier to use.** Warnings give the file and line of the card they are about. `--run` shows
  ccx's output as it runs, keeps a log file and takes a time limit (`--timeout`). Batch runs
  write one JSON line or one spreadsheet row per deck (`--json`, `--summary`). Assembly decks
  convert about 17 % faster, in up to a third less memory. A new script builds ccx with a deck's
  Abaqus UMAT in one command.
* **Tested on real decks.** Of the 1052 public Abaqus decks the tests use, 181 now solve their
  own problem in ccx 2.23 (177 in 1.5.0).

### Details

* **Steady-state dynamics: BC values and `DIRECT`** — Abaqus' mode-based (and subspace-based)
  `*STEADY STATE DYNAMICS` ignores a nonzero `*BOUNDARY` value: nodes move there only through
  `*BASE MOTION`. ccx 2.23 applied it as a prescribed motion and carried it into the next
  steady-state step. Such values are now written as 0 (the DOF held), warned, also in a load
  case, where Abaqus accepts no BC at all. `*STEADY STATE DYNAMICS, DIRECT` was passed through,
  and ccx ran its mode-based form instead (or stopped without a `*FREQUENCY` step): ccx 2.23 has
  no direct solution, so the step is now commented out, with `*NO ANALYSIS` (ccx stops there),
  as reduced physics.
* **Norton creep below ccx's floor flagged** — ccx 2.23 raises a Norton law's A t^m to at
  least 1e-20 (t the total time) on an isotropic `*ELASTIC`, without a message: a deck in Pa
  and s, whose A is far smaller, creeps up to 1e24 times too fast. Where that raises a creep
  step's creep strain by more than 0.1 %, the report now gives the factor and the step, and the
  deck counts as reduced physics. Units with a larger A avoid it (MPa for Pa).
* **Element weaknesses flagged** — three ccx 2.23 element behaviours that counted as faithful are
  now reduced physics, each with an `--approximate` cure. `C3D8`, and `CPE4` / `CAX4` with
  creep or a Poisson's ratio from 0.475 (as with plastic flow), lock where the material keeps
  its volume (a thick cylinder creeps at 0.003 of its steady rate on 4 elements through the
  wall): `--approximate` writes `C3D8I` / `CPE8R` / `CAX8R`. `S3` / `S3R` run as one `C3D6`
  wedge, which locks in bending on flat and curved shells (the Scordelis-Lo roof: 0.12 of its
  deflection on 8 × 8 squares): `--approximate` writes `S6`. A plastic `*SHELL SECTION` is
  integrated at 2 Gauss points through the thickness (Abaqus: 5 Simpson points), so it carries
  1.155 times the fully plastic moment: `--approximate` writes a composite of 2 equal layers. A
  composite section's plastic layer that the section's middle crosses is flagged too (one layer:
  1.155 against Abaqus' 0.667 times that moment), and C3D8 / CPE4 / CAX4 of a user material
  get a note. Plasticity counts only in a deck with a step that can yield.
* **Geostatic initial stresses and steps** — `*INITIAL CONDITIONS, TYPE=STRESS, GEOSTATIC` was
  commented out. It is now written at each of ccx's integration points: the vertical stress
  linear in the elevation (z in 3-D, y in plane and axisymmetric models) through the card's two
  points, the lateral ones K1 and K2 times it. A linear `*GEOSTATIC` step of a model without
  pore pressure elements becomes a `*STATIC` step (it was `*NO ANALYSIS`, where ccx stopped):
  a soil column under gravity with its geostatic stresses stays put. With pore pressure, `UTOL`
  or a nonlinear step the step stays as it was, and the warning now says why.
* **Warnings and notes say where the card is** — a report entry about one card starts with its
  file and line (`mesh/part.inp:120: ...`; an `*INCLUDE` file relative to the deck's folder), in
  the report, the converted deck's header and `--json` (`location` in each of `entries`, null
  for an entry about no one card). Lines count through `*INCLUDE` and `*PARAMETER`, and a card
  the converter makes from another (an instance's copy of its part's cards) points to that card.
  A file name that is not UTF-8 (Linux) is shown with its bytes escaped, `caf\xe9.inp`.
* **Field-dependent material data at each element's field values** — material cards with
  `DEPENDENCIES=n` were collapsed to field 0, and `*INITIAL CONDITIONS, TYPE=FIELD` / `*FIELD`
  commented out as reduced physics, since ccx has no field variables. Where the deck sets the
  values itself, each material's tables are now interpolated at its elements' values as
  Abaqus does (linear in each variable, the last first, held beyond the table; temperature
  and hardening columns kept exactly), one material copy per distinct state
  (`{material}_FIELD<k>`), each section split by element set. Exact where every node of an
  element has the same values all the analysis long (a `*FIELD` applied at once at the start
  of step 1 included); warned as reduced physics where the nodes differ (their mean), a shell
  or beam section varies through its thickness, or a step changes the values (those at the
  end of step 1). User-set fields (USDFLD, `*FIELD, USER`, `FILE=`) keep the field-0 collapse.
  `*EXPANSION, FIELD=n` (field expansion), which ccx read as a thermal expansion (100 times the
  thermal strain), is commented out: exact where field n keeps its initial values, else reduced
  physics, and the field cards then count as reduced physics too.
* **`*IMPERFECTION` converted** — it was commented out (reduced physics). Data lines and an
  `INPUT=` file (node and shift, `SYSTEM=R`, `C` or `S`) now move the `*NODE` coordinates: the
  deck's own geometry. `FILE=job, STEP=n` takes modes or a static solution from another job's
  results, which ccx cannot read: `--run` first converts and runs that job's deck, `job.inp`
  next to the deck, as `<output>_imperfection.inp`, then moves the nodes by its modes (each
  scaled to a largest displacement component of 1.0, as Abaqus scales them; the sign of a mode,
  which neither code fixes, is warned) and runs the deck. A node shifted twice, on one card or
  two, gets the sum, which Abaqus does not document: reduced physics.
  It does so only for the same mesh and a `*BUCKLE`, `*FREQUENCY` or general `*STATIC` step,
  and not where ccx's buckling factors may not be the lowest; it says why otherwise, and the
  deck runs on its perfect geometry. Without `--run` the card stays commented out and names the
  deck to supply.
* **OFFSET TO NODES orientations, value distributions, integrated output** — three cards that
  were commented out now convert, the first two exactly. `*ORIENTATION, DEFINITION=OFFSET TO NODES` (a
  rectangular or cylindrical system) becomes a `*DISTRIBUTION` orientation with each element's
  own axes from its local nodes; ccx stopped on the sections that named it. A `*DISTRIBUTION` of
  a shell's thickness or offset, a composite layer's thickness or angle, a membrane's thickness,
  or a solid's `*ELASTIC`, `*DENSITY` or `*EXPANSION` gives one section per distinct value on
  its own element set, with a material copy per distinct property values; ccx used the
  data-line thickness, or stopped on the distribution name. `*INTEGRATED OUTPUT` (with its
  `*INTEGRATED OUTPUT SECTION`) becomes `*SECTION PRINT` on the surface: the total force, the
  moment about the origin and the area in global axes. ccx integrates the stresses extrapolated
  to the face's nodes, Abaqus the elements' internal forces: the same on a uniform stress,
  0.004 % low on 2 × 2 × 2-point elements, further off where the stress varies sharply. A
  reference node's moment, an orientation's axes and `SOCF` are noted: ccx prints none of them.
* **Recorded suspects probed** — a heat load of an earlier step from another source (a node,
  element or set as written) on the node DOFs or faces a later step loads is given again
  there, as Abaqus adds the two (ccx kept only the later value: 14-67 % off); two film
  conditions on one face become one exact film. A radiation condition, or another amplitude,
  is warned. A `*DSFLUX` / `*SFILM` / `*SRADIATE` whose faces another card also loads is now
  converted (it was commented out). A `*STEP, PERTURBATION, NLGEOM=NO` after an NLGEOM step
  drops the NLGEOM=NO, as Abaqus keeps NLGEOM and linearizes about the deformed base state (ccx
  ran a static perturbation step linear: a taut string 12x too soft). A rotation BC on a member
  of a rigid body, kinematic coupling or `*MPC BEAM` whose reference node has a `*TRANSFORM` now
  follows the same rules as without one: it was kept silently, also under `--approximate`. S8R
  elements with two opposite free edges (a strip one element wide) are warned in models with a
  step ccx iterates, where ccx's C3D20R expansion drifts (9-410 % off). Two suspects proved
  exact and are unchanged.
* **Assembly decks convert faster, in less memory** — an instance's mesh is no longer written
  out as text and read back, mesh cards are read a line at a time, and the mesh takes less
  memory per node and element: about 14 % less CPU time over the corpus's 1052 decks (17 % on
  its 661 assembly decks) and 12–34 % less peak memory on the largest assembly decks. The
  converted decks are the same, byte for byte.
* **Explicit coupled temperature-displacement steps under `--approximate`** — ccx 2.23 has no
  explicit coupled step, so `*DYNAMIC TEMPERATURE-DISPLACEMENT, EXPLICIT` stops ccx (`*NO
  ANALYSIS`; the warning now names `--approximate`). With `--approximate` it becomes ccx's
  transient `*COUPLED TEMPERATURE-DISPLACEMENT`, which ccx solves implicitly with the model's
  mass (not scaled away as for Abaqus/Standard's coupled step): the deck's period, increments
  from 1/100 of it (or its maximum increment) down, and Abaqus/Explicit's rules — NLGEOM by
  default, no increment limit, a displacement BC without amplitude held, 20 output intervals.
  Flagged `[APPROX]`: explicit time integration and the heat of plastic work are lost. 19 of
  the corpus' 28 such decks without user materials solve this way, the single-element ones in
  under a second (ccx's explicit form took 5–30 minutes per element). Where ccx's implicit
  dynamics runs 2-D elements with half their mass, this step is flagged too.
* **One output interval** — `*OUTPUT, NUMBER INTERVAL=1` (or a `TIME INTERVAL` of the step's
  period) was written as `*TIME POINTS, GENERATE` from the period to the period, on which ccx
  2.23 stops; it is now the step's end alone.
* **Held BCs at converter-added nodes in Abaqus/Explicit's first step** — a displacement BC
  without amplitude, whose value Abaqus/Explicit ignores, holds the DOF at 0 in the deck's first
  step; a midside node between such a node and a moved one now gets the interpolation, where it
  was left free (warned).

* **Batch triage, crash reports, ccx install hint** — `--json` prints one object per deck per
  line (JSON Lines), now with the deck's `status` (`converted`, `reduced`, `commented` or
  `failed`) and `reduced_physics`, and a line with `error` for a deck that failed (none was
  printed). `--summary FILE.csv` writes a row per deck: status, counts, reduced physics, and
  with `--run` ccx's status and the last step's digest line; it overwrites no deck, input or
  other file (`--summary *.inp` is a usage error), replaces `FILE.csv` when the batch ends
  (`FILE.csv.part` holds the rows meanwhile; a pipe or device such as `/dev/stdout` is written
  directly), and puts `'` before a cell a spreadsheet would read as a formula. An internal
  error (exit 4) writes its traceback into the `.log` (with
  `--debug` also to stderr; the home folder written `~`) and points to the issues page;
  it suggested PYTHONFAULTHANDLER, which could not show it. `--run` without a ccx, and its
  version warning, say how to get ccx 2.23: `conda install -c conda-forge calculix=2.23`. The
  `--approximate` help and the user guide now name the same reframings, and the guide all of them.
* **Blank fields read by position on more cards** — a blank field before a used one was
  dropped and the next field read in its place. These cards now read it as Abaqus does (0, or
  the field's default): `*CREEP` m (a blank m before the temperature warned of strain
  hardening), the `*SHELL SECTION` thickness (with NODAL THICKNESS the integration-point count
  was written as the thickness), `*NORMAL` components (left out of a midside node's normal),
  `*EQUATION` coefficients, `*TRANSFORM` axes and orthotropic / anisotropic `*ELASTIC` constants
  in the converter's planners, analytical `*SURFACE` coordinates (the surface was rejected), and
  a rotated instance's `*DISTRIBUTION` rows. A blank first DOF on a `*KINEMATIC`,
  `*DISTRIBUTING` or `*KINEMATIC COUPLING` line couples all DOFs, as Abaqus documents; the last
  DOF alone was coupled, and ccx 2.23 stops on such a `*DISTRIBUTING` line passed through.
* **Midside nodes follow a BC that moves one end** — a node the converter adds between two
  (the midside nodes of upgraded shells and beams, ply interface nodes) got a `*BOUNDARY` line
  only from a card that gave both of its end nodes a value. A card that moves one end now gives
  it the interpolation with the other end's BC in force, across cards and steps (`OP=NEW` and
  linear perturbation steps as Abaqus applies them): before, the node kept an earlier step's
  value, or stayed free where two cards held the ends, and the edge kinked (an S8R strip's
  midside node at 0.1 for 0.05). Where the other end's BC varies on another amplitude, or its
  value is unknown (`FIXED`, `USER`, a velocity), it is warned as reduced physics.
* **Body loads and mass of 2-D quadratic elements** — ccx 2.23 integrates `GRAV`, `CENTRIF` and
  `BX` / `BY` on `CAX8R` / `CPE8R` / `CPS8R` at 2 × 2 points, Abaqus fully: on elements whose
  midside nodes lie off the middle of the edges, axisymmetric ones other than parallelograms,
  and under `CENTRIF` on axisymmetric ones, ccx moved part of the load between the nodes
  (0.13–0.38 % of the displacements on 3 × 4 meshes). Such lines now become consistent nodal
  forces; a set's other elements keep the line, and `CENTRIF` under NLGEOM stays, warned. So does
  a load whose forces would share a node DOF with the deck's own `*CLOAD` in a deck of several
  steps, or with another load on another amplitude, or that a static perturbation step changes
  while the base state holds it on another amplitude (ccx keeps one value and amplitude per node
  DOF). Mass: an implicit `*DYNAMIC` step in ccx 2.23 runs `CPE4` / `CPS4`
  / `CAX4` / `CPE8R` / `CPS8R` / `CAX8R` with half their mass (vibrating √2 times faster): no
  card gives ccx another mass matrix, so that is now flagged reduced physics. `*FREQUENCY`
  integrates the mass of `CPE8R` / `CPS8R` / `CAX8R` / `CPE6` / `CPS6` / `CAX6` at fewer points
  than Abaqus (up to 2.7 % higher frequencies on a coarse mesh, 0.14 % on a fine one): warned.
* **`*DLOAD CENT` and `ROTA`** — ccx 2.23 has neither, and both were dropped. `CENT` (a
  centrifugal load given as ρω²) now becomes ccx's `CENTRIF` of ω² = magnitude / density on a
  set of the elements of each density (`ABQ2CCX_CENT_…`; a `RECT` beam's ρab, as a beam's `CENT`
  is per unit length), and consistent nodal forces where there is no single constant density
  (axisymmetric elements too) or where ccx would integrate the `CENTRIF` at 2 × 2 points and
  move its shares (`CAX8R` / `CPE8R` / `CPS8R`, as for their own `CENTRIF`; under NLGEOM, or
  where the forces would share a node DOF with another load, the `CENTRIF` stays, warned). `ROTA` (a rotary acceleration α) becomes consistent nodal forces of
  the d'Alembert force −ρα n × r over each element's mass: solids, plane elements, shells (at
  their mid-thickness), membranes, beams, trusses and point masses. The nodal forces stay on the
  undeformed geometry, so under NLGEOM they need `--approximate`. Checked against the
  rotating-disc solution, the hoop displacement of a disc under rotary acceleration and beam
  theory.
* **`*MATRIX GENERATE` writes the matrices** — the step was commented out and ccx stopped there.
  A step asking for the stiffness or mass matrix now becomes `*FREQUENCY, SOLVER=MATRIXSTORAGE`:
  ccx writes the same stiffness and mass to `<job>.sti` and `<job>.mas`, with the DOF of each
  row in `<job>.dof`, in its own format (the report says how it differs from Abaqus' `.mtx`
  files), and stops. It is converted only as the last step, for the whole model, with
  multipoint constraints applied; else it stays commented out, with the reason. A material
  without `*DENSITY` gets `*DENSITY 0` (ccx stops without one: a zero mass). A damping or
  load matrix is not written, and beam, shell and plane elements give the matrices of ccx's
  expanded 3-D model: both flagged as reduced physics. The six corpus decks with such a step
  now write their matrices; the solve judge has a "matrices" verdict for this run, which exits
  without "Job finished".
* **`*EMBEDDED ELEMENT`** — rebar, fibres and other embedded elements were commented out (the
  embedded mesh hung loose). Each embedded node's translations are now tied by `*EQUATION`s to
  its host element's interpolation at the node's natural coordinates, as Abaqus constrains them
  (rotations and temperatures stay free): exact, under `NLGEOM` too. Hosts of every continuum
  type the converter writes (`C3D4/6/8/10/15/20`, plane and axisymmetric elements; a modified
  tetrahedron by its corners), from `HOST ELSET` or the whole model; `EMBED NODES`; nodes shared
  with a host are not embedded; a node outside its host within the exterior tolerance
  (`EXTERIOR TOLERANCE`, `ABSOLUTE EXTERIOR TOLERANCE`) is moved onto it, and weights below
  `ROUNDOFF TOLERANCE` are zeroed, as Abaqus does; a node farther out is warned unless `PARTIAL
  EMBED=YES`. A BC on an embedded node's translations is taken off, as Abaqus neglects it. Part,
  instance and assembly level. An embedded bar on its own nodes matches the merged mesh exactly;
  under a prescribed affine field or a 1 rad turn its nodes and stress are exact. A host written
  as a collapsed hex (a node twice) gets each node once in the equations, its weights summed.
* **Upgraded shells' new nodes on the curved surface** — the linear shells written as `S8R` /
  `S6` (composite sections; coarse `S4R` under `--approximate`) got their new node at the
  middle of the straight edge, so each quadratic element was a flat facet: on a thin curved
  shell it carried pressure by plate bending between its fold lines (a pressurized quarter
  cylinder, R/t 1000, 8 × 8 cells: u_r −2.9 to 7.6 times the membrane value). The new node now
  lies on the surface the shells' averaged nodal normals define (exact on cylinder and sphere
  meshes, free and symmetry edges included: 0.999–1.003), and stays on the straight edge where
  the shell is flat or folds (Abaqus' 20° rule for averaging normals). A 2-node beam along an
  upgraded edge becomes a 3-node beam through that node, so a beam on a curved edge follows its
  arc, where Abaqus' beam is straight: the shells on both sides share the node, and on the chord
  it kinked them along the beam (a ring-stiffened quarter cylinder, 8 × 8 cells: u_r −23 % to
  +14 % off a 32 × 32 mesh, against a uniform 0.9 % on the arc; a straight beam with a node of
  its own tied to the shells' was 2 % off, and not axisymmetric). A node whose shells are
  coplanar keeps their normal, as Abaqus does, so the edges into a shallow fold sag alike. Flat
  meshes are unchanged.
* **General contact under `--approximate`** — Abaqus general contact (`*CONTACT` with
  `*CONTACT INCLUSIONS`, `ALL EXTERIOR` or named surfaces, `*CONTACT EXCLUSIONS` and
  `*CONTACT PROPERTY ASSIGNMENT`), which ccx lacks, is written as node-to-surface `*CONTACT
  PAIR` cards between the model's bodies (their exterior faces) that can meet over the analysis
  (boxes within four times the largest prescribed travel plus 5 % of the model's size, a
  heuristic; any load: all): one line per slave body (the struck, yielding or finer-meshed one)
  against the union of its masters, the assigned property or Abaqus' hard frictionless default,
  `ADJUST` where a pair starts overclosed. Embedded elements are no part of it, as in Abaqus
  (a sheet or bar embedded in a block was a body of its own, contacted against its host). A
  `*TIE` or `*CONTACT PAIR` leaves only its slave surface's faces out of its bodies' pair, not
  the pair, as Abaqus leaves only that surface pair to it: the rest of the slave's body still
  meets the master surface, also where the master is wider than what it joins. Self-contact,
  edge-to-edge contact and pairs of two rigid bodies are left out (warned). Two blocks pressed
  together carry what a hand-written pair carries, to all digits, also with an embedded sheet
  or bar, or partly tied (to a master over the whole top as well). Not yet where two bodies'
  faces end flush (a lid on a block of the same footprint, stacked blocks): ccx pairs a slave
  node on the master's edge with its side face and misses most of the contact (22 % of a
  hand-written pair's force in a probe). Without the option the cards stay commented out,
  and the warning names `--approximate`.
* **Linear connector behaviour and JOINTC** — a connector with a `*CONNECTOR BEHAVIOR` was
  commented out, and a JOINTC element stopped ccx. Linear `*CONNECTOR ELASTICITY` / `DAMPING`
  (uncoupled or coupled) on the components of `CARTESIAN`, `BUSHING`, `CARDAN`, `ROTATION` and
  `REVOLUTE` / `HINGE` connectors, and a `*JOINT`'s springs and dashpots, now become a
  `SPRINGA` / `DASHPOTA` from a helper node that an `*EQUATION` ties to the component in node
  a's axes (not a `SPRING1`: ccx 2.23's linear solve drops what a prescribed displacement puts on
  one through an equation) to a held node; `AXIAL` a `SPRINGA` / `DASHPOTA`; `RIGID` components and a
  model-data `*CONNECTOR MOTION` constraints. A history `*CONNECTOR MOTION` / `LOAD` becomes a
  `*BOUNDARY` / `*CLOAD` on the helper. Exact for small motions, and under `NLGEOM` where the
  directions cannot turn (rotation components: `--approximate`). A BUSHING under force and
  moment, a coupled bushing, a JOINTC between U1 or B31 beams, motions, loads and a damped mass
  match their closed forms (validate_with_ccx.py `connector_*`, `jointc_*`). U1 beams may now
  carry such connectors (not `JOIN, ALIGN`: a rigid body, as `WELD`). A `*CONNECTOR LOAD` on a
  component that no free DOF carries is left out, the rest of the connector kept: noted where
  BCs and rigid components fix that component (Abaqus adds the load to the reactions only).

* **Small conversions** — `*SYSTEM` frames are applied: the `*NODE` coordinates and normals and
  the `*NGEN` arc and parabola points after a `*SYSTEM` card are given in its frame, as Abaqus
  reads them, until the next one or the end of the part (they were read as global, warned).
  `*CONTROLS, ANALYSIS=DISCONTINUOUS` becomes ccx's `*CONTROLS, PARAMETERS=TIME INCREMENTATION`
  with I0 = 8, IR = 10 (ccx ignored it). `*MODEL CHANGE` and `*SUBMODEL` without `TYPE` get
  Abaqus' default (`ELEMENT`, `NODE`), without which ccx 2.23 stops; a `*SUBMODEL` deck is told
  that ccx needs `INPUT=` the global model's `.frd`, and an `ADD` of beam, shell or plane
  elements the first step removed is warned (ccx never adds them back). An Abaqus user element
  is no longer read as ccx's own `U1` beam: its elements take the `*USER ELEMENT`'s node count
  (they were read with none) and the report says ccx cannot run it.

* **Norton creep past ccx's singular-matrix stop** — ccx 2.23 stops ('matrix found to be
  singular') once one `*VISCO` increment's creep strain passes about 45 / (n - 3)^1.5 elastic
  strains (Norton exponent n > 3), where Abaqus integrates on. A `*VISCO` step now gets a
  largest increment below half that at the largest pressure the steps apply, and `INC=` to
  match: a numerical control, the solution unchanged. NAFEMS creep tests 1(a), 2(a) and 5(a)
  now run their 1000 h and give the published creep strains (they stopped at 6.6 and 168 h).
  Creep data whose cap passes a float's range (m near -1, a huge q^n) converts; a cap that would
  take more than 10^6 increments is left off, warned.
  A `*USER MATERIAL` on a material no section uses is now reported as never called (the note
  said ccx would stop on it). `corpus/fetch.py` also fetches the files the decks read with
  `INPUT=` (`--companions`: only those).
* **`*LOAD CASE`: one step per load case** — a linear perturbation `*STATIC` or `*STEADY STATE
  DYNAMICS` step with several load cases was solved as one, the cases superposed (warned). Each
  load case now becomes its own ccx step with the step's loads, BCs and output requests and the
  case's own, about the same base state, as Abaqus reads them; a `*BOUNDARY, OP=NEW` in any case
  releases the base-state BCs in every case. A two-case step after a loaded static step now
  matches the hand-written single-case steps exactly (the superposed answer was 0.02 off).
* **`*BOUNDARY, FIXED` on `*TRANSFORM` translations** — ccx 2.23 holds such a DOF at the
  node's global displacement component, read as the local value (silently wrong). It is now
  written as the value the step finds it at, in the local axes: 0 at rest, else the value of
  the BC that holds it (a midside node's interpolated one too); where that is unknown (moved by
  loads) FIXED stays, warned. A local axis along the global one keeps FIXED, also where a static
  perturbation step gets the base state back (it was flagged). A FIXED rotation
  on an upgraded beam's midside node gets its value too (it was left free). In a linear
  perturbation step a FIXED translation or shell/beam rotation is a zero perturbation (a FIXED
  rotation in a static perturbation step was given twice its base value).
* **Small correctness batch** — ccx 2.23 has one output frequency for the `.frd` and the `.dat`:
  where the `.frd` requests take Abaqus' default and every request asks for output every so
  many increments, it is now their greatest common divisor (a `*NODE PRINT, FREQUENCY=1` in a
  `*DYNAMIC` step beside the default field output every 10 increments was printed every tenth
  increment; a `.frd` frequency the deck names still wins). A load on a
  `VALUE=ABSOLUTE` amplitude at magnitude 1 is held at its end value in later steps (it was lost
  after a `*CLOAD, OP=NEW`). `*DLOAD BX / BY / BZ` on surface elements (a force per unit area)
  becomes nodal forces, and a set that mixes them with other elements keeps the line for those
  (it was dropped whole, unflagged). Newly flagged as reduced physics: `*STATIC, STABILIZE` in a
  step ccx runs nonlinearly; `DASHPOTA` in explicit dynamics (ccx ignores it) and in a
  small-strain implicit step where its nodes can move across its line (ccx damps along the
  current line). No longer flagged: a knot whose rotations BCs hold at zero in a step ccx runs
  nonlinearly without NLGEOM.
* **Contact property tables in ccx's meaning** — ccx reads three cards' tables otherwise than
  Abaqus, and they passed through. A `*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=TABULAR` curve gets
  a point far out on its last slope: Abaqus continues it there, ccx held the last pressure (two
  pressed cubes: 100 for Abaqus' 294.1). `EXPONENTIAL` becomes Abaqus' curve as a TABULAR one
  (within 0.2 %): ccx's c0 is where the pressure is 1 % of p0, never zero (466.2 for Abaqus'
  431.4). A `*GAP CONDUCTANCE` table against clearance becomes its closed-gap value for every
  pressure, as Abaqus keeps it in contact: ccx read it against pressure (no heat flow across the
  pressed cubes for Abaqus' 49.75); beside a `PRESSURE` card it is left out. ccx 2.23's
  face-to-face contact reads no TABULAR table (no contact force): a straight line through the
  origin becomes `LINEAR` there, other curves and `EXPONENTIAL` there are reduced physics. On
  node-to-surface pairs ccx makes springs only to a clearance of 1e-3 √A (A: a slave node's
  area): an `EXPONENTIAL` or `TABULAR` curve with pressure at larger clearances (two cubes 0.002
  apart: no force for Abaqus' 800) is reduced physics there. So
  are conduction across open gaps, which ccx does not model, and a `PRESSURE` conductance table
  on a node-to-surface pair, which ccx 2.23 reads at a pressure of its own.
* **Energy, volume and contact output mapped** — output requests that were dropped now reach
  ccx 2.23's labels, with what differs said in a note; none changes the solution (probed on
  static, NLGEOM, plastic, implicit and explicit dynamic runs) or a step's output control:
  * whole-model energies (`*OUTPUT, HISTORY, VARIABLE=PRESELECT`, `*ENERGY OUTPUT / PRINT /
    FILE`; about 600 corpus decks) -> `*EL PRINT, TOTALS=ONLY` over the model or the element
    set: ELSE for ALLIE / ALLSE (ccx's stress work: ALLSE + ALLPD + ALLCD, without ALLAE), in
    `*DYNAMIC` steps ELKE for ALLKE; none in eigenvalue and perturbation steps, as in Abaqus.
    A step ccx iterates after a `*FREQUENCY` / `*BUCKLE` step is warned: ccx starts its
    energies from the last eigenmode's;
  * SENER -> ENER; ELSE, ELKE, EVOL and SVOL as field output -> an `*EL PRINT` per element
    beside the `*EL FILE` (ccx prints them only; its EVOL is the undeformed volume);
  * CPRESS, CSHEAR, COPEN, CSLIP -> ccx's CSTR / CDIS; CFN, CFS, CFT and their components on
    `*CONTACT OUTPUT` -> `*CONTACT PRINT` per face-to-face pair;
  * labels past 16 wrap onto another data line (they were cut: ccx stops on a 17-entry line),
    and SDV<n> of three digits is SDV like shorter ones (each printed every state variable
    again). Node output A stays dropped: ccx 2.23 writes no accelerations.
* **`*DAMPING` per material** — Abaqus' Rayleigh damping is a material option; ccx 2.23 has one
  `ALPHA`, `BETA` pair for the whole model (the last card wins), so the passed-through cards ran
  every material at the last one's values. Values that every material with mass (`ALPHA`) or
  stiffness (`BETA`) shares are now written as that pair, both given (a missing one is Abaqus'
  0); a value that differs, also against a point mass (ccx damps it, Abaqus only by the `*MASS`'s
  own `ALPHA`) or a spring (the deck's, a connector's, a gap element) or contact (ccx's `BETA`
  damps them, Abaqus' does not; a `TIED` pair is a tie), is left out as reduced physics (`--approximate`: the materials' value). `BETA` with an explicit step is left
  out too (ccx's explicit solver stops on it; mode-based steps: see `*MODAL DAMPING`).
  `STRUCTURAL` stays per material; a zero one and `COMPOSITE` are not written.
* **`--run` streams ccx's output** — it held all of ccx's output in memory and showed it only
  when ccx ended; ccx 2.23 can print without end (a vanishing pivot in its MPC cascade), and
  that output once filled 13 GB. Now it shows the output as it comes, writes it to
  `<output>.ccx.log` (the first 100 MB, then the last lines) with bounded memory, and ends
  with ccx's own `*ERROR` and `*WARNING` lines, each once with its count (ccx runs without the
  log where it cannot be written). `--timeout SECONDS` stops ccx and what it started after
  that much wall-clock time (status `timeout`; no limit by default), and a process ccx leaves
  holding its output no longer holds up the run, which ends a few seconds after ccx: that
  process is killed then where abq2ccx can find it (Linux, or with `lsof`), else left running
  (Windows); `--json`'s `run` gives the log's path. `validate_with_ccx.py` and the corpus test
  run ccx the same way, stopped after their time limit or 100 MB of output.
* **`*TIE` on conventional shells** — Abaqus ties a shell's nodes, its reference surface; ccx
  2.23 ties the faces of the solids it expands shells to, half the thickness off. A slave
  surface on shells whose nodes lie on solid master faces (a skin on a solid, a shell edge on a
  solid face) now becomes a node surface of those nodes, and with `OFFSET=SPOS` / `SNEG` the face
  at the reference surface; Abaqus' position tolerance is written out. Against the merged mesh
  the SPOS / SNEG / both-sides faces were 1–14 % off, a T joint's edge faces 57 % in bending
  (they clamp the joint the tie hinges), and without a tolerance in the deck ccx tied none of
  them. A faceless (double-sided) shell line in a tie is no longer dropped, and a slave sharing
  nodes with the master no longer leaves the tie out. Where no ccx form is exact (shell nodes
  off the master surface, which Abaqus ties through a rigid offset; a master on shells; shell
  faces on shells; shell edges at an angle or of other sections; a step solving for
  temperatures), the deck's surfaces stay with Abaqus' tolerance plus the shells' half
  thickness (ccx's default tied nothing there), warned, as reduced physics: a solid face on a
  shell master 4 % off, a shell T joint 20–24 %. Also for `*CONTACT PAIR, TIED`. Shell edges
  tied to coplanar edges of the same section stay as they were: exact. `NO ROTATION` is
  flagged only where both surfaces have rotations.
* **Trusses beside held beam / shell rotations** — ccx 2.23 overwrites one entry of its BC index
  per truss node (`gen3dtruss.f`), so a truss anywhere in the model, even an unconnected one held
  at both ends, could free a held beam or shell rotation without a message (a clamped `B31` tip
  3.2e11 for -1.145; a `*BUCKLE` factor 7.87 for 654.8) or send a later step's BC value to the
  truss. Where that can do harm the deck now gets one-term `*EQUATION`s on new unconnected nodes,
  one per BC DOF at step 1 plus one: they move every such entry past the BCs and hold nothing of
  the model (the decks without their trusses to the last digit). `--run` checks the job's `.12d`
  for a mean-rotation MPC per rotation held at step 1 and reports any it lacks (exit code 1).
* **`*MODAL DAMPING`** — passed through raw, it ran differently in ccx 2.23: Abaqus'
  `VISCOUS=RAYLEIGH` alpha was read as a damping ratio, a step's ratios stayed in the later
  steps (Abaqus: its own step only), a later card for fewer modes left the higher modes of an
  earlier one undamped and could crash ccx, and a `RAYLEIGH` card replaced the `*DAMPING` pair
  of later `*DYNAMIC` steps. Each mode-based step now gets its own damping: ratios (zeros where
  it has none), or one `*MODAL DAMPING, RAYLEIGH` with the step's Rayleigh factors plus the
  material `ALPHA`, `BETA` that Abaqus projects onto the modes (exact where one pair damps the
  whole model, which was flagged and left out before); a later `*DYNAMIC` step gets the
  `*DAMPING` pair back. Rayleigh factors that differ between modes, frequency-dependent values,
  `STRUCTURAL` and `COMPOSITE` modal damping, and ratios together with Rayleigh damping (ccx
  applies one kind per step) are left out as reduced physics.
* **Explicit mass scaling on part of the model** — `*FIXED MASS SCALING, FACTOR=f, ELSET=...`
  on part of the model (a local factor overriding the global one) was dropped (ccx ran the true
  mass); each section whose elements share a factor now gets a copy of its materials with the
  density f times and the specific heat 1/f times the original, and `*MASS` values, a `*BEAM
  GENERAL SECTION`'s `DENSITY=` and rotary inertias go out f times larger, GRAV magnitudes f
  times smaller (a GRAV set holding several factors split into a set per factor): Abaqus'
  scaled mass matrix. A section of two factors, a user material or a factor that changes
  between steps stay dropped, with the reason.
* **Checked against Abaqus' own decks** — a `*SURFACE` line without a face label now takes its
  faces trimmed as Abaqus trims an open free surface (a face at the perimeter goes where it turns
  an element's corner or more than 30°; not with `TRIM=NO` or on the master of a finite-sliding
  contact pair), as Abaqus' trimming verification decks show: a distributing coupling or load on
  such a surface took the faces at its ends too (0.28 off a uniform pressure on a `C3D8` layer). A
  distributing coupling on axisymmetric faces becomes equations weighted by areas of revolution,
  where Abaqus' `xcouplingd_std_tarea_cax4` puts its reference node (it stayed ccx's card, 0.26
  off). A steady-state heat transfer or temperature-displacement step with a blank time period
  gets `1.` (ccx read 0: `*ERROR`, step time NaN); a blank one elsewhere, and a `*MODAL DYNAMIC`
  without a data line, are warned. The `*ELCOPY, REFLECT` brick order is the one Abaqus' bolted
  pipe flange decks label the copies' faces by.
* **Pressures on `CAX8R` / `CAX6` edges** — ccx 2.23 integrates a face pressure on the bricks it
  expands these axisymmetric elements into at 2 points along the edge, while Abaqus integrates
  distributed loads fully: where an edge's midside node lies off its middle or off its chord, ccx
  moved part of the load between the edge's nodes (0.95–1.07 of the face displacements on a 3 × 4
  mesh with the midside nodes at a third of each edge; a 2 × 2 thick sphere 0.986–1.054 of Lamé's
  inner displacement). In a deck without NLGEOM such a `*DLOAD` / `*DSLOAD` pressure line now
  becomes its consistent nodal forces (0.993–1.007 there); under NLGEOM, where the pressure
  follows the deforming faces, it stays, warned, and so it does where its forces would share a
  node DOF with the deck's own `*CLOAD` in a deck of several steps, or with another load on
  another amplitude. `CAX8`, plane elements and straight edges with
  the midside node in the middle load exactly in ccx and are unchanged.
* **`--abaqus-umat`, run on the corpus** — 130 user-material decks run with their own UMATs (31
  builds of ccx 2.23) showed three more interface facts, now in the notes and the user guide:
  under `ABAQUSNL` DFGRD0 / DFGRD1 are global while the stress comes in turning axes (a UMAT
  that builds its stress from DFGRD1 is off where the material turns: neo-Hookean simple
  shear 37 %; exact when handed the right stretch U), a UMAT's plane-stress branch never runs,
  and ccx's worker threads (512 KB of stack on macOS) need large UMAT arrays out of the stack.
  The U0 warning no longer says that a DFGRD1-based UMAT runs right; the user guide builds
  ccx once and links each deck's UMAT, compiled as Abaqus compiles it, ahead of its archive.
* **Build ccx with a deck's UMAT in one command, and a UMAT tier of the corpus** —
  `tools/build_ccx_umat.py --src CalculiX/ccx_2.23/src -o ccx_umat umat.for` does the user
  guide's `--abaqus-umat` recipe: ccx's objects once per source tree (with the U0 fix,
  cached), the UMAT compiled as Abaqus compiles it, and the Abaqus utility routines a UMAT may
  call (`XIT`, `GETOUTDIR`, `SINV`, `SPRINC`, `ROTSIG`, the SMA arrays, …); `--stretch` and
  `--uexternaldb` hand the UMAT the stretch tensors and call its `UEXTERNALDB`. 13 corpus
  decks now carry their UMAT's pinned sources (`corpus/fetch.py --umat`) and build recipe:
  with `ABQ2CCX_CCX_SRC` set, `tests/test_corpus.py` builds each and checks that the deck
  solves under its own loads and matches the same model with Abaqus' built-in material (8
  decks, within 2e-10), or the repository's Abaqus stress–strain curve (a polycrystal
  crystal-plasticity deck, within 0.25 %, 1.1 % at the yield knee).
* **`corpus/fetch.py` refuses options it does not know** — any argument but `--companions`
  or `--umat` (`--help` too) started the full corpus download over `corpus/files/`; it now
  prints the usage and downloads nothing.

* **ccx stops the conversion now avoids** — a `*TIE` line naming one surface as slave and master
  is left out (Abaqus ties nothing there; ccx 2.23 looped without end), and a solid or node slave
  surface that shares nodes with its master becomes a node surface of its other nodes (Abaqus
  ties no shared node; other element families: the line is left out, warned). An unread node
  surface holding `*RIGID BODY` members of plane elements is left out (ccx stopped in cascade).
  A `*MASS`-only member of a kinematic coupling gets the massless tetrahedron a rigid-body member
  gets in `*FREQUENCY` decks (ccx stopped in add_bo_st). A static perturbation step between a
  `*FREQUENCY` step with its own BCs and the modal step reading its modes keeps those BCs, warned
  (ccx stopped on the .eig file). `*STEP, PERTURBATION` after a `*BUCKLE` step is dropped where
  the general steps before it leave the model unstressed (was reduced physics). Section
  materials without `*DENSITY` get `*DENSITY 0` where mass acts and temperatures are defined
  (ccx gave them the density of the element assembled before). Warned: `*DEFORMATION
  PLASTICITY` with a `*FREQUENCY` step (ccx can stop after the eigenvalues, depending on the
  units), and a `*FREQUENCY` step whose eigenvalue count ccx's ARPACK cannot reach because
  massless sections add degrees of freedom. The beam-node moment warnings now say what happens
  and how to avoid it: in `*DYNAMIC` ccx exits where the step starts with the node unturned;
  after a `*BUCKLE` ccx deletes every load, so the moments given again make a second
  mean-rotation MPC and ccx loops (or, about one axis, runs 1 % off: now reduced physics).
* **Explicit mass scaling** — `*FIXED MASS SCALING, FACTOR=f` on the whole model, the same in
  every explicit step, was dropped (ccx ran the true mass, at a sqrt(f) smaller increment); its
  densities, `*MASS` values and rotary inertias now go out f times larger and its specific heats
  and GRAV magnitudes f times smaller (Abaqus' gravity and thermal response keep the true mass):
  Abaqus' scaled mass matrix. A target increment `DT` (`TYPE=BELOW MIN`) becomes ccx's selective
  mass scaling under `--approximate`; the other forms stay dropped, with the reason.
* **`--abaqus-umat`** — the user guide builds ccx 2.23 with the deck's UMAT and the U0 fix in
  a few commands (conda-forge's compilers, SPOOLES and ARPACK). Checked in such a build with an
  elastic and a J2 UMAT on ten element types, and `validate_with_ccx.py` checks one built with
  its `TEST_UMAT` when `CCX_UMAT` names it; the `ABAQUSNL` notes now say that strain and
  stress come in axes that turn with the material while DROT is the rotation increment (a UMAT
  that turns its tensor state variables by DROT turns them twice) and that COORDS is the
  undeformed position.
* **Small follow-ups** — `*NGEN` with an increment of 0 (the default 1) no longer skips its
  line, and a skipped line's end nodes still join its NSET, as Abaqus documents. `*NMAP,
  DEFINITION=NODES` reads its node fields by position. A beam section without an n1 line turns
  its default n1 with a rotated instance (it stayed global: the turned beams bent up to 52 %
  off). A coupling written as a `*RIGID BODY` no longer leaves its surface, and an internal
  element set only that surface names, in the deck unread. Now reduced physics: `*DSLOAD,
  SUBMODEL`, model data holding a `*PARAMETER` that does not evaluate, and step-time
  amplitudes in a `*MODAL DYNAMIC, CONTINUE=YES` step (Abaqus continues the step time there,
  ccx starts it at 0). A material whose copies took all its sections gets no conversion notes.
* **Silently wrong answers** (ccx ran, exit 0, no message; each probed on 2.23):
  - Temperatures: an initial shell/beam gradient with no `*TEMPERATURE` in the first step
    gave the expanded nodes ccx's "undefined" marker (spurious strain), and `*TEMPERATURE,
    OP=NEW` kept the last gradient; both now get the initial temperatures again. Gradients on
    `OFFSET` S6 / S8 / S8R shells are written as `T - 2/3 g e t` (the mean was off by
    `2/3 g e t`), except on nodes a beam, truss or solid shares, which reads the temperature as
    given (warned). Gradients across B31 / B31R beams, which ccx ignores, are warned.
  - A point mass on a node of no other element never moved in `*DYNAMIC`; it gets a
    zero-stiffness spring (warned where the deck has other steps). Initial velocities copied
    onto quadratic membranes' solid nodes were turned as if local.
  - Knot beams on smooth shell nodes left the knot's rotation about the normal without
    stiffness, so ccx's answer hung on round-off (a knotted S4 plate 1.5-16x too stiff); that
    rotation is now held in the steps where no BC holds it, also after a `*BOUNDARY, OP=NEW`
    releases a clamp: by a `*BOUNDARY` where the normal is a global axis, else by an
    `*EQUATION`. Warned instead: such a knot off the axes with BCs in some steps only (the
    equation would act in all), and in decks with a `*MODAL DYNAMIC` step, which ccx 2.23
    crashes on at random when an equation eliminates a knot's rotation. Knot beams also leaked
    their section stiffness into the knot (a slender beam tip 1.3 % short); their modulus is
    now 1e-6 of the deck's.
  - Two kinematic couplings of the same DOFs on one reference node turned apart (1-2 %); they
    become one coupling. A plane-edge coupling on a beam node drifted out of plane. A moment or
    rotation BC about a deck `*TRANSFORM` axis that is no beam section axis was 4x off; such
    nodes now get a knot.
  - Warned as reduced physics: dashpots on nodes a BC moves in `*DYNAMIC`, a small-strain
    traction carried into an NLGEOM step, `*CLOAD` on plane-element nodes in modal steps, a
    `*FREQUENCY` range feeding a modal step (ccx superposes every mode it computes), and
    couplings of different DOFs on one reference node.
* **Exact forms for three of those warnings** (each probed on 2.23):
  - A traction normal to flat continuum faces that a small-strain step leaves in force into an
    NLGEOM step stayed fixed nodal forces there; from that step on it is ccx's NLGEOM face
    pressure, the follower load Abaqus applies, its nodal forces retired at once (both on a
    constant amplitude).
  - A dashpot whose other end a BC moves in a small-strain implicit `*DYNAMIC` step: ccx damps
    as if that end stood still (a mass dragged through a dashpot did not move). The missing
    force, c (v . n) n, now goes on the free end as a `*CLOAD` on an amplitude of the BC's
    velocity history (displacements on TABULAR amplitudes or ramped from rest, velocities); at a
    later step's start, where ccx sets the accelerations up with the velocity the step before
    left the end, on the change of that velocity. A displacement that jumps (an amplitude that
    starts elsewhere than the node stands, or has two points at one time) passes an impulse
    c du that no load amplitude carries: warned.
  - `--approximate`: B31 / B31R beams of a RECT section whose temperature gradients change run
    as B32R, which reads the gradients (the B31 stays straight).

## 1.5.0 (October 2026)

Steps read through one step model, with one rule each for NLGEOM, step time and an unterminated
`*STEP`; chains of linear perturbation steps, static perturbation sums and `*BUCKLE` base
states; eigenvalue, modal and steady-state steps with knots. Couplings and constraints: free
coupling twists held, distributing couplings on plane, axisymmetric and membrane edges and the
legacy `*DISTRIBUTING COUPLING`, rigid-body reference nodes, nodes whose rotation two features
use. Elements that ccx 2.23 runs otherwise than Abaqus are flagged as reduced physics: `S4R`,
the one-point plane, membrane and beam elements where only hourglass stiffness resists their
bending, and plastic `CPE4` / `CAX4`, which lock; `--approximate` writes elements that behave in
their place. Beams in general 3-D directions, springs, dashpots, composite solids and shell
section axes now convert as Abaqus reads them. More cards ccx 2.23 stopped or crashed on without a word are converted or warned,
the converter crashes a third whole-file code review found are fixed, and the corpus converts in
about 40 % less CPU time. Corpus on ccx 2.23: 235 decks gated, 177 solving their own physics
(1.4.0 counted 188, mainly because its `S4R` and plastic `CPE4` / `CAX4` decks now count as
reduced physics).

* **Input-side readings** — a blank `*BEAM SECTION` n1 line (the default) before the
  integration-point line made that line n1 (8.9x the deflection); n1 lines with a blank or
  left-out field and `*AMPLITUDE` data with a blank field (SCALEY, EQUALLY SPACED, PERIODIC, a
  held end value) are now read by position. A beam element line with Abaqus' extra orientation
  node shifted every later element; the node now gives the beam's n1, with one `*BEAM SECTION`
  per direction. `*ELCOPY, REFLECT` reverses the copies' node order (they were inside out). A
  redefined `*PARAMETER` takes its last value; instance-qualified element labels on `*INITIAL
  CONDITIONS` and `*MODEL CHANGE` take the element offset; an assembly set named like a
  flattened instance set stays apart; bare flags on a keyword continuation line (`STABILIZE`,
  `FIXED`) are read as flags. `*INITIAL CONDITIONS, TYPE=TEMPERATURE, FILE=` and
  `*FRICTION, ANISOTROPIC` now count as reduced physics.
* **Step time periods** — a zero time period on `*STATIC` / `*GEOSTATIC`, which Abaqus and ccx
  read as 1.0, was read as 0 where the converter evaluates a step-time amplitude: a load on one
  was given back at its time-0 value after a linear perturbation step ("every load lost"), and
  velocity BCs of the step were not integrated. ccx reads a blank `*MODAL DYNAMIC` period and a
  zero static perturbation one as 1.0 and adds it to its total time: the later steps'
  `TIME=TOTAL TIME` amplitudes are now shifted by it (were read 1.0 late, or warned as unknown),
  and such a modal dynamic step gets the `INC=` its increments need.
* **Shell sections: material axes and temperatures** — a shell, membrane or continuum shell
  off the x-y plane counted as having the global axes, so an orthotropic `*EXPANSION` there got
  no NLGEOM warning (ccx 2.23 drops its turned shear: half the stretch), and a zero-shear
  `TYPE=ANISO` one went out as `ORTHO`; they now take their elements' own axes. `*SHELL
  SECTION, TEMPERATURE=n` and `*BEAM SECTION, TEMPERATURE=VALUES` were dropped with a note, and
  ccx read the second point's temperature as a gradient (a uniformly heated plate bent); their
  temperature lines are now written as ccx's temperature and gradients — exact where the
  values vary linearly through the thickness or across a RECT section, warned otherwise. A
  midside node the converter adds between nodes given temperatures on two cards got none
  (a bar moved 0.068 where it stays put); it now follows the temperatures in force. A
  `*SURFACE` with a rigid element line and a line the ply split divides lost a ply line; rigid
  skins on an S4R edge written as S8R drew a false "hanging midside node"; and a coupling on a
  node set that a load also names missed the S8R midside nodes (the surface takes a copy now).
* **Eigenvalue and modal steps ccx gets wrong with knots** — a `*MODAL DYNAMIC` step
  segfaulted ccx on a rotational BC of a shell/beam node and stopped on a moment there, and a
  `*CLOAD` on such a node moved the model wrongly in `*MODAL DYNAMIC` and `*STEADY STATE
  DYNAMICS` steps (orders of magnitude too small), unwarned. Those nodes now get knot beams:
  the response equals ccx's own modes superposed. After a step ccx runs through its nonlinear
  solver, ccx carries an equation or rigid constraint that eliminates a knot's DOF wrongly
  into later eigenvalue, modal and linear steps (a cantilever tied to a `*RIGID BODY`: 61 kHz
  for 462 Hz); that is now warned, with reduced physics. A `*MASS`-only member of such a body
  no longer gets the massless tetrahedron there, on which ccx exited 255.
* **Cards ccx stopped on without a warning** — a transient `*HEAT TRANSFER` without DELTMX
  and a `*VISCO` without CETOL get DIRECT, but their interval output went out as TIME POINTS,
  which ccx refuses beside DIRECT; it is now FREQUENCY=. An analytic amplitude is sampled
  over the steps that read it, not commented out because a later step's time is unknown (a
  Riks step); an amplitude a card uses that is still commented out is warned (ccx stops
  there). `*BOUNDARY, FIXED` on shell, beam or coupling rotations holds them at the value the
  step finds them at, where it is known (else left free, warned). A collapsed S4R is written
  as S3R, Abaqus' own triangle for it (exact; a collapsed S4 under `--approximate`). `*CLOAD`
  on DOF 0, 11 or above 30 is left out, warned. A displacement BC new on a `*TRANSFORM`
  node's DOF still at rest ramps as in Abaqus (it was stepped, flagged reduced). Warned where
  ccx still stops or runs without end: trusses in an explicit step, `*DISTRIBUTING` on a
  node surface kept as ccx's card, moments on beam nodes in `*DYNAMIC` (exit 255) and around
  a `*BUCKLE` step (an endless MPC loop).
* **Rigid-body reference nodes** — a shell `REF NODE` with a `*TRANSFORM` in its own body kept
  the axes after the free reference node took its place, so its drilling rotation stayed free in
  a `*DYNAMIC` step and ccx stopped; the free node now takes the `*TRANSFORM`, and the shell
  node's rotation is tied to the body. A `REF NODE` on an element outside the body (a rigid
  element's node, the deformable mesh, a spring) printed that element's forces as its reaction
  force; it now gets a free reference node too. A BEAM / WELD connector whose node b carries
  the BCs lost them (ccx exit 255): its rigid body is now rooted at the node with the most BCs,
  and the other node's BCs follow the `*RIGID BODY` rules, not the `*MPC BEAM` ones. An initial
  angular velocity on a rigid body's reference node landed on another node's DOFs (the body
  stood or spun about another axis); it now goes to the ROT NODE, and initial rotation values
  ccx cannot take elsewhere are dropped with a warning.
* **Nodes whose rotation two features use** — a distributing coupling whose reference node
  another coupling also uses (two parts joined at one reference point) tied no rotation, so
  ccx solved a mechanism (1e13) without a warning. Its rotation rows now go on a ROT NODE the
  couplings share, or on a kinematic coupling's reference node's own DOFs 4-6. A `*RIGID BODY`
  and a kinematic `*COUPLING` on one REF NODE turned separately; the body's ROT NODE now
  follows the node. `*COUPLING, ORIENTATION=` with `*DISTRIBUTING` of some rotations stopped
  ccx; the rotations no row ties are now held (exact). A pre-tension cut of a beam's last
  element clamped the cut end (5.2x stiffer) or stopped ccx at a kinematic coupling's
  reference node; the end now turns freely, or with the node through a knot of its own
  where something else uses the node's rotation (U1 beams: held at zero, warned). Equations
  whose eliminated DOFs appear in each other could reach ccx with a pivot that vanished; ccx
  then printed warnings without end.
* **Load entries ccx keys otherwise than Abaqus** — nodal forces converted from tractions,
  beam line loads or surface-element pressures on a step-time amplitude are now held at their
  end value in later steps, as Abaqus and ccx hold them: after the deck's `*CLOAD, OP=NEW` they
  went out on the amplitude again, which ccx started over, and given again on their amplitude
  they were not written, so ccx held the old value (2x). `GRAV` / `CENTRIF` given again in
  another direction added to the old load (ccx keeps one per set and direction): a zero line
  in the old direction now goes first. Two such lines of one set and direction on two
  amplitudes in a step went on the later amplitude; the later one now goes on a copy of the
  set (exact). One converted load on two amplitudes in a step, two `*CFLUX` / `*DFLUX`
  amplitudes on one node or face (ccx stopped) and a second `*FILM` / `*RADIATE` on one face
  (ccx kept the later only) are now left out, warned. OP=NEW on a later card of a step
  (invalid in Abaqus, ignored by ccx) is dropped with a warning for every load card, as for
  `*BOUNDARY`. A delayed `*CLOAD` / `*DLOAD` card whose twin had no data lines lost its
  amplitude.
* **One rule per step question** — the facts the converter reads from a deck's steps follow
  one rule each. A model-only deck (no procedure) with circular-section beams now gets the
  knot beams its rotational BCs need, as a mechanical deck does. A step with a second
  procedure card (Abaqus allows one, right after `*STEP`) is converted as its first one, the
  other card commented out and warned: ccx ran the later card. A procedure card between steps
  (commented out) no longer counts for the step before it or for the deck: an explicit one made
  the whole deck explicit. A circular-section beam node whose rotation a step's later line sets
  back to 0 no longer gets a knot beam (it stiffened the beam slightly; the zero clamp is exact).
  A `*BUCKLE` step's `LOAD CASE=2` cards, which ccx cannot have, no longer count as BCs
  anywhere: a 2-D column whose twist only such a card held buckled about the free twist
  (factors near 1, without a warning). `LOAD CASE=2` cards that repeat the `LOAD CASE=1` lines
  but not their missing OP=NEW (the modes then lose the base state's BCs) are now warned as
  reduced physics, not noted as exact.
* **Material copies and card order** — a section-mass copy (`*SHELL SECTION` / `*MEMBRANE
  SECTION, DENSITY=`) lost cards such as `*DEFORMATION PLASTICITY`, so ccx stopped ('no elastic
  constants'); a copy now has every card but `*DENSITY`. Ply-split continuum shells now name the
  copy on their ply lines, so its expansion is no longer misjudged. Blank-free values
  (`TYPE=ENGINEERINGCONSTANTS`, `DEFINITION=SMOOTHSTEP`) are read as spelled with blanks (the
  `*ELASTIC` was commented out). ccx stops on `*CREEP` or `*PLASTIC` before `*ELASTIC` and on
  `*CREEP` before `*PLASTIC`: they are now written in that order. A Johnson-Cook `*DAMAGE
  INITIATION` is commented out where the converter writes a material after the deck's (ccx gives
  it to the last one and stopped). In thermal steps, elements without temperature DOFs (a C3D8
  beside C3D8T) now carry and store no heat: their material gets `*CONDUCTIVITY 1e-30` and
  `*SPECIFIC HEAT 0` in place of its own (a copy where it is shared). They conducted, and the
  heated cube's far face was at 20.9 instead of 42.6. `*HYPERFOAM, N=1, DEPENDENCIES=0` gets the
  exact N=2 form.
* **Couplings on plane and axisymmetric element edges** — a kinematic coupling on an element
  surface of CPS / CPE / CAX elements coupled every node of the elements, not the edge's
  (interior nodes rigid: 52-56 % off), with false "ccx stops" warnings and, under
  `--approximate`, a legitimate BC dropped. ccx 2.23's own coupling on such faces couples
  other nodes for every face label (CPE4 -56 %, CAX4 -22 %). The edge's nodes are now coupled,
  through a node surface where ccx's card stays: exact. ccx's `*DISTRIBUTING` card on such
  faces (kept on axisymmetric ones) is warned as reduced physics. A legacy `*KINEMATIC
  COUPLING` with one node set on two DOF ranges (`RIGHT, 1, 2` / `RIGHT, 3`) became two
  couplings of the same nodes, and ccx exited 255: one coupling per set of coupled DOFs now.
* **Static perturbation steps: base + perturbation** — two lines of one load in such a step
  each got the base value added, so ccx counted it twice. It now goes on the first line only.
  Base-state loads, BCs and temperatures on a `TIME=TOTAL TIME` amplitude kept rising through
  the step in ccx (the load doubled). They are now held at their values at the general step's
  end. A `*STATIC` without a data line read the next card as one: a card with parameters gave a
  false "unknown time period" warning, and a later step's `TIME=TOTAL TIME` load came out 1.5x.
  Its period is now 1, Abaqus' default.
* **Beams in general 3-D directions** — ccx 2.23 makes rotational BCs and moments on a beam
  node mean-rotation MPCs about the global axes, exact only about the section's own axes: a
  cantilever turned in space was 6 % to 4.5x off under a tip force, 2x under a tip moment, its
  frequencies 10-65 % low. Such a node now gets a `*TRANSFORM` along its section axes, its BCs
  and loads in its components: the axis-aligned answer to 1e-7. Where that has no exact form
  (BCs about other global axes, cards that tie DOFs, a `*DYNAMIC` step) it gets a knot beam
  (frame-invariant; the section is rigid there). Under NLGEOM, moments about several section
  axes are warned; a deck with an explicit step is reduced physics.
* **`*DLOAD` BX / BY / BZ on shells** — Abaqus applies them as a body force per unit volume;
  ccx 2.23 applied them on its shells as a pressure on the shell's face, so a plate under BX
  bent out of its plane, without a warning. They are now `GRAV` of B / density along the axis,
  on a set of the shells of their own, or consistent nodal forces (B x thickness per unit area)
  where the material has no single constant density. A body force and a pressure on one shell
  under different amplitudes no longer stop ccx. The corpus's Scordelis-Lo roof
  (barrelvault_s3r_fineirreg) now sags under its own weight instead of lifting.
* **BCs and base states across linear perturbation steps** — a `*FREQUENCY` or `*BUCKLE`
  step's own BCs (or its OP=NEW) stayed in force in the next one in ccx, silently (frequencies
  2.5x too high). That step now gets the base state's BCs again. A `*BUCKLE` step between a
  `*FREQUENCY` step and the modal step reading its modes keeps that step's BCs, which ccx
  needs there (warned). A modal step starting with other BCs is warned about (ccx stops on
  fewer, holds more). A `*STEP, PERTURBATION` step after a `*BUCKLE` or `*MODAL DYNAMIC` step
  started from that step's state (16-20 % low): before any general step PERTURBATION is
  dropped (exact), else warned. `*BOUNDARY, FIXED` after such a step or a static perturbation
  step held that step's state; it is now the base-state value where the base state prescribes
  the DOF, else warned. A `*FREQUENCY` step no longer gets converted nodal forces as a `*CLOAD`.
* **Springs, dashpots and anisotropic masses** — ccx 2.23 stopped on a `*SPRING` constant
  without a decimal point (`100`, `1e-3`), on a `SPRINGA` card's DOF line and on a `DASHPOTA`
  card's: constants now get a point, and those lines go. `SPRING1` / `SPRING2` DOFs at a node
  with a `*TRANSFORM` are the node's local ones in Abaqus; ccx used the global ones (33 % off
  at 30°). `DASHPOT2` (a DASHPOTA along the node line) and `*MASS, TYPE=ANISOTROPIC` (the
  isotropic M11) are now exact, through new nodes that `*EQUATION`s tie to the elements' nodes.
  A connector on a `*DISTRIBUTING` reference node now ties its rotation (ccx exited 255). Under
  NLGEOM, an unoriented kinematic coupling of some translations whose reference node can turn
  is warned as reduced physics (ccx keeps the global axes; Abaqus turns them).
* **Faster conversion** — reading a deck, registering and writing its mesh, and the planners'
  passes over every element are faster, and Python's cyclic garbage collector, which found
  next to nothing to collect, is off while a deck converts: about 40 % less CPU time over the
  corpus's 1052 decks, up to half on the largest. The converted decks are the same, byte for
  byte.
* **Free coupling twists held in every form** — the hold on the ROT NODE now also covers
  `*DYNAMIC` and linear-rigid decks (ccx stopped converging or exited 255, without a warning),
  a `*TRANSFORM` on the reference node (solved 1e12 off, silently), `*KINEMATIC COUPLING` cards,
  and, without NLGEOM, couplings of some translations or of shell or beam nodes (as the linear
  equations Abaqus solves there). The deck's own BCs on the node's rotations count. All
  probed exact; under NLGEOM the last ones are warned.
* **`*CLOAD` and `*EQUATION` on DOFs ccx lacks** (7-10, 12-30) stopped ccx. The line, or the
  whole equation, is now left out, warned as lost where an element has the DOF.
* **More composite solids split** — C3D8I, C3D20 and C3D20R bricks (a 20-node layer is tied to
  the element's own field), and layer axes or angles from a `*DISTRIBUTION`. These were
  commented out (ccx stopped). The `*DISTRIBUTION` axes are exact; the new bricks are
  reduced physics (their layer integration or C3D8I's modes differ).
* **`*DLOAD` / `*DSLOAD` HP** (hydrostatic pressure) is now consistent nodal forces, exact in
  small-strain steps. A face the zero-pressure level cuts, and NLGEOM steps, stay commented out.
* **`DASHPOT1`, and more part data in rotated instances** — a `DASHPOT1` (a node's DOF to
  ground) was read as a 2-node element and dropped with its set, so ccx stopped on its
  `*DASHPOT`. It is now a `DASHPOTA` to a new ground node that `*EQUATION`s keep on the DOF's
  line: exact, also under `NLGEOM` (probed). The `*DASHPOT` DOF line of `DASHPOT1` /
  `DASHPOT2` is dropped; ccx read it as a coefficient and stopped in a `*DYNAMIC` step. In a
  rotated instance, a `*GAP` closure direction, a `DASHPOT1` DOF, the moments a `*DISTRIBUTING`
  releases and the axis of a `HINGE` / `REVOLUTE` without an orientation now turn with the
  part. A warning comes where an assembly `*TRANSFORM` sits on a node of a turned part
  `*EQUATION` (Abaqus does not document it). `*MASS, TYPE=ANISOTROPIC` is written as the
  isotropic M11 that ccx reads, as reduced physics unless all three are equal. Two NLGEOM
  cases count as reduced physics: an oriented coupling of some translations (ccx does not turn
  its axes) and a kept `*DISTRIBUTING` card with an `ORIENTATION` whose reference node is
  loaded (ccx reads those loads in its axes).
* **Two rotational BCs on a shell node** — ccx 2.23 then holds both rotations in the shell
  plane, so also the third, free one where its axis is not the normal: `ZSYMM` on half a
  cylindrical panel was 52-63 % off the whole panel. Where the free axis lies in the shell
  plane, one rotation line is the exact form and is written instead (probed); elsewhere it is
  warned (reduced physics). The corpus' NAFEMS LE3 hemispheres and barrel vault change.
* **Translational BCs on transformed S8R / S6 corner nodes** — ccx 2.23 ties such a BC to the
  middle of the three nodes it expands the node into, so the shell section turns there (NAFEMS
  LE2 6.4 % off in displacement). Such a node now leaves the `*TRANSFORM`, its BCs and loads
  written in global components where they have that form; else it is warned (reduced
  physics). The same for a knot's transformed BCs in a `*DYNAMIC` step after a geometrically
  linear step, which ccx did not meet.
* **A kinematic coupling's free twist** — with its members on one line through the reference
  node, the node's rotation about that line moves nothing. ccx 2.23 solved such a linear step
  on roundoff, silently wrong (4× off, probed), and an NLGEOM step stopped converging. The
  coupling is now the `*RIGID BODY` it is in ccx, with that rotation held on its ROT NODE by an
  `*EQUATION`. Exact.
* **`*SOLID SECTION, COMPOSITE` with different layers** on C3D8 / C3D8R was commented out
  (ccx has no layered solid section). Each element is now one brick per layer, and `*EQUATION`s
  keep the stack on one displacement field, as Abaqus' single element. Exact where the layer
  integration agrees (C3D8 with 3 or more section points per layer, C3D8R with 1); else
  reduced physics.
* **`*DLOAD` types ccx lacks** — VP, SP, SBF, PI, PE, edge loads other than EDNOR, a bare
  `P` on solids: ccx 2.23 stopped on them (crashed on the `P`). They are now commented out,
  warned. On axisymmetric elements, `BR` / `BZ` (radial / axial) become ccx's `BX` / `BY`;
  `BZ` used to act out of the plane.
* **More cards ccx stopped on** — `*BOUNDARY` on DOF 7 or 9 is dropped, warned, also where an
  element has the DOF. A used `*ELASTIC, TYPE=TRACTION` is commented out: ccx read it as E and
  ν, and could solve with that. A `*SURFACE` line without a face label on shells or membranes is
  both faces where only couplings use it. A blank `*SURFACE` data line (Abaqus/Explicit) is the
  model's exterior continuum faces.
* **Loads given again in a later step: every line** — a `*DLOAD` / `*DSLOAD` given again where a
  later step loads its faces from another source came back as one line where one step gave it
  two (Abaqus adds them: 1 + 1, then 1 from another surface: ccx 2, Abaqus 3), and not at all
  after a zero line or a line left out for its amplitude. Every line now comes back. Moments
  on a knot node with a `*TRANSFORM` (written in global components): one by node number in a
  later step replaced one through a node set on the same rotation, where Abaqus adds them; the
  earlier one is now given again.
* **TIME DELAY kept on loads converted to nodal forces** — the `*CLOAD` written for a
  traction, beam line load or surface-element pressure carried its amplitude without the
  delay, so ccx applied the amplitude undelayed. ccx 2.23's `*CLOAD` takes TIME DELAY
  (probed): it is kept now. A deck `*CLOAD` sharing a node DOF with another delay no longer
  stops ccx ('forcadd'); such a load is dropped, warned.
* **Static perturbation gradients over one-value temperatures** — a perturbation step's
  shell or beam gradient over base temperatures given by one value (or the reverse) was
  warned and left unsummed. A missing gradient is 0 on GRADIENT sections, as ccx 2.23 reads
  it too (probed), so the values are summed. The general step after such a step gets the
  initial temperatures back line by line: ccx's `*TEMPERATURE, OP=NEW` keeps the last
  gradient (probed).
* **Shell gradients on S4 / S4R warned** — ccx 2.23 ignores a temperature gradient through
  the thickness on S4 and S4R (probed; S3, S6, S8 and S8R read it), so their thermal bending
  was lost silently. A deck that changes one there is now warned, reduced physics.
* **`*BUCKLE` steps without a load** — a step whose loads are all zero (on an amplitude that
  is 0 at time 0, zero values, or none) has no buckling factor; ccx 2.23 prints noise of 1e9
  and more. One warning per step now says so; a zeroed card beside other loads is no longer
  warned.
* **Self-contact, contact roles and contact on shells**:
  * Under `--approximate`, a self-contact line becomes ccx's `S, S` with TYPE=SURFACE TO
    SURFACE ([APPROX]). On a strip folding onto itself it came within 0.1 % of symmetric
    node-to-surface pairs on a mild closure, and between ccx's two pair formulations on a deep one.
  * A TIED self-contact line (written as `*TIE S, S`) is left out with a warning: Abaqus rejects
    TIED self-contact, and ccx 2.23 looped on the tie until it was killed.
  * The Abaqus 2022+ names MAIN and SECONDARY are read as MASTER and SLAVE, so a `*CLEARANCE`
    or `*CONTACT PRINT` that uses them now reaches ccx (the clearance stopped ccx before).
  * Shell or membrane surfaces in finite-sliding node-to-surface pairs, or in pairs with NO
    THICKNESS, are warned (reduced physics): Abaqus ignores their thickness there, but ccx's
    expanded shells always count it.
* **`*HYPERFOAM, TEST DATA INPUT`** is commented out with a warning, like `*HYPERELASTIC`'s. ccx
  reads no test data and stopped on the card's missing coefficients.
* **Output frequency notes** — ccx writes all output of a step at one frequency. When the step's
  requests ask for different ones (a print card's FREQUENCY=100 beside preselected .frd output),
  a note now gives the frequency ccx writes.
* **Plastic `CPE4` / `CAX4`** — ccx 2.23 integrates them fully, without the selectively
  reduced volume terms of Abaqus' first-order quadrilaterals, so they lock in plastic flow and
  reach no limit load (a thick cylinder carried 1.4 times its limit pressure on any mesh; a
  bent strip 1.6 times its plastic moment on 4 elements through its depth). With a plastic
  material they are now flagged as reduced physics; `--approximate` writes `CPE8R` / `CAX8R`
  with a node at the middle of every edge (within 1.3 % of both), and a flagged plastic
  `CPE4R` / `CAX4R` the same way instead of its locking twin.
* **Hyperelastic D1 below 1e-10** — ccx 2.23 replaces it by 0.1 / μ0, a Poisson's ratio of
  0.475, whatever the deck's units: a neo-Hooke steel in Pa ran 9× too stiff in bulk (a
  cantilever deflected 0.86 of beam theory). Now warned as reduced physics, with the advice to
  rescale the units.
* **Notes** on `SECTION=RECT` beams, which ccx twists 1.19 times too stiffly on a square
  section (1.07 at a side ratio of 10), and on curved linear membranes in a geometrically
  linear step, whose near-mechanisms show as a node-to-node zigzag.
* **`*SHELL SECTION, DENSITY=` on conventional shells** — the mass per unit area was dropped
  with a note, so the modes came out up to 1.9× too high. Where mass acts, each material (each
  ply material of a composite) now gets a copy with DENSITY / t more, t the section's
  thickness, as continuum shells and membranes already did. The copy gives the added mass
  some rotary inertia, which Abaqus' section mass lacks (noted; small for thin shells). A
  varying thickness drops it with a warning. Copy names are cut to ccx's 80 characters.
* **Materials that neither conduct nor store heat in thermal steps** — ccx 2.23 gives every
  element temperature DOFs there. It stopped with no message (exit 255, a singular matrix) on
  a beam whose material had no `*CONDUCTIVITY` in a steady-state step, or also `*DENSITY 0` in
  a transient one. Where `*DENSITY` or `*SPECIFIC HEAT` is missing, it takes the value of the
  element it assembled before (probed). Such section materials, and the one made for a
  `*BEAM GENERAL SECTION`, now get `*CONDUCTIVITY 1e-30` (and `*SPECIFIC HEAT 0` where they have
  none): they carry and store no heat, as Abaqus' elements without temperature DOFs.
* **`*NGEN` arcs and skipped lines; GENERATE lines by position** — when a `LINE=C` arc's end
  nodes lie at unequal distances from its centre, Abaqus moves them radially onto one circle.
  Both now move onto their mean distance, with a warning (Abaqus' documentation does not give
  the radius); the arc was a spiral between them. An `*NGEN` line skipped for a missing end
  node or centre now counts as reduced physics. `*NSET` / `*ELSET, GENERATE` lines are read by
  position everywhere: a line with a blank first or last member is skipped (it was compacted,
  so `1, , 4` read as 1 to 4), and the planners read a negative or zero increment the way the
  set handler does.
* **Trusses at shell nodes, and the legacy `*DISTRIBUTING COUPLING`** — ccx 2.23 crashed without a
  message (exit 255) on some shell nodes a truss shares: its knot there could not turn about the
  shell normal. Where it ran, it was up to 1e-2 off. Such a truss now ends at a copy of the node,
  tied to it through a hub node with two knot beams, and matches the truss as a spring (probed).
  A `*DISTRIBUTING COUPLING` (DCOUP2D / DCOUP3D) now becomes the equations of `*COUPLING` +
  `*DISTRIBUTING`. ccx's card dropped the moments and the reference node's offset; the result
  now matches Abaqus' Verification Guide to 3 digits. A distributing coupling on membrane faces
  is written as equations too. ccx's card was 20 % off there, or transmitted nothing on M3D3.
  On plane-element edges, the weights now take each section's thickness. They had taken 1 for
  every edge: 39 % off with sections of thickness 1 and 3.
* **More `*EQUATION`s held by BCs in some steps** — two more cases no longer stop ccx 2.23
  ('dependent side of a MPC and a SPC'). In the first, each step holds one DOF of the equation
  ("crossed" holds); the BC at zero moves onto the DOF that step leaves free. In the second,
  the DOFs are held at nonzero values the equation satisfies, on one amplitude; the BC on the
  eliminated DOF goes. Both are exact (probed).
* **Where mass acts** — four planners asked it with two rules and two procedure lists. The
  StepModel now holds both: inertia (a dynamic or eigenvalue step) and weight (a GRAV,
  CENTRIF, ... load too). `*DYNAMIC TEMPERATURE-DISPLACEMENT` counts as inertia now, so a
  section's `DENSITY=` is no longer dropped there as unused.
* **Cards between two steps act in the next step** — ccx 2.23 applies a `*BOUNDARY` or `*CLOAD`
  written after a step's `*END STEP` in the next step (probed), but the planners read such cards
  five different ways, and loads or output requests there were commented out. They are now
  moved into the next step, after its procedure card, with a warning. A card after the last
  step no longer reads that step's procedure (a `*BOUNDARY, IMAGINARY` there got `LOAD CASE=2`).
* **One definition of a linear perturbation step** — the planners used three sets of
  perturbation procedures. Abaqus' list is now used everywhere: `*FREQUENCY`, `*BUCKLE`,
  `*COMPLEX FREQUENCY`, `*MODAL DYNAMIC`, `*STEADY STATE DYNAMICS`, `*RANDOM RESPONSE`,
  `*RESPONSE SPECTRUM`, `*SUBSTRUCTURE GENERATE`, `*MATRIX GENERATE`, or `*STEP, PERTURBATION`.
  A velocity BC carried over a `*RESPONSE SPECTRUM`, `*RANDOM RESPONSE` or `*MATRIX GENERATE`
  step was dropped after it (the step counted as a general one of unknown time). Its output
  requests and loads now follow the perturbation rules too.
* **`*BOUNDARY, LOAD CASE=2` cards no longer count as BCs** — the converter leaves a `*BUCKLE`
  step's buckling-mode BCs out (ccx has one set of BCs per step), but seven of its planners still
  counted them. Where they hold more than the LOAD CASE=1 cards, an OP=NEW that removes a BC was
  dropped as if the step re-specified every BC, and knot beams were added for BCs ccx never gets.
  ccx now gets the LOAD CASE=1 BCs, as the warning says.
* **`*NCOPY, POLE` projected from its pole** — the pole's node number (or its coordinates)
  was read as a `SHIFT` translation, so the copies landed elsewhere (reduced physics). Each
  copy now lies so that its old node is midway between the pole and it, as in Abaqus.
* **`*STATIC, DIRECT` with contact** — ccx's penalty contact can need a cutback where Abaqus'
  contact converges at the fixed increment, and under `DIRECT` ccx then stops ("solution seems
  to diverge"). In a model with contact pairs the step now gets automatic increments, with the
  fixed increment as the initial and the maximum one: the deck's increments wherever ccx
  converges. The corpus' Berkovich indentation deck now solves (in about 300 s, the corpus
  gate's limit).
* **`*DSFLUX`, `*SFILM` and `*SRADIATE`** — surface heat flux, film and radiation were
  commented out as having no ccx equivalent. They are now written as ccx's element-based
  `*DFLUX` / `*FILM` / `*RADIATE` on the surface's faces (`Sn` → `Sn` / `Fn` / `Rn`). They
  stay commented where ccx would act differently: an `OP=NEW` mixed with the element-based
  cards, faces another card also loads, shell faces, `*FILM PROPERTY` tables, cavity
  radiation.
* **`*MASS` on a rigid-body node in no other element** — ccx 2.23's `*FREQUENCY` stopped
  ("add_bo_st: coefficient should be 0"), e.g. on point masses carried by `*MPC BEAM`. Such a
  node now gets a massless tetrahedron that moves with the body, which changes nothing else.
* **Element types ccx lacks** — piezoelectric, thermal-electrical, infinite, acoustic and
  `JOINTC` elements were reported as "unknown to this converter", their node count guessed
  from the first line. The report now names the family, and connectivity is read with the
  right node count.
* **Follower tractions under NLGEOM** — a `TRVEC` normal to flat continuum faces, with
  `FOLLOWER=YES` and `CONSTANT RESULTANT=NO` (the defaults), now becomes a ccx face pressure
  instead of needing `--approximate`. Abaqus applies a follower traction's normal part along the
  current normal per unit current area, as ccx's NLGEOM pressure acts (probed: a cube turned
  90° by its held face, a stretched one). Shear parts, `FOLLOWER=NO` and `CONSTANT
  RESULTANT=YES` have no ccx load and still need `--approximate`. That includes the 16 corpus
  decks, which load an end face in shear. `FOLLOWER=NO` / `CONSTANT RESULTANT=YES` on a pressure
  card is no longer warned as reduced physics, since Abaqus reads them for tractions and edge
  loads only.
* **Tied contact pairs on a rigid surface** — a `*CONTACT PAIR, TIED` measured a shell slave's
  distance from its mid-surface, so a shell within `ADJUST` of the rigid master by its face was
  left to ccx's tie of its expanded faces (a cantilever strip 1.8× too soft); its half thickness
  now counts, as in Abaqus, unless `NO THICKNESS`. The tied nodes join the body in translation
  only (`PIN`), since a tied pair does not tie rotations.
* **A `*STEP` without `*END STEP`** was written inside the next step, where ccx stops, and the
  load audit and other step walkers counted the steps differently. It is now closed before the
  next `*STEP` (or at the end of the deck), with a warning.
* **`DEPENDENCIES=0`** (a plain table) gave "rows could not be parsed" and reduced physics on
  `*ELASTIC`, `*DENSITY`, `*PLASTIC` and other material cards, and left an anisotropic
  `*EXPANSION`'s shear coefficients unhalved. It is now read as a table without field variables.
* **Report fixes** — a deck loaded only by `*BOUNDARY, SUBMODEL` or `*TEMPERATURE, FILE=` no
  longer gets "applies no load"; a pressure on rigid elements that cannot be converted is a
  warned, commented-out line and reduced physics (an unreadable magnitude was dropped without a
  word); a `<name>` token no `*PARAMETER` resolves is reduced physics where it stays in model
  data; a velocity BC removed by a Riks step no longer gets a false warning in the next step; the
  velocity BC note no longer says a commented-out line was converted; output at times of a step
  ccx runs linearly is noted as written at the step end only (ccx solves it in one increment);
  `/` between two integers in `*PARAMETER` is noted (Abaqus 2023 and older floor-divide). The
  keyword reference no longer lists `*CYCLIC HARDENING`, `*NODAL THICKNESS` and `*NORMAL` as
  emitted unchanged, and lists `*MOHR COULOMB HARDENING`.
* **`--run`** — with an `-o` name not ending in `.inp` it ran ccx on `<name>.inp`, which can be
  the Abaqus deck; that is now a usage error. `--ccx NAME` / `CCX=NAME` is also looked up on
  PATH.
* **Contact forces in eigenvalue and modal steps** — ccx 2.23 segfaults on `*CONTACT PRINT`
  `CF`, `CFN` and `CFS` in `*FREQUENCY` (without PERTURBATION), `*BUCKLE`, `*MODAL DYNAMIC` and
  `*STEADY STATE DYNAMICS` steps, whatever the material, also when an earlier step's card
  carries them in. They are left out of those steps now (of every `*FREQUENCY` step), with a
  warning; an empty card ends a carried one, and the next general step gets the
  cards Abaqus carries into it again.
* **Explicit dynamics before a `*FREQUENCY` step** — the converter writes NLGEOM on an explicit
  step and again on the general steps after a `*FREQUENCY` or `*BUCKLE` step, so ccx iterates
  them: `*EL PRINT ELKE` and `*EL FILE SDV` are kept there now (they were dropped).
* **Element energies after a `*DYNAMIC` step** — ccx 2.23 adds the strain energy the model
  holds when a `*DYNAMIC` step after the first step starts to ELSE and ENER once more, and
  keeps it in later steps. A note says so where a deck asks for them there.
* **`WEIGHTING METHOD` on a distributing coupling kept as ccx's card** — ccx 2.23 accepts the
  parameter but ignores it, weighting by tributary area alone (probed). The equation form
  applies `LINEAR`, `QUADRATIC` and `CUBIC`. Where the card stays ccx's, as under NLGEOM without
  `--approximate`, such a weighting is now warned and flagged as reduced physics.
* **Shell and beam rotations in steps ccx runs nonlinearly** — without NLGEOM, ccx 2.23 still
  runs a step with a plastic, creeping, hyperelastic or user material, a contact pair, or a
  `*DYNAMIC` or coupled procedure through its nonlinear solver. There it turns its shell/beam
  rotation constraints with the finite rotation, where Abaqus keeps rotations linear. These
  constraints are the mean-rotation MPCs of non-zero rotational BCs and moments, and the knots
  (frame joints, folded shell edges, knot beams). The results drift by about theta^2 of max |u|
  (1 % at 0.1 rad), and by 0.4-1 % at a beam knot turning 0.01 rad. Held rotations are exact.
  ccx has no linear form, so such a deck is now warned and flagged as reduced physics.
* **Rigid constraints that still kept ccx's finite rotations** — in a deck written as linear
  rigid equations (a step ccx runs nonlinearly without NLGEOM), three forms kept ccx's own
  constraint, which turns with the finite rotation (2-8 % off, reduced physics). These were a
  reference node with a `*TRANSFORM`, a coupling of some translations of transformed nodes, and
  a `*KINEMATIC COUPLING` with a rotation-only line on shell/beam nodes. They are now exact
  equations: the transformed nodes' terms go through twin nodes, and the rotation-only line
  becomes rotation ties.
* **Coupling along an `ORIENTATION` with a member BC that stopped ccx** — a member BC on the
  global DOF that ccx's own coupling eliminates along a turned axis stopped ccx. Without NLGEOM,
  such a coupling is now written as its linear equations, and ccx holds both the coupling and
  the BC.
* **Invalid or incomplete source decks** — the report now names what is missing, where ccx
  used to stop with nothing explained: a section on an element set the deck never defines or
  that holds no element; elements no section covers; an element set where `*INITIAL
  CONDITIONS, TYPE=TEMPERATURE` (`VELOCITY`, `DISPLACEMENT`) takes a node set; a field that is
  not a number in a material, procedure or `*AMPLITUDE` card (a template's `#E`); elements
  whose repeated nodes leave them no area or volume; a `*PARAMETER` given as a `<name>` no
  block defines (a template's placeholder), with what is computed from it; `*INCLUDE, FILE=`.
  An assembly `*NSET` / `*ELSET` whose `INSTANCE=` names no instance kept its labels, which
  then named another instance's nodes: it is left out (warned).
* **Cards ccx 2.23 stopped or crashed on, without a warning** — each is now written in a form
  ccx runs, or warned (reduced physics):
  * `*RIGID BODY` with `ELSET` and a `PIN` / `TIE NSET`: one `NSET` of all their nodes (ccx
    takes one or the other).
  * `*COUPLING`, `*KINEMATIC` of some translations, such as `3, 3`: a rotation of the reference
    node that no coupled DOF uses crashed ccx (no message). It is held at zero, which is exact.
  * `*VISCO` without `CETOL` (fixed increments in Abaqus): `DIRECT, CETOL=1.E30`.
  * An element `*SURFACE` line without a face label: the exterior faces of its continuum
    elements, as in Abaqus. On shells and beams the line is left out (warned).
  * `*SOLID SECTION, COMPOSITE`: plies of one material in the same directions become a plain
    solid section. Other layups are commented out (warned); ccx stopped on them.
  * `*BOUNDARY` on DOF 10 or 12–30: dropped like DOFs 7–9 (warned where an element has it).
  * An `*ORIENTATION` without axes (`1., 0., 0.`), or `OFFSET TO NODES`: written as the global
    axes where only direction-free sections use it. Otherwise it is commented out (warned).
  * `*ELASTIC, TYPE=SHEAR` and `*FRICTION, USER` are commented out (warned). The user
    friction's first property had been written as mu.
* **Indented keyword lines** — Abaqus reads `  *NODE` as `*NODE`; the converter read a keyword
  `*NODE` with no CalculiX equivalent, so an indented `*INSTANCE` left a deck without its mesh.
* **Abbreviations** — Abaqus reads any unambiguous abbreviation of a keyword, parameter or
  value (`*INITIAL CONDITION`, `VAR=PRESELECT`, `F=1`, `TYPE=ISO`, `SYSTEM=C`). The converter
  knew a few; it now reads them all in full against the Abaqus keyword list and the parameters
  of the keywords it converts, with a note. An ambiguous one is warned and kept as written.
  `*AMPLITUDE, VALUE=ABSOLUTE` whose every load / BC has magnitude 1 is exact in ccx (magnitude
  x amplitude) and is no longer reduced physics.
* **Self-contact** — a `*CONTACT PAIR` line with one surface, or the same surface twice, passed
  through, and ccx 2.23 stopped on the first ("allocont: master surface"). ccx's own `S, S`
  runs, but is not Abaqus' two-way self-contact (probed: half the contact force of a strip
  folding onto itself), so the line is commented out with a warning (reduced physics).
* **`*HYPERFOAM`, N=1** — ccx 2.23 gives an N=1 hyperfoam (the default) no stiffness: it
  stopped without a message in static and buckling steps and returned frequencies of 0. It is
  now written as N=2 with mu1 halved in both terms (the same energy), which ccx solves (closed
  form, beam frequency and buckling load). Warned: unequal exponents (N >= 2) in eigenvalue
  steps, where ccx's tangent puts frequencies and buckling loads 9-14 % low (reduced physics),
  and static or `*VISCO` steps, which ccx 2.23 did not converge beyond one element.
* **Overclosed contact before a `*FREQUENCY` step** — overclosures against shell faces
  (thickness and `OFFSET`, where Abaqus counts them), from slave shells and against rigid
  surfaces are now detected. Under `--approximate`, a `*FREQUENCY` step after a linear base
  that only an overclosure stresses gets `PERTURBATION` ([APPROX]: much closer to Abaqus than
  the plain step, which drops contact).
* **Rotated instances** — a part's `*EQUATION`, kinematic couplings of some DOFs and SPRING1 /
  SPRING2 kept the part's DOF numbers in a turned `*INSTANCE`, so they acted along the wrong
  directions. Abaqus turns them with the instance. Each equation term now becomes terms on the
  global DOFs. A coupling or spring takes the global DOFs its turned axes lie along, or else the
  instance's axes as `ORIENTATION=`.
* **Section options in parts** — `*TRANSVERSE SHEAR STIFFNESS`, `*SECTION POINTS`, `*HOURGLASS
  STIFFNESS` and a part section's other options went out once, apart from their section. They
  were judged without it, e.g. reduced physics after a beam written as U1, where a flat deck
  gets a note. They now go with each instance's copy of the section.
* **Static perturbation and `*BUCKLE` leftovers** — a static perturbation step's traction or
  other load written as nodal forces, on what a base-state load on an amplitude loads, was
  dropped (warned); it is now added to the base forces at the amplitude's end value, without
  the amplitude. `*BUCKLE` has no time period either, so Abaqus applies its loads and BCs at
  their amplitude's time-0 value; ccx 2.23 ignored the amplitude (the full load). They are now
  scaled by it, and a zero there is warned. Shell temperature gradients in a static
  perturbation step add to the base state's where it has the same kind of line (warned before);
  other mixes stay warned.
* **`*SHELL SECTION, DENSITY=` on continuum shells** — the mass per unit area was dropped
  (silently on a plain section), so the modes came out about 2× too high. Where mass acts,
  each material now gets a copy with DENSITY / t more, t the mesh's thickness, as membranes
  already did; plies too. Where the thickness varies the parameter is dropped with a warning.
* **Mass scaling in transient coupled temperature-displacement steps** — the material made
  from `*BEAM GENERAL SECTION, DENSITY=` and the point masses that carry a rigid body's
  `*ROTARY INERTIA` kept their full mass (the stars a net negative mass at the body's node).
  They are now scaled like the deck's own masses.
* **Mesh generation with blank fields** — `*ELGEN`, `*NGEN` and `*NFILL` dropped blank
  (default) fields and read the rest one place early: `*ELGEN` line `1, 4, , , 3, 10, 10` gave 40
  wrong elements instead of 12, and an `*NGEN` arc with a blank increment generated nothing.
  Fields are now read by position with Abaqus' defaults. `*NGEN` also takes the extra point
  from its coordinates (fields 5–7, in the `SYSTEM=` frame) when no node is given, and the arc
  normal from fields 8–10 (5–7 were read as the normal). `*NFILL` takes the default increment
  1 (the line was skipped) and puts a bounding node without coordinates at the origin, as
  Abaqus does. `*NCOPY, MULTIPLE` with a rotation now translates once, then turns each copy
  (copy k was translated k times). A `*NSET` / `*ELSET, GENERATE` line that is not numbers is
  now warned and reduced physics (the set came out empty without a word).
* **Distributing couplings move their reference node** — ccx 2.23's `*COUPLING` + `*DISTRIBUTING`
  only spreads the reference node's loads over the surface: a BC on the node moved nothing, the
  node printed U = 0 and a beam on it hung free; a card without DOF lines (Abaqus: all DOFs)
  spread no moment either. Abaqus moves the node with the coupling nodes' weighted mean motion
  and turns it with their weighted least-squares rotation. The coupling is now written as
  `*EQUATION`s of that constraint, on node surfaces too (ccx stopped), with Abaqus' weights:
  tributary areas, a node surface's areas, `WEIGHTING METHOD` (ignored before) and an `INFLUENCE
  RADIUS` (each facet's areas scaled by the part of it within). Under NLGEOM, where the
  equations would turn with the surface, the coupling stays ccx's card unless `--approximate`,
  warned.
* **A truss numbered below the beams at a node** — ccx 2.23 gives a node its lowest-numbered
  beam or truss element's expansion, so such a node had no rotations: ccx held the beams'
  rotation there (a cantilever 93 % stiffer) and stopped on a rotational BC, moment or equation
  there. The truss now ends at a tied copy of the node, which gets a knot beam; a beam's
  pre-tension cut node that only trusses share keeps its rotation tie the same way.
* **`S4R` shells** — ccx 2.23 expands an `S4R` into one `C3D8R` brick integrated at a single
  point on the mid-surface, so its bending is resisted only by the hourglass stiffness ccx adds
  to that brick, not by the section, in every step: a simply supported plate of a/t 100
  deflected 1/50 of the plate solution, vibrated 7× and buckled 97× higher; at a/t 10 it
  deflected 3.7×. A plain `S4R` is now reduced physics, with a warning; `--approximate` writes
  it as `S4` (within 2.5 % on those plates).
* **One-point plane, membrane and beam elements** — ccx 2.23 expands `CPS4R`, `CPE4R`, `CAX4R`,
  `M3D4R` and its own `B31R` into one `C3D8R` brick too, and the hourglass stiffness it adds to
  that brick, all that resists the element's bending, grows with the square of the element's
  size over the brick's depth: the plane thickness; 1 in the deck's length unit for plane
  strain (a `CPE4R` cantilever deflected 1.02× beam theory in m, 0.06× in mm); the 2° sector,
  0.035 r, for axisymmetry. Where the median ratio exceeds 3 (1.5 with a plastic material, as
  that stiffness does not yield: a limit load +24 % on 4 elements through the depth), and on
  every `M3D4R` (a stretched membrane under pressure: 0.16 of its deflection) and `B31R` (0.6–7×
  beam theory), they are now reduced physics with a warning; `--approximate` writes `CPS4`,
  `CPE4`, `CAX4`, `M3D4`, `B31`. A note where most `C3D8R` bricks are over 3 times as wide as
  thick, which bend too stiffly in ccx.
* **`--approximate` writes a coarse `S4R` as `S8R`** — where an element is more than 6
  thicknesses wide, with midside nodes as on composite shells: `S4` locks there (8 × 8 elements,
  a/t 100: 26 % in bending, a buckling load 37 % high), `S8R` is within 2 %.
* **Numbers longer than 20 characters** — ccx 2.23 reads only a field's first 20 characters, so
  a longer number in the deck (or a `*PARAMETER` value) stopped it (`-5.148903517857142e-05`:
  "*ERROR reading *CLOAD") or was read as another number (`2.500000000000000000e-1` as 2.5).
  Such numbers are now written to 12 significant digits, with a note.
* **Steps ccx cannot run: Riks and complex frequency** — a `*STATIC, RIKS` step without
  `--approximate` had only its procedure commented out, and ccx repeated the previous step's
  procedure (after a static step a load-controlled `*STATIC`) without a word; a `*COMPLEX
  FREQUENCY` step, whose damped modes ccx does not compute (it takes only `CORIOLIS` or
  `FLUTTER`), stopped ccx at input. Both now get `*NO ANALYSIS`, where ccx stops after the
  steps before it, with the step's other cards as comments (warned, reduced physics).
* **`*MODAL DYNAMIC` increments** — ccx stopped such a step at 100 increments (or its `INC=`),
  where Abaqus runs every increment of the step's period: `INC=` is now written.
* **A `*FREQUENCY` step's own loads** — Abaqus ignores them; ccx carried them into the next
  general step and took them off over it (its first increment 7.5 % of the motion off under
  NLGEOM). They are now commented out.
* **Print cards after modal and steady-state dynamics** — the empty `*NODE PRINT`, `*EL PRINT`
  or `*CONTACT PRINT` written in such a step of a plastic model (ccx 2.23 segfaults on what it
  would carry there) also ended the request for the later general steps, which Abaqus prints:
  the next general step now gets the cards again.
* **Other steps ccx cannot run** — a step of an Abaqus procedure ccx lacks (`*GEOSTATIC`,
  `*SOILS`, `*MATRIX GENERATE`, `*RANDOM RESPONSE`, `*RESPONSE SPECTRUM`, `*DIRECT CYCLIC`,
  `*FATIGUE`, `*DYNAMIC TEMPERATURE-DISPLACEMENT`, `*COUPLED THERMAL-ELECTRICAL`, ...) was left
  without a procedure, and ccx ran it as the previous step's (a `*SOILS` step's loads in a
  load-controlled `*STATIC`) without a word. Such steps now get `*NO ANALYSIS` too (warned,
  reduced physics). The load audit skips the steps after one, which ccx never reaches.
  ccx 2.23 segfaults at `*NO ANALYSIS` in a model with a plastic, creeping, Mohr-Coulomb,
  deformation-plasticity or user material (also at Riks and complex frequency steps): there a
  first step is left without a procedure, where ccx stops all the same, and a later one ends the
  deck, so ccx runs the steps before it and finishes.
* **Print cards of perturbation steps** — ccx carried a perturbation step's own `*NODE PRINT`,
  `*EL PRINT` or `*CONTACT PRINT` into the next general step, where Abaqus prints the last
  general step's requests. That step now gets those cards again, or an empty card ending them.
* **Face loads of different sources across steps** — Abaqus adds a later step's `*DLOAD` /
  `*DSLOAD` to an earlier one on the same faces when it comes from another surface, element set
  or card; ccx 2.23 keeps one value per face and the later line replaced it (a tip pressure of
  1, then 2 from another surface: ccx 2, Abaqus 3). The earlier load is now given again in that
  step (also `BX` / `BY` / `BZ`). On another amplitude than the later line's this is
  impossible (ccx stops), so it is warned (reduced physics). `*DSLOAD, IMAGINARY` →
  `LOAD CASE=2`, as on `*DLOAD` (it acted in phase).
* **Concentrated loads of different sources across steps; load amplitudes** — the same for
  `*CLOAD`: a node loaded through a node set and later by its number (or another set) carries
  both in Abaqus, ccx kept the later line (-2 for -3); the earlier line is now given again. A
  load on a step-time amplitude given again (also after another card's `OP=NEW`) gets the value
  it ended with and no amplitude: ccx started it over, or stopped on two amplitudes on one face.
  Load cards of one step with the same `AMPLITUDE` and `TIME DELAY` become one; a line on a face
  or node DOF that an earlier card of the step loads on another amplitude is left out, warned
  (ccx stopped on both).
* **Element output in steps ccx 2.23 runs linearly** — `*EL FILE SDV` segfaulted ccx in a
  `*VISCO` step of an elastic material and in a Riks step under `--approximate`; both are
  dropped there now, as in a linear `*STATIC` step. A `*FREQUENCY` or `*BUCKLE` step makes ccx
  run the next `*STATIC` step linearly even after a `*DYNAMIC`, heat transfer or coupled step,
  where `*EL PRINT ELKE` and `*EL FILE SDV` segfaulted it; they are dropped there too. Without
  such a step in between, SDV is now kept in a static step after those steps (it was dropped).
* **`*EL PRINT ELKE` after a `*FREQUENCY` step** — ccx turns ELKE off for every later step;
  the first later step that carries the request now gets its cards written again.
* **`*CONTACT PRINT`** — passed through before; now its variables are checked against ccx
  2.23's. `CFN`, `CFS` and `CFT` (ccx's `CF`) get one card per face-to-face contact pair with
  its `SLAVE` and `MASTER` (ccx stopped without them and segfaults on a node-to-surface pair).
  Other Abaqus variables and `NSET`, `SUMMARY`, `TOTALS` are dropped with a note; `FREQUENCY`
  joins the step's output control; without a ccx contact pair the card is dropped.
* **Input left out without a word** — the report now says where the conversion leaves input
  out: a `*PART` that no `*INSTANCE` names (a note; a warning in a deck without any instance,
  which came out empty: about 100 corpus decks, mostly include fragments); a composite ply line
  without a thickness or a material (a warning; one without a material is no longer written);
  the section parameters the continuum-shell, U1, expanded general-beam and `--approximate`
  I-beam cards do not carry; `EIGENSOLVER=`; and, warned, `*NGEN`, `*NFILL`, `*TIME POINTS`,
  `*DSLOAD` and tied `*CONTACT PAIR` lines Abaqus would reject, nameless `*NSET` / `*ELSET`
  cards and connector elements without nodes.
* **Distributing coupling with an `INFLUENCE RADIUS`** — ccx 2.23 ignores the radius, so the
  coupling spread over the whole surface (reduced physics). It is now written on the facets
  with a node within the radius, or on the nearest facet where it holds none.
* **Contact pairs that are commented out** — a `*CONTACT PAIR` on an analytical surface the
  converter does not mesh no longer counts as a step ccx runs nonlinearly, so the deck's rigid
  constraints stay ccx's own. Either form is exact; only the notes change.
* **Large `*BUCKLE` factors** — under a unit load the factor is the buckling load itself, and
  ccx 2.23, which shift-inverts about 1, returns it the less accurately the larger it is and the
  more slender the model (probed, 1 % off: near 500 on a plate 1000 times as wide as thick, 1e7
  at 100 times, 1e9 on a beam). The `*BUCKLE` note now says so; a load just below the lowest
  buckling load keeps the factors exact. No digest warning: where the error reaches 1 % depends
  on the model too much for one threshold.
* **Upgraded beams between kinematically coupled nodes** — the midside node the converter adds
  to a B31 under `SECTION=CIRC`, `PIPE` or `BOX` stayed out of a kinematic coupling (or a
  node surface or set) holding both its end nodes, so the beam sagged between them where
  Abaqus' linear beam moves rigidly (probed: 5.4 % of the motion under gravity, with the
  translations coupled). It now joins, as it joins a `*RIGID BODY`; a distributing coupling
  keeps its nodes (it would load mid-span). The midside node now also joins node-based
  surfaces and `*SUBMODEL` sets, as a shell's new edge nodes do, and stays out of `UNSORTED`
  sets.
* **Membrane `DENSITY=` in a deck with a `*COUPLED THERMAL-ELECTRICAL` step** — the section mass
  was left out (warned) to keep the heat capacity of a step that ccx does not run (the step is
  commented out); it is now carried by the material copy, as in other decks.
* **`*BOUNDARY` line with a last DOF that is not a number** (`TOP, 3, X, 0.01`) — passed through
  as before, on which ccx stops; it is now warned, and no planner reads it as a BC on DOF 3
  (three of seven did).
* **`*ROTARY INERTIA` on a turned `*ORIENTATION`** — an orientation with an additional rotation
  line was refused (the rigid body's rotary inertia not converted, reduced physics). Its turned
  axes are the inertia axes, as for connectors and coupling orientations, and are now used.
* **`*KINEMATIC COUPLING, REF NODE=<set>` of several nodes** — Abaqus requires the set to hold one
  node; the converter took the first without a word. It is now warned, as on `*RIGID BODY`.
* **Analytic amplitudes in `*MODAL DYNAMIC` steps** — a `PERIODIC`, `MODULATED` or `DECAY`
  amplitude was tabulated over the general steps' time only: a modal dynamic step read it past
  the table's end (constant there), and a deck with no general step lost it (ccx stopped). The
  table now covers each modal dynamic step's time period too.
* **More ccx 2.23 segfaults with a plastic or creeping material** — contact output (CDIS, CSTR,
  CELS) in modal and steady-state dynamics steps, own or carried in, is now left out there with
  a warning. `*FREQUENCY` steps after an NLGEOM step no longer report their FOLLOWER options
  and tractions as reduced physics: Abaqus ignores their loads.
* **Pre-tension of a truss or beam cut** — ccx 2.23 deletes the element a `*PRE-TENSION
  SECTION, ELEMENT=` names and ties its end nodes along the normal only: the closure of a held
  bolt missed the element's own length (33 % low for a bolt of two elements), no shear, moment
  or torque crossed the cut, and ccx stopped on trusses, quadratic and circular-section beams.
  Abaqus puts the cut at the element's last node and keeps the element. The element now ends
  at a copy of that node, displaced from it by the pre-tension node's DOF 1 along the normal,
  with the node's rotations.
* **Static perturbation values on what the base state loads** — Abaqus reads a `*STEP,
  PERTURBATION` `*STATIC` step's load and BC values as changes of the base state's; ccx 2.23
  took a value on a node DOF, face or body load that the base state also loads as its new
  value (a cube: 0.022 off a response of 0.037). Such lines now get the base value added.
  `OP=NEW` on a `*CLOAD`, `*DLOAD` or `*DSLOAD` there removes nothing in Abaqus, so it is
  dropped (ccx removed the base state's loads). A BC on a DOF the base state leaves free, a
  released base BC and a value on an amplitude cannot be added up: warned (reduced physics).
* **Eigenvalue steps with contact or hyperelastic temperatures** — ccx 2.23 leaves contact
  out of `*BUCKLE` altogether, with or without `PERTURBATION` (probed: a column braced by
  touching blocks kept its free factors): now warned (reduced physics). An initial
  overclosure stresses the base state (Abaqus resolves it as an interference fit in the first
  general step; probed alike in ccx): a `*FREQUENCY` step after it no longer gets
  `PERTURBATION` as an unstressed one. Exceptions: `ADJUST`, which moves the nodes
  strain-free (a node set: its nodes), and a `*CLEARANCE` that sets a gap.
  Temperature-dependent `*HYPERELASTIC` / `*HYPERFOAM` coefficients now count as heated
  materials there, as `*ELASTIC` rows do. Contact pairs on unconverted analytical surfaces no
  longer count as contact.
* **Static perturbation temperatures, amplitudes and zero BCs** — in a `*STEP, PERTURBATION`
  `*STATIC` step a `*TEMPERATURE` is a change of the base state's temperatures (the initial
  ones before any general step), and an amplitude counts at its value at time 0 (Abaqus); ccx
  2.23 read the temperature as the new one and applied the amplitude's end value. The base
  temperature is now added, and values on an amplitude are scaled by its time-0 value; one the
  converter cannot evaluate there is warned. A zero BC on a DOF the base state leaves free holds
  its base-state value: written as `*BOUNDARY, FIXED` where ccx then holds that value (right
  after the general step or `*FREQUENCY` steps; translations of nodes without `*TRANSFORM`),
  warned elsewhere. Temperatures there with temperature-dependent materials are warned.
* **New midside nodes of `*TRANSFORM` edges in ramped steps** — where Abaqus ramps a BC
  without AMPLITUDE and ccx would step it (`*DYNAMIC` after an earlier step, say), the midside
  node's lines were stepped and flagged as reduced physics: its own BCs before the step went
  unseen (2e-3 off at a free node). They now ramp with its end nodes'.
* **Velocity and acceleration BCs on new midside nodes of curved edges** — under a cylindrical
  or spherical `*TRANSFORM` they are now interpolated in global components, as displacements
  are since 1.4.0 (3.5e-4 off at the node before), and no second, approximated line reaches
  that node.
* **Two rotational BCs on a shell node with a `*TRANSFORM`** — where neither held axis nor the
  free one is the shell normal, ccx 2.23 also holds the free rotation's in-plane part (a second
  mean-rotation MPC; probed: 30 % off on a cylindrical panel). Now warned, reduced physics.
* **12 significant digits** — the constants of `*ELASTIC, TYPE=LAMINA`, rows interpolated at
  field variable 0 (`DEPENDENCIES=`), the `--approximate` I-beam's `RECT` and the `*FRICTION`
  coefficient were written to 6 (up to 5e-6 off); they now get 12, as every other real.
* **`*EQUATION` terms that ccx holds twice** — ccx 2.23 mis-assembles an equation that holds a
  DOF twice: the constraint holds, the answer does not. A deck's own equation with a term
  written twice (78 % of max |u| off), or with several local translations of a transformed
  node whose axes share a global component (108-130 %), passed through; under NLGEOM ccx did
  not converge. Repeated terms are now summed, and such local terms go through the node's
  untransformed twin, as `*MPC PIN` does since 1.4.0 (exact, also under NLGEOM).
* **Connectors between two transformed nodes** — where a connector's equation kept several
  local translations of one node that ccx expands into a repeated DOF, a linear step could be
  29-40 % of max |u| off without a message (where ccx's own substitution does not merge them:
  the other node's axes keep a global one), and under NLGEOM or explicit dynamics the connector
  was commented out. Such a node now goes through its twin (exact, linear, NLGEOM and explicit).
* **Reaction force at a rigid body's own node** — ccx 2.23 prints the reaction at a `*RIGID
  BODY` reference node that is one of the body's nodes as zero (its own elements' forces
  alone), e.g. at an indenter whose reference node is a node of its mesh. Such a body now gets
  a free reference node at the same place, which takes the reference point's BCs, loads and
  output.
* **`Converter.convert` closes an unterminated `*STEP` as `read_blocks` does** — with the same
  warning, for a caller that builds its blocks itself. Such blocks were written with the next
  step inside the open one, where ccx stops. Decks read from a file are unchanged.
* **Converter crashes on valid decks** — on shells or beams, a general step after a static
  perturbation step that follows another perturbation step with BCs of its own (the general
  step's redundant `*BOUNDARY, OP=NEW` is now left out); a contact pair whose master face is
  collapsed to a triangle (an S4 or C3D8 given a node twice) in a deck with a `*FREQUENCY`
  step; `*NODE, INP=` (INPUT abbreviated) in an included file whose data file sits beside it.
  An error reading a deck now exits 4 with the conversion-failed message, not a traceback.
* **Malformed input reported instead of crashing the converter** — `*NSET, ELSET` without a
  value; a U1 beam on an undefined node; a kinematic coupling of 2-D members along an
  `ORIENTATION` axis normal to their plane (warned: it couples nothing there); `*NFILL, BIAS`
  below 1 on many intervals; a distributing coupling in a deck without nodes; a `*PARAMETER`
  nested too deep for Python's parser. A `*PARAMETER` string format over 100000 characters
  wide, and `round(x, -n)` with a huge n, could exhaust the memory: refused / bounded.
* **`*STEP, NLGEOM=NO` after an NLGEOM step** — Abaqus keeps NLGEOM on once a step has
  switched it on; ccx ran such a step geometrically linear (a cantilever's tip 8.13 against
  5.05, without a message; with plasticity ccx segfaulted). It is now written `NLGEOM`, with
  a note.
* **No false "ccx segfaults" after an NLGEOM step** — a plastic or creeping model's `*STATIC`
  step after a `*FREQUENCY` step was warned as segfaulting, and flagged reduced physics, also
  where NLGEOM carries on into it in ccx from an earlier step, which ccx solves.
* **Rigid constraints in more steps ccx iterates** — without NLGEOM, ccx turns its RIGID MPCs
  with the finite rotation also in a `*STATIC` step after a heat transfer, dynamic or
  (un)coupled step, with a `*DEFORMATION PLASTICITY` material, and in an explicit step with
  `NLGEOM=NO` (7 % off at 0.3 rad after a heat transfer step, 25 % at 0.5 rad in an explicit
  one, without a warning). Rigid bodies and couplings are now the linear `*EQUATION`s Abaqus
  solves there (exact). One rule now says which steps ccx iterates; after an `*UNCOUPLED
  TEMPERATURE-DISPLACEMENT` step it also keeps `*EL PRINT ELKE`, which was dropped as for a
  linear step.
* **Explicit steps with `NLGEOM=NO`** are geometrically linear in Abaqus/Explicit and in ccx
  (probed), and no longer count as NLGEOM steps: links, couplings and twists get their linear
  forms there.

## 1.4.0 (October 2026)

Steps as ccx 2.23 reads them: `OP=NEW` on loads and boundary conditions; buckling and frequency
steps with their preloads, prescribed displacements, base-state temperatures and contact; modal
and static perturbation steps, and the general steps after them. Rigid bodies and kinematic
couplings as linear equations wherever ccx would turn them with the finite rotation, and
couplings' `ORIENTATION`, `INFLUENCE RADIUS` and several reference nodes. Output requests ccx
2.23 stops or crashes on kept out; `*INCLUDE` read as text, blank fields and blank-free parameter
names read as Abaqus reads them; a `--run` judge that counts a step that solved nothing as
unsolved, and a warning where ccx's `*BUCKLE` misses the lowest factors; and the fixes of a
second whole-file code review. Corpus on ccx 2.23: 232 decks gated, 188 solving their own
physics.

* **Member BCs of a coupling along an `ORIENTATION=`** — where a kinematic coupling ties only
  some local translations, the converter judged its members' BCs by the global DOF numbers.
  A BC the coupling does not hold was taken off as implied (0.1-0.2 of max |u| off), and ccx
  stopped on BCs and `*EQUATION`s on the global DOF it eliminates. Those are now judged along
  the coupled axes. A BC that the coupled axes only partly cover stays, with a warning: Abaqus
  does not document which global DOF it eliminates there.
* **Coupling `REF NODE=` a set of several nodes** — Abaqus couples each reference node to the
  surface nodes within its own `INFLUENCE RADIUS`; the converter coupled the first only. Each
  now gets its own coupling. A kinematic coupling without a radius, or whose spheres share a
  node, keeps the first reference node, with a warning (reduced physics).
* **`*EL PRINT ELKE` where ccx 2.23 segfaults** — ccx crashes computing element kinetic
  energies in a `*BUCKLE` step and in a `*STATIC` or `*VISCO` step it runs linearly (probed).
  The converter now drops `ELKE` there, with a note: such a step has no kinetic energy. ccx
  carries `*EL PRINT` into later steps, so the cards are written again without `ELKE` in such a
  step, and with it in the next step where it runs. `*CONTACT PRINT CELS` (contact energy) in a
  later step now also gets `ENER` in step 1, so ccx no longer stops on it in a nonlinear run.
* **Rigid constraints in the other steps ccx runs nonlinear** — ccx 2.23 also turns the RIGID
  MPCs of `*RIGID BODY` and kinematic couplings with the finite rotation without NLGEOM in a
  coupled temperature-displacement step and in a `*STATIC` (a perturbation one too) or `*VISCO`
  step of a model with a plastic, creeping, hyperelastic or user material (used or not) or a
  contact pair: a 0.36 rad tip turn was 7 % off the linear answer. There too they are now the
  linear `*EQUATION`s Abaqus solves (exact), as in a linear `*DYNAMIC` step. A kept BC on a
  rotation that a rigid constraint ties is now flagged as reduced physics.
* **An `*EQUATION` held by BCs in some steps only** — where a step's BCs hold every DOF of an
  equation (both tied DOFs held in a `*FREQUENCY` step, say), ccx stopped ("`*ERROR in
  cascade`": a BC on the equation's dependent DOF), while Abaqus solves it. The BC on that DOF
  now goes in the steps whose BCs hold the equation's other DOFs at zero, so the equation holds
  it there, and the steps after keep the tie. Nonzero values stay as they were, warned.
* **General steps after linear perturbation steps** — NLGEOM written on a perturbation step
  switched NLGEOM on for the general steps after it (ccx then ran them nonlinear), kept ccx's
  nonlinear `*RIGID BODY` in a `*DYNAMIC` deck (7 % off) and gave an Abaqus UMAT the
  large-strain interface; Abaqus keeps it in that step, and the converter drops it there
  where the base state is linear.
  ccx 2.23 counts a `*MODAL DYNAMIC` step's time in the total time, so a later step read a
  `TIME=TOTAL TIME` amplitude late (at 2.5 for 2.0); such steps now use a copy shifted by that
  time. With a plastic or creeping material ccx segfaults in a `*BUCKLE` step, and in a
  `*STATIC` or `*VISCO` step without NLGEOM after `*FREQUENCY`: now warned (reduced physics).
  It also segfaulted on the element output and RF of modal and steady-state dynamics steps,
  which are now left out there, with a warning.
* **Coupling `INFLUENCE RADIUS=`** — ccx 2.23 ignores the parameter and coupled the whole
  surface. Abaqus couples the nodes of a node surface within the radius of the reference node,
  and every node of each element face the radius reaches; if it reaches none, those of the
  nearest face. A kinematic coupling now gets a node surface of those nodes (its linear
  equations in a `*DYNAMIC` deck cover only them); a node surface with no node within the
  radius is commented out, with a warning. A distributing coupling keeps its surface, warned
  where the radius leaves nodes out.
* **Coupled rotations along a coupling `ORIENTATION=`** — the rotations of knotted shell and
  beam members were tied about the global axes where only some rotations are coupled (1.6 %
  off a model turned into the orientation's axes). They are now tied about the orientation's
  axes; an orientation whose axes are not known, or NLGEOM (Abaqus turns the axes with the
  reference node), leaves them free, with a warning (`--approximate` ties them about the
  initial axes under NLGEOM).
* **Blank data fields read as 0, in place** — Abaqus reads a blank field as 0; the converter
  dropped it and read the later fields one place early. An `*ORIENTATION` line
  `0., 1., , -1., 0., 0.` made ccx exit, others gave other axes. A blank `*TRANSFORM` field left
  the node's axes unknown, so its moments on a ccx knot acted about the global axes.
  `*INITIAL CONDITIONS, TYPE=STRESS / PLASTIC STRAIN / SOLUTION`: `1, 100., , 50.` gave syy = 50,
  and the CAE line `Set-1, , , , , 20` gave SDV 1 = 20 instead of SDV 5.
* **Blank fields in moved or turned instances** — the assembly flattener dropped them too: a
  part's `*ORIENTATION` (or orientation `*DISTRIBUTION`) line `1., , , , 1.,`, a `*TRANSFORM`,
  a `*NORMAL`, a `*PRE-TENSION SECTION` normal and a beam's n1 line stayed in the part's axes,
  and a blank in the instance's own translation or rotation line left the part unmoved or
  unturned. `--approximate`'s RECT for an I-beam wrote n1 `0., , -1.` as `0., -1.` and
  commented out a profile with a blank first field.
* **Initial temperatures on several cards** — the line that gives the nodes no
  `*INITIAL CONDITIONS, TYPE=TEMPERATURE` card lists their Abaqus default, 0, was written on
  every card, so each card set the earlier cards' nodes back to 0 (CAE writes one card per
  field). It now goes on the first card only.
* **Composite ply angles** — an angle with a Fortran exponent (`4.5D1`) was read as an
  orientation name, and ccx stopped. A ply on an orientation named INF crashed the converter,
  one named NAN got `nan` axes. Plies on an orientation whose axes the converter cannot form
  (OFFSET TO NODES, unresolved nodes) were turned from the global axes without a word; they now
  name it unturned, with a warning and reduced physics. The commented-out orientation itself is
  now warned as reduced physics where a card that names it stops ccx (a note before).
* **`*FREQUENCY` at the base state's temperatures** — Abaqus evaluates a frequency step's
  materials at the base temperatures; ccx 2.23's plain `*FREQUENCY` uses the initial ones
  (probed: a column whose E halves when heated kept its cold frequencies). After linear steps
  that only heat the model, the converter now writes `*STEP, PERTURBATION`, which is exact
  there. Where the base state also holds a preload, a prescribed displacement or thermal
  expansion, no ccx form is exact: warned and flagged as reduced physics. `PERTURBATION` is
  no longer kept for temperatures of temperature-independent materials, or for `*FIELD`.
  Before a modal or steady-state dynamics step, which refuses perturbation eigenmodes, the
  deck's own `PERTURBATION` is dropped (warned, reduced physics): ccx stopped there.
* **`*FREQUENCY` with contact** — ccx 2.23's plain `*FREQUENCY` leaves contact pairs out
  altogether, even surfaces that touch at the start (probed: a column resting against a fixed
  plate kept its free frequencies); Abaqus keeps the base state's contact status. As the first
  step, or after linear steps that leave the model unstressed, the converter now writes
  `*STEP, PERTURBATION`, which is exact there; after a preload it warns (reduced physics). After
  linear steps, a deck's `PERTURBATION`, which adds the preload's stress stiffness Abaqus leaves
  out, is now dropped for hyperelastic materials, gaps, nonlinear springs and `*MODEL CHANGE`
  (ccx's plain step keeps their base state; probed), user materials, and damage or concrete,
  which ccx does not have.
* **Eigenmodes read per `*FREQUENCY` step** — `STORAGE=YES`, and dropping `PERTURBATION`
  before a modal or steady-state dynamics or complex frequency step, now apply only to the
  frequency step that step reads (the last one before it); the others keep their prestress.
* **Rotational BCs on new midside nodes with a `*TRANSFORM`** — the midside node the
  converter adds to an upgraded beam (B31 under `SECTION=CIRC`, `PIPE`, `BOX`) or composite
  shell edge (S4 → S8R) takes its end nodes' BCs. Its rotations stayed in local components
  where the end nodes' took the global form, which ccx got wrong (21-37 % off). The midside
  node is now converted as its end nodes are.
* **New midside nodes on curved edges under a cylindrical or spherical `*TRANSFORM`** — the
  midside node took the average of its end nodes' local BC values, but its local axes differ
  from theirs (4-8 % off at the node). The prescribed vectors are now averaged in global
  components and written in the node's own axes. Where the ends hold only some local DOFs
  and their free directions reach the node's, no exact form exists: warned, reduced physics.
* **Rotational BCs on `*TRANSFORM` nodes in ramped steps** — where Abaqus ramps a displacement
  BC without AMPLITUDE and ccx would step it (implicit `*DYNAMIC`, `*VISCO`, transient coupled
  steps, `*STEP, AMPLITUDE=STEP`), a rotational BC on a transformed knot or kinematic reference
  node was left out, for a velocity BC's reason. It is now written in global components under
  ccx's step ramp. In an explicit step, such a BC on rotations at rest takes the zero value
  Abaqus/Explicit gives it, so one holding all three is kept instead of left out.
* **Shell `OFFSET` compared as a number** — `OFFSET=0.` beside a section without OFFSET (or
  `SPOS` beside `0.5`) counted as another section, so the converter predicted a ccx knot that
  ccx does not make. A rotational BC on such a node with a `*TRANSFORM` was then written in
  global components, which ccx read in the local axes: the plate turned the other way.
* **`*INCLUDE` inserts the file's text** — as in Abaqus, an included file now continues the
  input where its `*INCLUDE` stands; each file was parsed on its own. So a file of data lines
  (`*NODE` / `*INCLUDE, INPUT=nodes.inp`) no longer loses them all, a `*PARAMETER` from an
  included file now holds in the including file (the raw `<name>` was written), and a file
  included twice (two parts sharing a mesh file) is no longer skipped as an include cycle.
  A relative `INPUT=` name resolves against the job directory first, then the including
  file's. A `<name>` no `*PARAMETER` defines is warned, and data lines before the first
  keyword get one warning, not one each.
* **Two output intervals in one step** — time-based output controls of one step that share no
  spacing (`*OUTPUT, FIELD, TIME INTERVAL=0.3` beside `TIME INTERVAL=0.2`, `NUMBER INTERVAL=20`
  beside `TIME INTERVAL=0.03`, `TIME POINTS` beside an interval) stopped the converter with a
  TypeError. They now get one `*TIME POINTS` list of all their times, to 12 digits. A
  `TIME POINTS=` that names no `*TIME POINTS` card is warned.
* **Malformed input reported instead of crashing the converter** — a `*RIGID BODY` `PIN NSET`
  / `TIE NSET` with no value (dropped; a card left with no set is commented out); a rigid
  master surface with an element of no `*RIGID BODY` (its `*TIE` is left to ccx); an element on
  an undefined node (warned; a traction or beam line load on it is commented out); a
  `*PARAMETER` value beyond the float range (`10**5000`; `9**9**9` ran for minutes); `*BOUNDARY`
  DOFs above 30 (left out; a range in the millions stalled the converter).
* **BCs and moments after a linear perturbation step** — Abaqus drops a perturbation step's
  BCs and loads after it, and the converter gives ccx the base state again, but six planners
  still read them as carried on. An `*EQUATION` on DOFs that only a `*FREQUENCY` step held was
  dropped as redundant, so its tie was gone in the next general step (now kept). A JOIN
  connector off a beam node whose rotations only such
  a step held lost that rotation. On a `*TRANSFORM` node written in global components, the
  step's rotation hold or moment came back in the next general step, and a `*BUCKLE` step's
  load included the earlier moments (buckling factor 0.9 % off). A zero BC in a later
  `*DYNAMIC` step could be stepped instead of ramped, and the transient coupled step's
  released-BC warning compared the wrong BCs.
* **Coupling `ORIENTATION=`** — Abaqus couples the DOFs in the orientation's axes. In a
  `*DYNAMIC` deck the coupling's equations tied the global DOFs instead (40 % off with some
  translations coupled), a `*KINEMATIC COUPLING` card lost the parameter, and a part-level
  coupling named the part's orientation, so ccx stopped ("nonexistent orientation"). The
  equations now tie the local DOFs (a non-rectangular orientation with some translations
  coupled is commented out, with a warning), the card keeps `ORIENTATION=`, and each instance
  names its own copy.
* **Kinematic couplings in `*DYNAMIC` decks** — a coupling on an undefined node stopped the
  converter (KeyError); undefined members are now left out with a warning, and an undefined
  reference node is left to ccx, which stops on it. A `*KINEMATIC COUPLING` line whose DOFs do
  not read was dropped without a word; the card is now commented out, as in static decks, and
  no longer counts as a constraint (a static deck took its members' own BCs off). A connector
  on the members of a coupling that is commented out is now written; it was refused as if the
  coupling held them.
* **Preloads in `*FREQUENCY` steps** — Abaqus includes a preload's stress stiffness in a
  frequency step only when the base state has NLGEOM; ccx 2.23 includes the base state only
  with `*STEP, PERTURBATION`, whatever the NLGEOM. A `*FREQUENCY` step after an NLGEOM general
  step now gets `PERTURBATION` (a column under gravity: 20.74 Hz, before 25.02 as if unloaded),
  and after general steps without NLGEOM loses it (25.02 Hz, before 20.74), unless contact,
  temperatures or base-state-dependent material need it there (warned as reduced physics).
  Where a modal or steady-state dynamics step reads the modes, which ccx refuses from a
  perturbation step, the prestress is left out (warned). Initial stresses before a first
  `*FREQUENCY` step drop its `PERTURBATION` (Abaqus leaves them out there); before a first
  `*BUCKLE` step, where ccx leaves them out and Abaqus does not, they are warned as reduced
  physics.
* **`*EL FILE` output that stopped or crashed ccx 2.23** — in a model with U1 beams, ccx stops
  writing `ENER` or `SDV` to the .frd ("only coded for fields with 6 entries"), even in a
  linear static step, so `*OUTPUT, FIELD, VARIABLE=ALL` never ran there. In a model with state
  variables (`*DEPVAR`, a plastic or creeping material), `SDV` segfaults ccx in a linear
  `*STATIC` or a `*STEADY STATE DYNAMICS` step, and in a `*FREQUENCY` or `*BUCKLE` step that
  ccx carried the request into from an earlier step. These labels are now dropped there, with
  a note (a warning for U1's `ENER`); `*EL PRINT` still writes them. A U1 model no longer gets
  `ENER` in its first step: it is linear, and ccx takes energy requests from any step there.
* **A step that solved nothing is no solve** — ccx 2.23 can run a step that sets up no system
  of equations to "Job finished" and exit 0, every free DOF left at its initial value (a
  `*DYNAMIC` step whose kinematic couplings chain no MPCs, which the converter avoids). The
  solve judge, `classify_ccx_run` (shared by `--run`, `validate_with_ccx.py` and the corpus
  tests), called that run solved. It now needs each step to show the structure of its matrix
  or its number of equations, and calls a run where one does not **unsolved**: `--run` names
  the step and exits 1. No corpus deck changes status.
* **Parameter names without blanks** — Abaqus ignores blanks in parameter names, but the
  converter read most multi-word names only as spelled with them. So `*TIE,
  POSITIONTOLERANCE=` was dropped and ccx tied nothing (displacements of about 1e12),
  `*COUPLING, REFNODE=<set>` went out unresolved and ccx stopped, `*ELCOPY, ELEMENTSHIFT=,
  SHIFTNODES=` copied nothing, an assembly left a part's `TIENSET=` / `PINNSET=` unrenamed,
  `*TIE, NOROTATION` lost its reduced-physics warning and `*HYPERELASTIC, NEOHOOKE` got a
  `POLYNOMIAL` in front. Such names now read as their blank spelling everywhere.
* **Body forces after `*DLOAD, OP=NEW`** — ccx 2.23's `*DLOAD, OP=NEW` removes the earlier
  pressures and `GRAV` / `CENTRIF` loads but keeps `BX`, `BY` and `BZ`, which Abaqus removes. So
  they stayed on after a deck's own `OP=NEW`, after a linear perturbation step and in a
  `*MODAL DYNAMIC` step (a bar's tip after a step 2 under gravity: 4.5e-3 for -9e-3). The
  converter now writes zero lines for them after every `OP=NEW` ccx acts on, leaving out the
  elements the step loads itself (ccx stops on two amplitudes for one element).
* **`*BUCKLE` loaded by prescribed displacements** — ccx 2.23 does not solve a `*STEP,
  PERTURBATION` `*BUCKLE` step for prescribed displacements: only the prescribed nodes move,
  by every nonzero BC value in force, so the buckling factors were wrong (a column pushed down
  at its top: 2.389 for 40.87). Such a step now drops `PERTURBATION` when no general step
  precedes it (ccx's plain `*BUCKLE` solves the displacement); nonzero BCs held on from earlier
  steps, which are no load in an Abaqus perturbation step, are given again at 0 there; a step
  loaded by its own prescribed displacement after a general step is warned as reduced physics.
* **U1 beams beside a deformation-plasticity solid** — ccx 2.23 runs a model with a
  `*DEFORMATION PLASTICITY` material under NLGEOM, where its U1 beam stops ("no second order").
  Such a deck no longer gets U1 beams; its beam sections are handled as where U1 cannot run.
* **Notes on ccx 2.23 crashes and thermal expansion, made exact** — a card ccx rejects (step
  data outside a step, a section naming an undefined material) segfaults it only as the deck's
  last card with a data line; DOFs 4–6 and 8 on plane nodes crash only builds without the fix
  of CalculiX PR #200; a damage deletion stops SPOOLES once nodes are left without elements and
  crashes any solver on the last element.
  The NLGEOM expansion warnings no longer call linear steps right in ccx itself: they are right
  as converted, with the `*ELASTIC` rewrite, which `validate_with_ccx.py
  thermal_expansion_elastic_forms` now checks for every `*ELASTIC` form, turned and not.
* **`*DSLOAD` and `*DLOAD, OP=NEW` in one step** — ccx 2.23 has one `OP=NEW` flag for both
  cards and acts on it on a step's first one only, and the converter writes `*DSLOAD` as
  `*DLOAD`. So a step with a `*DSLOAD`, then a `*DLOAD, OP=NEW` (or the other way round), which
  is valid Abaqus, kept the earlier steps' loads that Abaqus removes (a block's gravity from
  step 1 stayed on in step 2). A bare `*DLOAD, OP=NEW` now opens such a step.
* **Implicit dynamics after a first step** — ccx 2.23 computes element energies from the first
  step that needs them on: every implicit `*DYNAMIC` and transient coupled
  temperature-displacement step, or an `ENER`, `ELSE`, `ELKE` or `CELS` request. In a nonlinear
  calculation it stops when that is not the first step ("energy output requests, if any, must
  be specified in the first step"), so a static, frequency or other first step followed by such
  a step never ran. The first step now requests `ENER` on its `*EL FILE` (on a card of its own
  where it has none), kept out of the steps after it: a cube preloaded in a static step and
  then let go in an implicit `*DYNAMIC` step swings from its static deflection as u0 cos ωt
  (3.4e-4 of u0 apart).
* **Rigid constraints in linear dynamic steps** — in a `*DYNAMIC` step ccx 2.23 turns the RIGID
  MPCs of `*RIGID BODY` and kinematic couplings with the finite rotation even without NLGEOM,
  where Abaqus linearizes them (a cantilever under a tip moment 9 % stiffer at 0.1 rad). In a
  deck with a `*DYNAMIC` step and no NLGEOM every `*RIGID BODY`, `*MPC BEAM` body and kinematic
  coupling, on solid, knotted shell/beam or 2-D nodes, is now written as the linear `*EQUATION`s
  u = u_ref + θ × d, one card per constraint (on a member with a `*TRANSFORM` along its local
  axes: 2.5e-6 off the linear answer, where the `*RIGID BODY` was 7 % off; knot beams only where
  rotations are tied). A transformed reference node keeps the `*RIGID BODY`, warned as reduced
  physics, as does a deck whose linear `*DYNAMIC` step comes before an NLGEOM step.
* **BCs on the nodes of those linear rigid constraints** — ccx solves with such a BC kept (it
  had a false "ccx stops" warning). A kinematic coupling's or `*MPC BEAM`'s is now dropped, as
  Abaqus does: it eliminates that DOF. A `*RIGID BODY`'s that cannot be moved to the reference
  node is warned as reduced physics. The notes no longer describe a `*RIGID BODY` that isn't
  written.
* **`*BOUNDARY, OP=NEW` as ccx reads it** — ccx 2.23 acts on `OP=NEW` on a step's first
  `*BOUNDARY` only; the converter's step walkers (load audit, results digest, velocity BCs,
  constraint and connector checks) took it on any card. An `OP=NEW` on a later card only,
  which Abaqus does not allow, is dropped and warned.
* **Loads in `*MODAL DYNAMIC` steps** — a modal dynamic step applies only its own loads, as
  Abaqus does in a linear perturbation step. ccx 2.23 applied the earlier steps' `*CLOAD` and
  `*DLOAD` (pressures, gravity, centrifugal loads) there too (a statically preloaded cube: 0.013
  off a response of 0.016). The step now opens with `*CLOAD` / `*DLOAD, OP=NEW` where earlier
  steps gave such loads, and its loads converted to nodal forces are written in full. A modal
  dynamic step that ccx starts from a deformed or moving model, which Abaqus does not carry
  into it, is flagged: after a loaded general step (whose loads then stay on, so a static
  deflection stays in its results as an offset) or a moving modal dynamic step without
  `CONTINUE=YES`.
* **Loads in static perturbation steps** — a `*STEP, PERTURBATION` `*STATIC` step after other
  perturbation steps now gets the base state's loads, BCs and temperatures again, plus its own,
  as in Abaqus. ccx 2.23 also applied the loads and BCs of those earlier steps (`*MODAL DYNAMIC`,
  `*BUCKLE`, `*FREQUENCY`, steady-state dynamics, static perturbation): a cube after a modal
  dynamic step was 0.024 off a response of 0.027. Two static perturbation steps in a row are
  therefore no longer flagged as reduced physics.
* **`*BUCKLE` steps that ccx 2.23 aborted or stopped on** — ccx 2.23 aborts (SIGABRT, the `.dat`
  sometimes empty) at the end of a step that holds no body load once an earlier step held one:
  a `*BUCKLE` step after a gravity or centrifugal preload, or any step after a `*STEP,
  PERTURBATION` `*BUCKLE` under its own weight. Such a step now gets a zero `GRAV` line, which
  loads nothing (a column's factor under a gravity preload: the same as with the preload as
  nodal forces). A plain `*STEP` + `*BUCKLE` after a general step gets `PERTURBATION`: Abaqus
  always buckles about the preloaded base state, ccx without it buckled the unloaded structure
  (the column: 10.81 for 6.11). `*TEMPERATURE` in a `*BUCKLE` step, which ccx refuses
  ("temperature loading is not allowed in a linear buckling step") and Abaqus scales with the
  factor, is commented out as reduced physics.
* **`*BUCKLE` factors nearest 1** — ccx 2.23 shift-inverts its buckling solve about 1, so it
  returns the factors nearest 1, not the lowest: those are the lowest only while the load is
  below the lowest buckling load (probed: a column at twice its buckling load gave 4.42,
  11.9, ..., not 0.5). Every `*BUCKLE` step now notes it, and the `--run` digest warns when a
  factor is below 1 or all lie within 5 % of 1 (also the mark of a free rigid-body mode). `--approximate` drops `PERTURBATION` on a last
  `*BUCKLE` step that a prescribed displacement loads after a preload: ccx then solves for the
  displacement, without the preload (warned before, and still without the option).

## 1.3.0 (October 2026)

Material directions as Abaqus defines them on shells, membranes and continuum shells (composite
plies, stack directions and spherical systems included); ccx's own membranes and quadratic beams
written so that ccx 2.23 solves them right; initial stresses and deformation plasticity on
oriented sections; general steps after perturbation steps; and the fixes and cleanups of a
whole-file code review. Corpus on ccx 2.23: 232 decks gated, 189 solving their own physics.

* **General steps after linear perturbation steps** — a step that follows a `*FREQUENCY`,
  `*BUCKLE`, modal or steady-state dynamics or `*STEP, PERTURBATION` step starts from the last
  general step's state, as in Abaqus. ccx 2.23 carried the perturbation step's loads and BC
  changes on, zeroed prescribed BC values after `*FREQUENCY` and dropped earlier loads and
  temperatures after `*BUCKLE` (cubes' next static step: 0.49 off), and forgot NLGEOM. Those
  loads, BCs and temperatures are now given again at the step's start, without the loads it
  gives itself, on a constant amplitude `ABQ2CCX_HOLD` (`*BOUNDARY, OP=NEW` where the
  perturbation step held a free DOF), and NLGEOM is written again. A `*DYNAMIC` step after
  `*BUCKLE` or `*MODAL DYNAMIC`, which ccx starts from that step's displacements, is flagged.
  A `*BUCKLE` step's loads converted to nodal forces are written in full, as ccx drops the
  earlier ones there (one repeating the static step's traction buckled under no load).
* **Deformation plasticity in small-strain steps** — ccx 2.23 runs `*DEFORMATION PLASTICITY`
  under NLGEOM, in the logarithmic strain and the Cauchy stress, where Abaqus takes the small
  strain without NLGEOM: such steps are now flagged as reduced physics (a bar in tension strains
  0.39 % more at σ0, 12 % at 2σ0). An explicit `NLGEOM=NO`, with which ccx reads the small
  strain as a Green-Lagrange one (32 % at 2σ0), is dropped, so both spellings run the same
  law, and a material of the law that nothing uses is commented out (ccx ran the whole model
  under NLGEOM for it).
* **Initial conditions on continuum shells** — `*INITIAL CONDITIONS, TYPE=STRESS / PLASTIC
  STRAIN` on `SC8R` / `SC6R` are read as Abaqus' components for them, 11, 22, 12 (the third was
  taken as S33), in the shell's material directions, which apply also without an orientation (3
  the stack direction; a composite ply's turned by its angle), and turned into the global axes
  ccx 2.23 reads on its `C3D8I` / `C3D6` (a free plate off the x-y plane relaxed 55 % off
  before, `[0/90/0]` plies up to 13×). A split element's label reaches all its ply solids, as
  its element sets did. Left out as reduced physics: a `*SHELL GENERAL SECTION`'s values, which
  are section forces, rebar records, which ccx stopped on, and section point records, which it
  read with the point number as a stress.
* **Code-review fixes** — a planar `B21`/`T2D2` model with a `*COUPLING`, `*TIE` or tied
  `*CONTACT PAIR` no longer stops the converter; a `TYPE=VELOCITY` card a rigid constraint
  implies whole is left out (it came back, and ccx stopped); amplitude points are written to
  12 digits (6 merged times 1e-4 apart at t = 100); a `SYMMETRIC` layup counts its mirrored
  plies in rigid ties, ccx's knot test and the explicit increment (a tie left to ccx: 3.3×
  too soft); `*FRICTION` reads `3.D-1`; `--approximate`'s Poisson clamp keeps blank fields; a
  moment on DOF `+6` of a transformed beam node is DOF 6; `*RIGID BODY, REFNODE=` keeps a plane
  body's holds; a part's `*DISTRIBUTING COUPLING` and `*PRE-TENSION SECTION` are copied per
  instance (ccx stopped on the part's names), also from inside an `*INSTANCE`, where another
  card the flattener cannot place is now warned; circular-section beam knots no longer depend
  on the order of a step's `OP=NEW` cards; an `*ORIENTATION, DEFINITION=NODES` with an
  undefined node no longer takes the next nodes as its points.
* **More code-review fixes** — blank-free spellings of every keyword the converter knows by name
  (`*ROTARYINERTIA`, `*SECTIONCONTROLS`, `*ENERGYPRINT`, ...) reach their handlers; a
  mesh-generation record with a non-numeric field (an undefined `<parameter>`) is skipped with a
  warning instead of failing the conversion, and `*NCOPY, MULTIPLE` copies in linear time;
  `*STEP, NLGEO` is read as `NLGEOM`; `*ELASTIC, TYPE=LAMINA` collapses `DEPENDENCIES` rows like
  the other types and reads a blank field as 0; a tied pair's `NO THICKNESS` holds on a rigid
  master too; a connector or rotary inertia whose orientation has no fixed axes (a
  distribution's) is refused instead of taking the global axes; a blank `*KINEMATIC COUPLING`
  line no longer stops explicit decks. Now reported: unreadable `*PLASTIC` dependency rows,
  `*PARAMETER` expressions that cannot be evaluated, a prescribed value only ccx loses after a
  frequency step's `OP=NEW`, and constraints on rotations of transformed nodes that are
  commented out (reduced physics; `SCALE STRESS=1.00` no longer is). Converted decks mark all
  the converter's comments `** abq2ccx:`.
* **Kinematic couplings in dynamic steps** — ccx 2.23 solves no `*DYNAMIC` step (implicit or
  explicit) of a model whose `*COUPLING` + `*KINEMATIC` chain no MPCs: it sets up no equations,
  and every free DOF kept its initial value, with no message. In a deck with a `*DYNAMIC` step
  a coupling of solid or free nodes is now the linear `*EQUATION`s Abaqus solves without NLGEOM,
  or a `*RIGID BODY` under NLGEOM; under NLGEOM one of only some translations is commented out
  (`--approximate`: the linear equations). `davidmorinntnu_example_vuhard_v1` / `_v2` had run
  with their specimens' lateral DOFs frozen; their DOF-2 couplings are now commented out, which
  leaves the specimens without load, so the corpus no longer gates them (232 `expect_solve`).
* **Pre-tension nodes named by a set** — `*PRE-TENSION SECTION, NODE=` (and a truss or beam
  cut's `ELEMENT=`) naming a set of one node (element), as Abaqus allows, is written with its
  number: ccx 2.23 reads only a number there and stopped on the set name. Instance-qualified
  names at the assembly level resolve too; a set of several members or none is warned and left
  for ccx to stop on, as Abaqus would.
* **Initial stresses and deformation plasticity on oriented sections** — `*INITIAL CONDITIONS,
  TYPE=STRESS / PLASTIC STRAIN` are turned out of the orientation's axes, in which Abaqus gives
  them, into the global ones ccx 2.23 reads them in — at each of ccx's integration points on a
  cylindrical or spherical system (a free cube on a turned system relaxed 158 % off before).
  Records ccx misread get its form too: a plane-stress element's S12 (read as szz) and a
  plastic strain's engineering shear (ccx reads tensor components). The sections and plies of a
  `*DEFORMATION PLASTICITY` material are written without their orientation: the law is
  isotropic, but ccx's results depended on the axes (CalculiX issue #160: a `C3D20R` bar 84 %
  off, a hang on zero axes).
* **Orientations isotropic sections read** — a spherical `*ORIENTATION` and a cylindrical one's
  rotation line, which ccx 2.23 lacks, are no longer reduced physics where every section that
  reads them is isotropic or gets Abaqus' directions per element: ccx's results do not depend on
  the axes there (probed). A spherical one is then written as the global axes: on its
  rectangular stand-in, without axes for a sphere centred at the origin, ccx printed NaN element
  stresses, and hung with `*DEFORMATION PLASTICITY`.
* **Shell and membrane pressure on the reference surface** — Abaqus applies it to the reference
  surface, ccx 2.23 to one face of the solid it expands the element into: on a shell the
  bottom face for every label, whose area is off by O(t/R) (a sphere's force 10 % low at
  t/R 0.1), leaving a mean stress −p/2 through the thickness (an `M3D4` sphere's displacement 5 % high).
  Each such pressure is now split between the two faces (0.5 − o and 0.5 + o for `OFFSET`
  o): the force matches Abaqus to O((t/R)²) — 0.25 % at t/R 0.1 on a sphere, exact on a
  cylinder — also under NLGEOM.
* **Membrane ties and couplings** — a `*TIE` or tied `*CONTACT PAIR` slave surface and a
  kinematic coupling's surface on ccx's own membranes (`M3D3`, `M3D4`, `M3D4R`) now take the
  membrane nodes, as Abaqus does: ccx tied an `SNEG` face not at all and an `SPOS` face
  5.9 % too stiff (a skin on a block), and coupled such faces 1.2 % off or crashed, as it did
  on shell faces, which couplings now also take by their nodes. Such a tie gets Abaqus'
  position tolerance written out, ccx's own default being some 20 times smaller (quadratic
  membranes' ties without a tolerance stayed open), and a `*TIE` with several lines becomes
  one per line (ccx read only the first). `*MEMBRANE SECTION, DENSITY=`, a mass per area,
  goes into a copy of the material (frequencies were 5.4 times too high in a test);
  `POISSON`, which ccx ignores, is warned about where it changes the `NLGEOM` thickness.
* **Quadratic membranes** — ccx 2.23 leaves the mid-thickness node of a quadratic membrane's
  corners free in each element it expands (`M3D8R` singular in any mesh of two or more
  elements, `M3D6` several times too soft, `M3D8` too soft in thick elements). `M3D6`,
  `M3D8` and `M3D8R` are now written as the solids ccx would make, on nodes held at the
  membrane nodes by `*EQUATION`; `M3D9` / `M3D9R`, which ccx does not have, the same
  without their centre node (reduced physics). Strips in tension now give the exact answer,
  a pressurised sphere thin-wall theory within 0.85 %.
* **Quadratic beams** — every 3-node beam (Abaqus' `B22`, `B32`, `PIPE22`, `PIPE32`, and the
  2-node beams that circular, pipe and box sections need upgraded) runs as ccx's `B32R`,
  integrated at 2 points along the beam as Abaqus integrates its quadratic beams, instead of
  `B32` (3 points), which locks on coarse meshes: NAFEMS NL6 on its own 8 elements now gives
  Abaqus' answer (was 10 % off), FV2's frequencies come within 2.7 % of it (were 22 % off).
  A note covers `B32R`'s 50 `*EL PRINT` rows per `RECT`/`CIRC` element (the `--run` digest
  reads the 8 real ones) and its convergence on coarse members in 3-D `NLGEOM` steps.
  Published answers: 20 of 26 match Abaqus, 6 differ for a reason traced to ccx.
* **Shell and membrane material directions** — oriented `*SHELL SECTION`, `*SHELL GENERAL
  SECTION` and `*MEMBRANE SECTION` sections (composites and `*DISTRIBUTION`s included) get
  Abaqus' material directions per element group wherever ccx 2.23 places them otherwise: ccx
  projects the orientation's axis 1 onto a shell (axis 3 where axis 1 is the normal), uses a
  membrane's 3-D axes unprojected, and takes a cylindrical system once per element. A
  pressurised orthotropic cylinder with a cylindrical orientation came out 14 times too soft;
  it now matches thin-wall theory to 0.35 %.
* **Default rotation axis** — an `*ORIENTATION` without a rotation line turns about its axis 1
  on shells and membranes, as Abaqus documents, so material direction 1 follows axis 2 (it
  followed the axis closest to the normal); warned where axis 1 lies in the shell.
* **Continuum-shell material axes** — plain shell sections on continuum shells (`SC8R`,
  `SC6R`) get Abaqus' material axes (the stack direction as axis 3, the orientation projected
  onto the mid-surface), where ccx 2.23 would use the orientation's axes unprojected: an
  `SC8R` hoop-wound cylinder came out 14 times too soft and now matches thin-wall theory to
  0.10 %.
* **Stack direction** — `STACK DIRECTION=ORIENTATION` stacks continuum shells along the
  orientation's rotation axis (axis 1 without a rotation line: radial for a cylindrical or
  spherical system), as Abaqus does; it stacked along axis 3. `STACK DIR` is read as `STACK
  DIRECTION`.
* **Spherical orientations** — shell, membrane and continuum-shell sections (plies included) on
  a `SYSTEM=SPHERICAL` `*ORIENTATION` get Abaqus' spherical material directions per element
  (1 radial, 2 along the parallels, 3 along the meridians); ccx 2.23 has no spherical system
  and read the rectangular card the converter writes instead (no axes at all for a sphere
  centred at the origin). Where only such sections read the card, it is no longer reduced
  physics. A pressurised orthotropic sphere now matches membrane theory to 0.35–1.2 %. A
  cylindrical or spherical system turning within an element is no longer reported for
  elements Abaqus integrates at their centre alone (`S3`, `S4R`, `M3D3`, `M3D4R` ...), as ccx
  takes the orientation there too.
* **CalculiX on Windows** — CI now runs `validate_with_ccx.py` and `--run` with conda-forge's
  Windows ccx 2.23 as well. That ccx does not start outside its activated environment, so
  `--run` and `validate_with_ccx.py` give a conda environment's ccx the folders `conda
  activate` puts on `PATH`; and a ccx that Windows cannot start is reported as such ("exit
  code 0xC0000135 (a DLL that ccx needs is missing)", not 3221225781).
* **Node-defined orientations in instanced parts** — a part's `*ORIENTATION, DEFINITION=NODES`
  now names each instance's own nodes (every copy named the first instance's, or other nodes
  behind an assembly-level reference point); without node c a moved instance gets the part's
  axes turned with it.

## 1.2.1 (October 2026)

* **The output file as the second argument** — `abq2ccx deck.inp out.inp` converts into
  `out.inp` (and `out.log`) when `out.inp` is new or abq2ccx wrote it, so a rerun overwrites
  it; two existing Abaqus decks still convert as a batch, so this form never overwrites a deck
  abq2ccx did not write. `-o` works as before.

## 1.2.0 (October 2026) — CalculiX 2.23

FreeCAD 1.1.4 moved to ccx 2.23, which is stricter than 2.22 and gets some valid input wrong
without an error. A full audit and the work that followed:

* **Solve judge** — one judge (`classify_ccx_run`) for `--run`, `validate_with_ccx.py` and
  the corpus: a clean exit, no crash message, a real analysis step, and finite results
  (ccx ends a diverged solution with "Job finished"). Mesh-only decks are a separate
  `parse_only` class (issue #3).
* **Load audit** — a step the Abaqus deck loads must still be loaded after conversion;
  decks that load nothing are flagged `source_unloaded` and kept out of the headline.
* **Reduced physics** — whatever a conversion drops or replaces of the Abaqus model (a
  material behaviour, an element formulation, a section control, an interaction, a load, the
  geometry) is named in a closing "Reduced physics" warning (`Converter.reduced_physics`);
  such decks are flagged `reduced_physics` and kept out of the headline. Each "verify" hedge
  was settled with a ccx probe: `CPS4I`/`CPE4I` now run exactly as `C3D8I` slabs (they locked
  as `CPS4`), a shell pressure on the `SPOS` side pushes the right way, `*NODE, SYSTEM=C/S`
  coordinates and `*NODE` normals are converted, steady-state `IMAGINARY` loads become ccx's
  `LOAD CASE=2`, and exact cases (`S3R`, a bare `*KINEMATIC`, duplicated `*BUCKLE` load cases,
  turned instances) are notes. `--approximate` reframings count as reduced physics too.
* **Loads** — surface tractions, beam line loads and surface-element loads as consistent
  nodal forces, in the local axes of `*TRANSFORM`ed nodes; user-subroutine loads and BCs
  commented out, naming the ccx subroutine; velocity and acceleration BCs integrated into
  displacement BCs, with Abaqus' default amplitudes; blank `*DLOAD` and `*DSLOAD` fields
  kept in place as zeros (dropped, they moved the fields after them: `GRAV` pulled along the
  wrong axis, a `CENTRIF` axis came out wrong or of length zero).
* **Default amplitudes** — displacement BCs without an amplitude follow Abaqus where its
  default departs from ccx's: ramped from the previous value where ccx would step them
  (implicit dynamics, `*VISCO`, transient coupled steps), held where they are in explicit
  steps; `*STEP, AMPLITUDE` dropped on explicit steps.
* **Coupled temperature–displacement** — transient steps run without inertia, as in
  Abaqus/Standard (ccx 2.23 solves them as dynamic steps): masses divided by 10³⁰, specific
  heats and GRAV/CENTRIF magnitudes multiplied by it, which leaves heat capacity and body
  forces as they were; load jumps and BCs released at the start of such a step, which ccx's
  HHT scheme overshoots, are warned.
* **Beams** — circular, pipe and box sections upgraded to the quadratic beams ccx 2.23 runs;
  planar beams and trusses held in their plane; knot beams for rotational BCs on
  circular-section nodes and across `*BOUNDARY, OP=NEW`; a capped explicit increment for
  circular-section beams.
* **Constraints** — knot beams for rigid couplings on shell and beam nodes; `*MPC` converted
  line by line; `*EQUATION` overconstraints settled exactly; BCs on rigid-constraint members
  resolved as Abaqus does; connector elements without a behaviour as their constraints,
  also on transformed nodes; `*TRANSFORM` cases ccx gets wrong handled or warned.
* **One `*MPC` card per ccx MPC** — `PLANE` and `STRAIGHT` lines, and the `*MPC BEAM` of each
  `LINK` node pair under NLGEOM, each get a card of their own, as ccx reads one MPC per card:
  two `LINK` pairs in one card stopped ccx ("increase nk_"), and a second `PLANE` or
  `STRAIGHT` line's nodes were silently put on the first line's plane or line.
* **`*MPC` on transformed nodes** — `PIN`, `TIE` and `LINK` written in the local DOFs ccx reads
  on nodes with a `*TRANSFORM` (they constrain the global motion in Abaqus): a node's local
  terms only where no two share a global DOF, else through an untransformed twin node, as
  ccx 2.23 mis-assembles an equation that holds a DOF twice (this also fixes the connector
  `LINK` to a transformed node).
* **Rotations of `*TRANSFORM`ed nodes** — rotational BCs, moments and `*EQUATION` terms on
  DOFs 4–6 written as ccx reads them: a transformed kinematic reference node's coupling as
  a `*RIGID BODY` with a `ROT NODE` in its axes, knot beams and global components on beam
  nodes, equation terms moved to rigid bodies' `ROT NODE`s; what has no exact form
  commented out and warned.
* **Rigid tools** — rigid elements (`R3D3`, `R3D4`, `R2D2`, `RB2D2`, `RAX2`, `RB3D2`) as
  force-free solid skins of their rigid body, so contact against them works; analytical
  rigid surfaces meshed into skins (curved ones with `--approximate`); ties to rigid
  surfaces as body members; `ROTARYI` on rigid bodies as point masses; explicit increments
  capped where ccx leaves plane or axisymmetric contact with a rigid surface out of its
  estimate.
* **Materials and orientations** — per-element `*DISTRIBUTION` orientations; the elastic
  forms ccx 2.23 needs beside orthotropic and anisotropic expansion; halved ANISO expansion
  shear coefficients; zero-shear ANISO written as ORTHO; default initial temperatures.
* **Composite shells** — composite `S3`/`S4`/`S4R` shells run as `S6`/`S8R` with shared
  midside nodes (with the linear shells and beams joined to them by an edge); composite
  continuum shells (`SC8R`, `SC6R`) as one `C3D8I`/`C3D6` per ply, with their sets, faces,
  loads and BCs carried to the plies (`--max-ply-elements`); ply directions as Abaqus defines
  them on any shell plane, and every ply naming an orientation (ccx 2.23 gives a ply without
  one the previous ply's). Validated against classical lamination theory and Pagano's 3-D
  solution.
* **Output** — requests fitted to ccx's `.frd`/`.dat` model, one output control per step,
  explicit output intervals from ccx's stable increment, Abaqus' preselected field and
  contact output.
* **`--run` results digest** — after a clean run, a line or two per step to set beside the
  Abaqus results (largest |U| and von Mises stress and their node, the sum of RF at each
  `*BOUNDARY`, eigenfrequencies or buckling factors, the time reached), also under `results`
  in `--json`; the ccx version printed and checked against 2.22–2.23; an assembly's instance
  map (label offsets, renamed sets and surfaces) in the report and `--json`, which the
  digest uses to name nodes and sets `Instance.label`.
* **Crash guards** — step data outside a step, undefined materials, rotational DOFs on plane
  nodes and other inputs that crash ccx 2.23 are commented, warned or dropped.
* **First ccx errors of non-solving decks** — `*DAMAGE INITIATION` in the form ccx 2.23
  reads (Johnson-Cook kept as an output-only criterion, other criteria commented);
  Poisson's ratio 0 on E-only `*ELASTIC` lines; unused cohesive `TYPE=TRACTION`
  elasticity commented; BCs on DOFs a node does not have (truss rotations, DOFs 7
  and 9) dropped, and DOF 8, which ccx 2.23 reads as the rotation about x, where the
  converted model has no pore, fluid or acoustic pressure (warned where a pore-pressure
  element or a `*FLUID CAVITY` lost it); `OFFSET=SPOS`/`SNEG` as numbers; the
  source-deck faults among the rest named in the corpus notes.
* **Packaging, CI and Windows** — `pipx install git+https://github.com/sandervdbroek/abq2ccx`
  installs an `abq2ccx` command (`pyproject.toml`; copying the file still works), and
  publishing a GitHub release uploads it to PyPI (`release.yml`). GitHub
  Actions run the unit tests and the reference check on Linux, macOS and Windows (Python 3.9
  and the newest) and `validate_with_ccx.py` on FreeCAD 1.1.4's ccx build. Python 3.9 is the
  real minimum: the converter already called `math.gcd` with more than two arguments (the
  docs said 3.7). On Windows, `--run` and `validate_with_ccx.py` find ccx in FreeCAD,
  PrePoMax and bConverged installs, and ccx's output, the reports and the generated docs no
  longer depend on the code page; the solve judge also reads msvcrt's NaN spellings
  (`1.#QNAN`, `-1.#IND`) in the `.frd`.
* **User materials** — a `*USER MATERIAL` whose name would make ccx run one of its own
  routines (`USER…` and `@…` are empty in a stock ccx, `ABAQUS…` a linear-elastic example,
  `JOHNSONCOOK…` and ten more ccx's own laws) is renamed `ABQ2CCX_<name>`, so ccx stops on
  it; `--abaqus-umat` writes user materials for ccx's Abaqus-UMAT interface (`ABAQUS<name>`,
  `ABAQUSNL<name>` under NLGEOM) to run in a ccx built with the deck's UMAT, with a note per
  argument ccx supplies differently. The temperature line ccx reads after a multiple of 8
  constants is added; thermal user materials (ccx's empty `umatht`) and VUMATs are warned.
  Checked in a ccx 2.23 built with a J2 UMAT, which also showed that ccx's `ABAQUSNL`
  interface breaks incremental UMATs (the user guide has the fix).

* **Beam sections the expanded beams cannot carry** — `*BEAM GENERAL SECTION` and `SECTION=I`
  run as ccx 2.23's 2-node beam `U1` where the whole deck allows it (probed: an exact
  Euler–Bernoulli beam once its shear area is large, a wrong shear term, torsion G (I11 + I22),
  wrong nodal forces, linear static and modal steps only, no element ccx expands beside it):
  principal axes, n1 projected per element, a material copy for G J, the I (and T) properties
  of Abaqus' own general-section form, line loads and gravity as nodal forces with consistent
  end moments; in space where G J cannot be had or the shear centre is off the centroid, only with
  `--approximate`, which otherwise keeps the I → `RECT` route. Three planar I-beam decks solve
  (Euler–Bernoulli for Timoshenko beams: reduced physics). The `HEX`, `TRAPEZOID` and
  `ARBITRARY` profiles follow, with Abaqus' formulas (Verification Guide), and a general
  section with a `RECT`, `CIRC`, `PIPE` or `BOX` profile becomes ccx's own beam section with a
  material from E and G (NAFEMS NL6 runs, and its Benchmarks deck is gated with its answer).
* **Published answers** — 30 NAFEMS benchmark decks of the Abaqus 2017 documentation joined
  the corpus, and 26 decks are checked against their published answer (`reference`,
  `test_corpus_references`): 19 give Abaqus' result for the same mesh, 7 differ for reasons
  traced to ccx. They found converter faults, fixed: `*NFILL` sets hold their bounding
  nodes; each equation of an `*EQUATION` card resolves its sets; `DC2D*` / `DCAX*` run as
  ccx's plane and axisymmetric elements; `*NMAP` maps coordinates and normals; `PERIODIC`,
  `MODULATED` and `DECAY` amplitudes are sampled; a transient `*HEAT TRANSFER` without
  `DELTMX` takes Abaqus' fixed increments, and transient thermal steps start from 0 without
  initial temperatures; a zero extra rotation of a cylindrical `*ORIENTATION` is no reduced
  physics.

Corpus: 189 decks solve their own problem; 33 more solve with reduced physics, 14 load
nothing (3 both) and one drifts to a solution that is not the deck's; 221 mesh-only decks are
accepted, 597 need what ccx cannot run; 26 give their published answer (7 with a documented
ccx difference).

## 1.1.0 (July 2026)

* Census-driven fixes over the corpus; usability overhaul of the CLI (batch, `--check`,
  `--json`, `--strict`, `--run`, `--version`) and the module API (`convert_file`,
  `convert_text`).
* `--approximate` mode: opt-in physics reframings with `[APPROX]` warnings.
* Coupling kit, amplitude handling (`SMOOTH STEP` sampling, `EQUALLY SPACED`), name limits,
  `LAMINA` elasticity; assembly reference-node collision fixed (issue #2).

## Initial release (June 2026)

* First release: mesh-generation expansion, assembly flattening, keyword classification
  against the full CalculiX keyword set, element substitutions, the conversion report.
* Cohesive, gasket and pore-pressure elements approximated (warned); ccx 2.23 and Abaqus
  2024–2025 keywords recognised (issue #1).
