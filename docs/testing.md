# Testing

| Layer | Command | Needs | Checks |
| --- | --- | --- | --- |
| Unit tests | `python tests/test_convert.py` (or `pytest tests/`, which also converts the corpus decks where they are) | nothing | exact conversion behaviour on small inline decks and the bundled examples |
| End-to-end | `python validate_with_ccx.py` | CalculiX | the converted examples solve and match independent references |
| Random loads | `python tests/check_load_ramps.py` | CalculiX | random load histories against a hand model, in every increment |
| Corpus | `python corpus/fetch.py`, then `python tests/test_corpus.py` | network once; CalculiX for the solve test | 1052 real decks convert cleanly, keep their loads and solve; 30 benchmark decks are checked against their published answers |
| UMAT tier | `python corpus/fetch.py --umat`, then `ABQ2CCX_CCX_SRC=<ccx 2.23 src> python tests/test_corpus.py` | the user guide's `--abaqus-umat` build environment | 13 user-material decks solve in a ccx built with their own UMAT and match a twin or a published curve |

Each layer skips cleanly when its prerequisite is missing, so the unit tests always run
offline. Before handing over a change, run all three and check that
`python docs/generate_reference.py` leaves `git diff` empty (the reference docs, the list
of checks below and the README's number of checks are generated: edit the generator, not
those parts of the `.md`; `--check` writes nothing and fails on a difference). The corpus
tests take about 20 minutes, most of it ccx solving the gated decks, which needs up to about
7 GB for one deck; run ccx under a file-size cap (`ulimit -f 4194304`) so that a runaway job
cannot fill the disk. Under pytest the tests that run ccx on corpus decks run only when asked
to, with `ABQ2CCX_CORPUS_SOLVE=1` (`0` or unset: they are skipped; any other value is an
error of these tests; nothing else reads the variable):

```bash
ABQ2CCX_CORPUS_SOLVE=1 python -m pytest tests/test_corpus.py -q -rs
```

**CI.** GitHub Actions ([`ci.yml`](../.github/workflows/ci.yml)) run on every pull request
and every push to `main` (a newer push to a pull request cancels its older run): the unit tests
(as a script and under pytest), the corpus tests that need no corpus (under pytest), the
generated-reference check and a `pip install .` on Ubuntu, macOS
and Windows with Python 3.9 (the oldest supported) and the newest; and `validate_with_ccx.py`
and an `abq2ccx --run` on Ubuntu and on Windows (there on Python 3.13, whose `open()` still
defaults to the code page) with conda-forge's `calculix` 2.23 build 2 (`calculix-2.23-pl5321h484372f_2`;
on Windows built by MinGW GCC against the UCRT), so CI solves with the ccx the checks were
written on (Ubuntu packages 2.21; later conda-forge builds of 2.23 add fixes made after its
release). Two more legs run the same with conda-forge's `calculix` 2.24 build 0; they may fail
without failing the workflow. That build is not upstream's 2.24 source as it is: the feedstock patches
face-to-face `TABULAR` contact (upstream's gives no contact force), rotational DOFs on plane-
element nodes and many malformed inputs (an `*ERROR` and exit 201 instead of a crash). Run the
suite on it locally the same way, `CCX=<env>/bin/ccx python3 validate_with_ccx.py` (macOS arm64,
29 Nov 2026: every check passes). Its Linux and Windows legs SKIP `transform_knot_dynamic`: ccx
reads amplitude numbers it never set for a knot's SPCs at a `*DYNAMIC` step after another step
(upstream's `knotmpc.f`, 2.23 and 2.24 alike), which there crashes every time, on macOS at
random. A macOS (arm64) leg runs 2.23 too and may fail like the 2.24 ones. Every leg keeps
its `validate.log` as an artifact. The two 2.23 runs agree
to every printed digit except how NaN is spelled (`-NAN` on Linux, `-NAN(IND)` on Windows)
and the sixth digit of one buckling factor. ARPACK converges it only to `*BUCKLE`'s default
accuracy of 1 %, so each platform's BLAS lands on its own value: 223458 on Linux, 223460 on
Windows, 223459 on macOS. A job builds the sdist and the wheel (build tools pinned,
setuptools the oldest `pyproject.toml` allows), checks their metadata with `twine`, installs the
wheel into a fresh environment and runs the tests from the unpacked sdist
([`tools/check_dist.py`](../tools/check_dist.py); `MANIFEST.in` puts what they read into it), and
a release does the same before it uploads. The actions are pinned by commit
([Dependabot](../.github/dependabot.yml) proposes newer ones) and each leg's conda environment
is cached under a key that holds its calculix spec with the build number, so a rebuilt package
is used only once the pin in `ci.yml` is raised. The corpus stays local: it downloads 1052
decks and needs about 20 minutes. pyflakes lints every Python file (on Ubuntu), and `validate_with_ccx.py` fails
on a SKIP that is not on its `EXPECTED_SKIPS` list (its last line is the SKIP total): a SKIP can
hide a regression.

## 1. Unit tests — `tests/test_convert.py`

Each test converts a small inline deck (`convert_str(text)`) or a bundled example and
asserts the exact output; the test names say what they check, and the run lists them.
They cover:

* **Input syntax** — keyword-line continuations, `*PARAMETER` arithmetic (a safe AST
  evaluator, not `eval`), `INPUT=` files, abbreviations, Fortran `D` exponents, blank-less
  keywords, blank data fields kept in place.
* **Mesh generation and assemblies** — `*NGEN`/`*NFILL`/`*NCOPY`/`*ELGEN`/`*ELCOPY`
  (curves, bias, reflection), `*NMAP`, instance transforms (translation before rotation),
  instance-qualified references, part-level sections and constraints copied per instance,
  set-name limits.
* **Elements and sections** — substitutions (the suite enforces that each keeps the node
  count) and which of them are exact, `CPS4I`/`CPE4I` as `C3D8I` slabs and when they fall
  back, beam upgrades for circular, pipe and box sections, the planar constraint, surface
  elements, composite and continuum shells, `*SECTION CONTROLS`, rigid elements and analytical
  rigid surfaces (skins, normals, facets), rotary inertia.
* **Materials** — elastic types (an E-only line, cohesive traction elasticity), the
  expansion rewrites, plasticity forms, `*DAMAGE INITIATION` (the Johnson-Cook form ccx
  reads, other criteria commented), field dependencies, creep, `*DEPVAR`.
* **Constraints** — `*MPC`, couplings and rigid bodies, knot beams, overconstraint
  settling, connectors, `*TRANSFORM`s, ties to rigid surfaces.
* **Loads, BCs and steps** — consistent nodal forces, the load audit, surface-element
  loads, shell and membrane pressure on `SPOS`/`SNEG` sides, velocity and acceleration BCs,
  the default amplitude of displacement BCs, BCs on DOFs a node does not have, `OP=NEW`, `*BUCKLE` load cases, temperatures, the masses of
  transient coupled steps, explicit defaults, Riks, analytic amplitudes, transient heat-transfer
  increments.
* **Reduced physics** — the record of what a conversion drops or replaces
  (`Converter.reduced_physics`), and what does not count (exact substitutions, output
  requests, numerical controls); `*NODE, SYSTEM=` coordinates and `*NODE` normals.
* **Output** — the `.frd`/`.dat` mapping, output frequencies, preselected field and contact
  output, ccx's label lists, `ENER` from the first step, `*EL FILE` labels ccx cannot write.
* **`--run`** — the `.frd`/`.dat` readers and the results digest on a cut-down job in ccx's
  formats (`tests/fixtures/digest`), the ccx version check, an assembly's instance map
  (offsets, renamed sets, the capped listing) and `--json`.

Every bundled example is also converted and checked for referential consistency: no
dangling set, surface, material, orientation or amplitude reference. One test feeds every
keyword of the converter's tables through a small deck (no exception; a dropped card is named
in a warning), with the cards whose messages are wrong listed in it.

A test that needs what a conversion planned reads `conv.summary()`, a copy as plain data
(knot beams, rotation nodes, the forms of transformed rotations, twin and midside nodes, beam
section axes, free reference nodes, node normals, the orientations with known axes, the nodes
trusses and connectors are led to, the distributing couplings, the ties written as equations,
mass scaling, the nodes and elements added, the reduced physics), not the converter's private attributes, so that the
converter can be restructured under the tests. Some tests still read private attributes (most
`_model_span`, `_u1`, `_conn_plan`, `_kin_dyn`, `_kin_hold_bc`, `_beam_n1`, `_dist_targets`): to
move one over, add a field to `ConversionSummary` in `abq2ccx.py` (a copy of plain types, filled
in `Converter.summary`) and read that.

## 2. End-to-end — `validate_with_ccx.py`

Converts the examples, runs them in CalculiX (found as `--run` finds it: `$CCX`, `PATH`, the
install folders of programs that ship ccx, Homebrew/MacPorts) and compares the results with
references that do not come from the converter. It prints one `PASS`/`FAIL` line per check.
Each check reads something ccx must solve for (a free node's motion, a reaction, a stress, an
eigenvalue), and a run counts as solved only if the solve judge (below) finds each step
setting up its system: ccx 2.23 ends a step that sets up none with "Job finished". ccx runs
as `--run` runs it (`run_ccx_job`), its output streamed to `job.ccx.log` in its run folder
and held in memory only in part (ccx 2.23 can print without end), and is stopped after
600 s or 100 MB of output.

Each check is a function `check_<name>(ccx, env, tmp, shared)` registered with
`@check(name, description, needs=(), group=None, bug=())`, run in the order registered; it
returns its failure count. `tmp` is a folder of its own; `shared` holds `shared_helpers()`
(`review_run`, `same`, ...) for that folder and the results earlier checks left in it. A check
that raises is printed with its traceback, counts as one failure, and the run goes on.
`--list` prints the names; `--only NAME[,NAME...]` (names, groups or globs, e.g. `'t14*'`)
runs those checks and the ones they `need` (`review1` is a group of checks). `--jobs N` runs
them in N processes, those that need one another in one, and still prints them in order;
`--times` adds each one's seconds.

`--bugs` runs only the checks that measure a defect of ccx (`CCX_BUGS`; `bug=` names them)
and ends with a table saying for each whether the ccx that runs still has it; it exits 0
whatever the checks find, and 1 where a check it runs crashes (it raises, or its worker
process ends), which it names: its defects are then not measured in full. A check records what it measures with `bug_seen(defect, present)`.
Most workarounds have no such measurement: their checks show the converted deck only.

The run opens with ccx's path and version, and a warning when the version is not one of
`abq2ccx.CCX_VERSIONS`. Every check converts for the ccx that runs (`TARGET`, as `--run`
converts: `abq2ccx.ccx_target_for` of its version) unless it names a version. A check that expects another result of a newer ccx asks
`ccx_since(ccx, env, "2.24")` (a build whose version cannot be read, `Version DEVELOPMENT`,
counts as the newest). ccx gets one thread, whatever the shell sets, unless a check sets
`OMP_NUM_THREADS`; eigenvalues and buckling factors of two decks are compared to 1e-6
(`eigen_apart`).

| Example | Check | Reference | Agreement |
| --- | --- | --- | --- |
| `nle10_thickplate` | NAFEMS LE10 σyy at point D | published −5.38 MPa | −5.650 MPa, 5 % (element and mesh) |
| `nle10_surface_elements` | the same pressure on an `SFM3D8` skin (`*DSLOAD P` on `SPOS`, element `P`, `TRVEC`) | the face-pressure result | 7 digits |
| `beam_circ_cantilever`, `beam_pipe_box_cantilever` | tip deflection of `CIRC`, `PIPE` and `BOX` cantilevers | P L³ / 3 E I | ≤ 1.0 % |
| `beam_u1_general`, `beam_u1_ibeam`, `beam_u1_unsymmetric_i`, `beam_u1_hex`, `beam_u1_portal` | `U1` beams: a general section with I12 ≠ 0 (tip forces along y and z, a torque, frequencies), an I-section in space (`--approximate`; against the `RECT` it would otherwise get: weak axis 68× too flexible), the unsymmetric I and hexagonal-tube cantilevers of Abaqus' Verification Guide, a planar I-section portal frame under gravity, a line load and a lateral load | unsymmetric bending theory, T L / G J, Euler–Bernoulli frequencies; Abaqus' reference values (0.8931, 1.786e-2; 0.3489, 6.978e-3); the direct-stiffness frame | 1e-6 statics (the frame 2e-7); frequencies ≤ 0.5 % (rotary inertia) |
| `beam_general_rect`, `beam_general_rect_nl6` | `*BEAM GENERAL SECTION, SECTION=RECT` as ccx's rectangular beam: a cantilever in space; NAFEMS NL6 (NLGEOM, past buckling) on 32 `B22` | P L³ / 3 E I; NL6's published answers | 0.05 %; ≤ 2.4 % |
| `beam_circ_rotation_bcs` | a held twist at pinned supports; a prescribed tip rotation | beam theory | ≤ 0.3 % |
| `beam_circ_explicit` | a circular-section beam in `*DYNAMIC, EXPLICIT`; without the converter's increment cap it diverges | beam theory; the solve judge | 0.7 %; judged nonfinite, the NaN found in the `.dat` and in the `.frd` |
| `planar_pinned_beam`, `planar_pinned_circ_beam` | first two frequencies and the buckling load of planar `B21` beams | beam theory, Euler | ≤ 0.8 % |
| `planar_b22_two_elements` | two `B22` (→ `B32R`) between pins: mid-span deflection, first frequency, buckling load | Abaqus' deflection on this mesh (exact), beam theory, Euler | 0.15 %; ≤ 1.3 % |
| `beam_line_load_cantilever` | `*DLOAD PY`, `P2`, `PZ`: applied resultant and tip deflection | q L, q L⁴ / 8 E I | ≤ 1.2 % |
| `beam_output_requests` | output at `B32` nodes in the `.frd` (at `*TIME POINTS`) and the `.dat` | beam theory | ≤ 1.3 % |
| `coupling_shell_plate` | a rigid coupling on `S8R` nodes (knot beams) | the same plate in `C3D20R` under `*RIGID BODY` | 1e-5 of \|u\| |
| `coupling_bc_bars` | BCs on coupled nodes taken off (also NLGEOM) | the same constraints as BCs and `*EQUATION`s | round-off |
| `rigid_ref_member_contact` | rigid cubes pushed onto blocks through contact, the `REF NODE` one of the cube's nodes (`PIN NSET`, `ELSET`) or free; NLGEOM and linear | the supports' total | exact (before: about 1e-15 at a cube node) |
| `rigid_body_bc_bars` | BCs on `*RIGID BODY` nodes moved to the reference node (also NLGEOM) | the BCs written on the reference node | round-off |
| `equation_overconstraint` | an `*EQUATION` on a BC'd DOF, a duplicate, a loop of ties | ccx rejects the deck as written | solves, ties held |
| `mpc_beam_lever` | `*MPC BEAM` lever, linear and NLGEOM | statics; a 10⁴× stiffer beam lever | 0.04 %; ≤ 4e-5 |
| `mpc_pin_tie_joints` | `PIN` hinge and `TIE` joint between beam spans | beam theory | 0.33 % |
| `mpc_link` | `LINK`, linearised and NLGEOM (also two `LINK` lines in one card) | statics; constant length | exact; 1e-7 |
| connector variants of the three `*MPC` examples | `JOIN`, `WELD`, `BEAM`, `LINK` connectors | the `*MPC` versions | exact |
| `connector_hinge_beams` | a `HINGE` releases in-plane bending and transmits out-of-plane | beam theory | 0.33 % |
| `connector_hinge_bodies` | a hinge between two rigid bodies, oblique axis, offset joint | exact solution | 6e-8 |
| `connector_ground_hinge` | a body hinged to ground turned 138° under NLGEOM | rigid rotation about the axis | 6e-6 |
| `connector_transform_plate`, `connector_transform_join`, and the hinge examples with a `*TRANSFORM` | connectors on transformed nodes, also between two transformed faces (twin nodes) and NLGEOM | the same models without the transform | exact |
| `mpc_transform` | `*MPC` `PIN`, `TIE` across faces with different transforms (twin nodes), a face pinned to a transformed reference point, a `LINK` to a transformed node; orthotropic, uneven mesh; also NLGEOM | the same model without the transforms | exact |
| `equation_tie` | a deck's own `*EQUATION`s with terms written twice, or in the local axes of a transformed face (twin nodes); orthotropic, uneven mesh; also NLGEOM | the same equations in global components, each term once | exact (before: 78-130 %, no convergence under NLGEOM) |
| `op_new_respecify`, `op_new_remove` | clamps across a later step's `*BOUNDARY, OP=NEW` | expected deflections | ≤ 0.7 % |
| `distribution_solid_plate`, `distribution_shell_plate` | per-element `*DISTRIBUTION` orientations | their `*_explicit` twins (one orientation per element) | ≤ 3e-11 |
| `thermal_expansion_cubes` | isotropic `*Elastic` beside ORTHO / ANISO `*Expansion` (with shear terms) | α ΔT; analytic stress | ≤ 1e-6 |
| `thermal_expansion_elastic_forms` | isotropic, orthotropic, engineering-constants and anisotropic `*Elastic` beside an ANISO `*Expansion`, turned and not; also NLGEOM | α ΔT; clamped stress −C α ΔT | ≤ 1e-5; 1e-2 NLGEOM |
| `thermal_no_initial_temperature` | `*Temperature` without initial temperatures | α T, α T L | ≤ 5e-6 |
| `cook_membrane_traction` | `*DSLOAD TRVEC` on `CPS8` edges | published 23.96 | 0.12 % |
| `cylinder_traction_cax` | radial `TRVEC` on a thick `CAX8` cylinder | Lamé | 0.02 % |
| `follower_traction_turning` | an NLGEOM `TRVEC` into the far face of a `C3D8` cube / `CPE4` square turned 90° by its held face | the reaction turns with the body, p A (cos, sin) | 1e-3 |
| `traction_transformed_face`, Cook's membrane with a `*TRANSFORM` | tractions on transformed nodes | the same models without the transform | round-off |
| `dload_blank_fields` | `GRAV` and `CENTRIF` lines with blank fields (also without an element set): a clamped column, a spinning quarter disc | statics (the base carries the weight along z); the plane-stress rotating disc | round-off; ≤ 0.34 % |
| `rotary_disc_*`, `rotary_axi_disc_cax8r`, `rotary_members` | `*DLOAD CENT` (as `CENTRIF` or, without a density and on `CPS8R` / `CAX8R`, nodal forces) and `ROTA` (nodal forces) on a held `C3D20` / `CPS8` / `CPS8R` / `S8R` annulus and a free `CAX8R` disc, radial `B32` beams with a tip mass and a `T3D2` truss | the plane-stress rotating disc (the `CAX8R` disc also its `CENTRIF` twin); the hoop displacement under rotary acceleration; beam theory | ≤ 5e-4 (S8R without a density: 4e-3) |
| `transform_spherical_rigid` | a spherical `*TRANSFORM`; a transformed rigid-body reference point | the model in global components | exact |
| `transform_rotations` | rotational BCs and moments on a transformed kinematic reference point and beam tip, linear and NLGEOM | the model in global components (an untransformed `ROT NODE` held by an `*EQUATION`, a knot beam) | 2e-8 of \|u\| (before: 130 %) |
| `velocity_bc_column` | `TYPE=VELOCITY` with a `SMOOTH STEP`, kept into a second step | the integral of the velocity | 5e-5 of the travel |
| `velocity_bc_bar` | a bar driven by a velocity (explicit) and an acceleration (implicit) | wave theory | ≈ 1 % on average |
| `default_amplitude_bars` | a displacement BC and a `*CLOAD` without an amplitude, in implicit `*DYNAMIC`, `*VISCO`, a transient coupled and an explicit step | Abaqus' defaults: the BC ramped (explicit: held where it is), the load applied at once | the ramp to 7e-18 (ccx alone: 0.02 off); 1.98 × static overshoot; the hold exact |
| `coupled_quasistatic_bars` | transient coupled steps without inertia: two bars under ramped gravity (one with point masses), then one heated at its top, the other loaded at once | statics, with the temperatures the run prints; the same model in `*HEAT TRANSFER` steps; ccx's HHT overshoot of a jump, α / (1 + α) | 6e-9 at every increment (with the masses as given: 6e-3, 30 % of the expansion); temperatures equal; 5.26 %, −0.28 %, 0.015 % |
| `preselect_output_bar`, `preselect_contact_blocks` | Abaqus/CAE's `PRESELECT` requests: U, RF, S, contact pressure | statics | ≤ 0.005 % |
| `explicit_default_output_bar` | an explicit step with no output request: 20 intervals | wave theory | exact before the wave arrives |
| `cps4i_slab_bending` (also as `CPE4I`) | `CPS4I`/`CPE4I` as `C3D8I` slabs under an end couple: tip deflection, σ_xx, σ_zz | beam theory (exact for Abaqus' four-mode element on rectangles) | 4e-8 (a plain `CPS4`: 39 % of the deflection) |
| `shell_pressure_sides` | pressure on an `S8R` plate's `SPOS` side, its `SNEG` side, and element-based `P` | Navier, with the sign Abaqus gives each | 1.0 % |
| `kinematic_all_dofs` | a bare `*KINEMATIC` (all DOFs) on a solid face under a force and two moments | the face under `*RIGID BODY` | exact |
| `assembly_rotated_instances` (also `_nodes`, `_nodes_no_c`) | a turned instance with an oriented orthotropic material (the part's orientation by coordinates, or by nodes with and without node c), instance-qualified loads, a surface pressure | the same model written flat by hand | exact (coordinates and displacements; by nodes before: 9 % of \|u\|) |
| `pretension_node_set` (also `_part`, `_assembly`), `pretension_element_set` (generated) | a `C3D8` bolt whose `*PRE-TENSION SECTION` names its node by a one-node set (also two instances, one turned, of a part with the card, or with assembly-level cards naming `I1.PT` and an assembly set); a `B31` bolt naming its cut element and node by sets | F L / E A; the card with `ELEMENT=1, NODE=99` and F L / E A | 1e-6; exact (ccx stopped on the set names) |
| `pretension_cut_beam` (also `_truss`, `_u1`, `_truss_node`; generated) | a `B31`, `T3D2` or `*BEAM GENERAL SECTION` bolt beside a clamped member, cut by `*PRE-TENSION SECTION, ELEMENT=`, loaded, then held (`FIXED`) while the joint is pulled; also cut at a node only a truss shares | F/k_b + F/k_m, then k_b P/(k_b + k_m) more in the bolt | 1e-6 (ccx's own cut: closure 33 % low, or ccx stopped) |
| `pretension_cut_bending` (generated) | a `B31` cantilever cut by a pre-tension section, the adjustment held, the tip loaded across, out of plane and in torsion | the uncut beam | 1e-6 (ccx's own cut: no moment across) |
| `coupling_ref_node_forms` (generated) | a coupling's `REF NODE=` at the assembly level: an instance set, an instance node, an assembly set, CAE's reference point, `REFNODE=`, a legacy `*KINEMATIC COUPLING`, a distributing coupling | the model written flat | 1e-9 |
| `damage_johnson_cook_cubes` | a Johnson-Cook `*DAMAGE INITIATION`: ccx's indicator `DUCT` (from `JCCRT`) in uniaxial tension; the run with the card against the run without | PEEQ / (d1 + d2 e^(−d3/3)); identical results | 5e-7; exact |
| `rigid_punch_block`, `rigid_punch_cylinder`, and generated plane and axisymmetric twins | a rigid flat punch of `R3D4`, `R2D2` or `RAX2` elements, or the same face as a `CYLINDER` / `SEGMENTS` analytical surface | ccx's penalty law A d / (L/E′ + 1/K); the punch given its motion node by node (the block top must move) | 2e-7; ≤ 1e-14 |
| the same punches turned under NLGEOM (0.05 rad; plane 0.03 rad) | rigid skins and analytical surfaces | the punch given the exact motion | ≤ 8e-7 of \|u\| |
| a block tied to a turning rigid plate (`R3D4`, `CYLINDER`) | a `*TIE` to a rigid surface, NLGEOM | its top given the exact motion | 1.8e-7 (ccx's own tie: 1.3e-2) |
| `rigid_body_inertia` | `MASS` + `ROTARYI` of an `R3D4` plate on springs | its translation and rotation frequencies | 1.9e-7 |
| a faceted analytical sphere (`--approximate`) | the indentation force on a block | Hertz | 2.3 % (finite block, penalty contact) |
| the plane punch in explicit dynamics | `R2D2` skins at the increment the converter caps (ccx leaves this contact out of its estimate) | the punch given its motion node by node at that increment | exact |
| a rigid `R2D2` segment and an `R3D4` facet on a spring | an element pressure `P` (on the `R2D2`: per unit depth) | p / k | exact |
| a stretched cube with a `*USER MATERIAL` | named `UserMat` and `JohnsonCook_Steel` (renamed); with `--abaqus-umat`, small strain and NLGEOM | ccx stops: "no user material subroutine"; ccx's example UMAT: E ε, E ln(1 + ε) | —; exact; 1e-7 |
| `umat_build_j2`, `umat_build_abaqusnl_axes`, `umat_build_dfgrd` (only with `CCX_UMAT`: a ccx built with `validate_with_ccx.TEST_UMAT` by the user guide's `--abaqus-umat` recipe; skipped otherwise, and for a ccx with another UMAT) | a `C3D8` cantilever bent past yield with the UMAT's J2 law, small strain and NLGEOM; a cube stretched 1 % and turned 90°; a neo-Hookean cube in simple shear 0.4, the UMAT's law built from DFGRD1 and from its stretch U | the same cantilever with `*ELASTIC` and `*PLASTIC`; the stretched stress turned with the cube, STRESS unturned in its turning axes, a copy turned by DROT 90° from it, COORDS undeformed; `*HYPERELASTIC, NEO HOOKE` | 1e-9 (found 0), 1e-3 (found 1.6e-4; without the U0 fix 0.72); 1e-4; from U 1e-6 (found 2e-18), from DFGRD1 37 % off |
| `planar_pinned_beam`, `beam_circ_cantilever`, `assembly_two_blocks` | the `--run` results digest: frequencies and buckling load, largest \|U\| (near the tip node of the expanded beam), the reaction at each support under its Abaqus name | the references above; statics (the applied load) | as above; 6 digits |
| `composite_plate_s4r` | a simply supported [0/90/0] plate as composite `S4R` (run as `S8R`), a/h = 100, sinusoidal load | classical lamination theory (Navier) | 0.15 % |
| `composite_plate_sc8r` | the same plate as `SC8R` (one `C3D8I` per ply), a/h = 100 and 10; numbered so that `STACK DIRECTION=1` is the thickness | Pagano's 3-D elasticity solution; `STACK DIRECTION=3` | 0.96 %, 2.3 %; exact |
| `composite_inplane_s4r`, `composite_inplane_sc8r` (and `SC6R` wedges) | a [30/-60/45]s laminate under three uniform strains, in the x-y and the x-z plane | classical lamination theory's A11 … A66 | ≤ 2e-5 (`S8R`), 1.5e-7 (plies) |
| `shell_axes_*` (generated) | an orthotropic ply on plain `S4R` shells and `M3D4`, `M3D8R` and `M3D6` membranes under three uniform strains, an orientation turned about its axis 1 (and a membrane without one) in the x-y, x-z and y-z planes, and the plate's axes without a rotation line (Abaqus: direction 1 = axis 2) | the ply's t Q̄ at Abaqus' direction | 3e-7 (ccx alone: 0.7–1.0 off) |
| `quad_membrane_*` (generated) | strips of `M3D8R`, `M3D8`, `M3D6` and `M3D9R` (thickness 0.1) in uniaxial tension, also under NLGEOM at a stretch of 1.2; a sphere octant of `M3D8R` and `M3D6` (t/R 0.01) under internal pressure | uniaxial stress (ν 0.3); the St. Venant-Kirchhoff bar; thin-wall theory | exact; 2e-16; 0.39 % (ccx alone: 6.5 % to 3e13 off, or no solution) |
| `sheet_pressure_*` (generated) | pressure on sphere octants of `S8R`, `S6`, `S4R`, `M3D4`, `M3D8R`, `M3D6` and a half cylinder of `S8R`, t/R 0.1: `*DLOAD P` (also on two sets in one card), `*DSLOAD` on `SNEG` / `SPOS`, `OFFSET=SPOS`, NLGEOM | the reaction: p × the reference surface's projected area (sphere: × 1 + (t/2R)², the split's residual); thin-wall theory | ≤ 0.02 % (linear elements 0.2 %); ≤ 0.3 % (ccx alone: 5–19 % off) |
| `cylinder_hoop` (generated) | a cylindrical orientation on an `S4` cylinder under internal pressure, also turned about its axis 3 | thin-wall theory, fibres along the hoop | 0.35 % (ccx alone: 14× too soft) |
| `distribution_panel_*` (generated) | a variable-angle-tow `S8R` strip whose `*DISTRIBUTION` b leaves the plate by 30°, in the x-y, x-z and y-z planes | the x-y strip with b in the plate | 7e-12 (ccx alone: 3.3e-2) |
| `sc_axes_*` (generated) | the ply as a plain `SC8R` / `SC6R` section, thickness free: the orientation turned about its axis 1 in the x-y, x-z and y-z planes (also as a `*DISTRIBUTION`), the plate axes without a rotation line, none in x-z and y-z; an anisotropic ply stacked downwards | the ply's t Q̄ at Abaqus' direction; the anisotropic ply's plane-stress stiffness in Abaqus' axes | 3e-7 (ccx alone: 4e-2–0.99 off) |
| `sc_cylinder_hoop` (generated) | a cylindrical orientation on an `SC8R` cylinder under internal pressure | thin-wall theory, fibres along the hoop | 0.10 % (ccx alone: 14× too soft) |
| `sc_cylinder_stack_*` (generated) | an `SC8R` cylinder numbered radially along the elements' direction 1, `STACK DIRECTION=ORIENTATION` with a cylindrical orientation without a rotation line, as `[0/90/0]` plies and as one layer, under an axial strain | the wall's membrane stiffness, plies stacked radially | 3e-6, 2e-5 (stacked along axis 3: 13×, 2.5× too soft) |
| `sphere_hoop_*` (generated) | a spherical orientation on a sphere (t/R 0.01) of plain `S4R` shells (also turned about its axis 3), plain `SC8R` continuum shells and `[0/90/0]` `SC8R` plies under internal pressure; `_iso`: isotropic `S4R` and `SC8R` (stacked along the orientation) with element stresses printed | membrane theory, fibres along the parallels, colatitudes 30–150° | 1.2 % (ccx loads the shells' inner face, 1 % short), 0.35 %, 0.34 % of the largest displacement (ccx alone: 113–210 %); `_iso` 0.53 % (main's rectangular card: NaN stresses) |
| `initial_stress_turned`, `initial_plastic_turned`, `initial_stress_cylindrical`, `initial_stress_plane_stress` (generated) | an initial stress and a plastic strain (engineering shear) in a turned rectangular orientation on a free `C3D8` cube; a uniform hoop stress in a cylindrical one on a plane-strain `C3D20R` quarter annulus; an initial S12 on a `CPS4` square | the cube's strains −C⁻¹RσRᵀ and Rε_pRᵀ; the closed-form radial displacement; −τ/G | round-off; 1.6e-6 (before: 158 %, 100 %, 130 % off; S12 lost) |
| `initial_stress_sc8r`, `_sc6r`, `_sc8r_oriented`, `initial_plastic_sc8r`, `initial_stress_sc8r_plies`, `_sc6r_plies_oriented` (generated) | a free `SC8R` / `SC6R` plate off the x-y plane with an initial S11, S22, S12 or PE11, PE22, PE12 in Abaqus' shell axes (global X projected, or a projected orientation); `[0/90/0]` plies with an initial S11, S22 = Q(e, e) in each ply's axes | the strains −C⁻¹RσRᵀ, Rε_pRᵀ; one uniform strain, −e in the plane | 2.4e-6 (before: 55 % to 13× off) |
| `deformation_plasticity_*` (generated) | a `*DEFORMATION PLASTICITY` bar of `C3D8` / `C3D20R` past yield on a turned, a cylindrical and a spherical orientation | the same bar without an orientation | identical (before: `C3D20R` 84 % off) |
| `deformation_plasticity_small_strain`, `_nlgeom_no` (generated) | a free `C3D8` cube of that steel pulled to 2σ0 in a small-strain step (`*Step`, `*Step, nlgeom=NO`) | ccx's law: Ramberg-Osgood in the logarithmic strain and the Cauchy stress (reduced physics: 12 % past Abaqus' small-strain law) | 2e-6 (`NLGEOM=NO` kept: 17 % off) |
| `planar_coupled_tip` (generated) | a `B21` cantilever loaded through a kinematic `*COUPLING` at its tip | the cantilever loaded at the tip | 1.1e-5 (the knot beam), in plane (the converter stopped) |
| `coupled_velocity_card` (generated) | a rigid face given its reference node's velocity by a second `TYPE=VELOCITY` card | v t | exact (ccx stopped: "dependent side of a MPC and a SPC") |
| `amplitude_close_times_*` (generated) | a cube pulled through an `EQUALLY SPACED` and a `SMOOTH STEP` amplitude rising from total time 100 to 100.0002 | the amplitude at four fixed increments | 1e-6 (6 digits: the full load at each) |
| `kinematic_dynamic_linear`, `_nlgeom`, `_some_dofs`, `_explicit` (generated) | a column's top face kinematically coupled (all or two translations) to a node that moves and turns over a slow `*DYNAMIC` step: linear, NLGEOM, explicit | ccx's own coupling in a slow `*STATIC` step (the static limit); the free middle nodes must move | 6e-5 to 3.5e-4, the dynamic effect (ccx's coupling: no equations, the middle nodes stayed at 0) |
| `kinematic_dynamic_orientation`, `_legacy_orientation`, `kinematic_static_legacy_orientation`, `_part_orientation` (generated) | the same column coupled in two local translations of a tilted `ORIENTATION`: dynamic (`*COUPLING`, `*KINEMATIC COUPLING`), static (`*KINEMATIC COUPLING`; a part instanced twice) | ccx's own oriented coupling in a slow `*STATIC` step | 6.8e-5, 6.8e-5, 0, 0 (global DOFs tied: 0.40; the part: ccx stopped) |
| `rigid_dynamic_solid`, `_mpc`, `_shell`, `_planar` (generated) | a `*RIGID BODY` (`*MPC BEAM` lines) on a column's top face or a clamped `S4` / `CPS4` strip's tip edge, driven by a node that moves and turns over a slow linear `*DYNAMIC` step | the linear rigid motion u_ref + θ × d prescribed in a `*STATIC` step; the free nodes must move | 2.5e-6, 2.5e-6, 2.4e-4 (ccx's own shells in a dynamic step), 0 (ccx's `*RIGID BODY`: 7e-2, 7e-2, 1.7e-2, 4.5e-2) |
| `rigid_nonlinear_plastic`, `_kinematic`, `_contact`, `_coupled`, `_shell`, `_planar` (generated) | the same members and drive over a static step without NLGEOM that ccx runs through its nonlinear solver: a column past yield (`*RIGID BODY`, kinematic coupling), beside a `*CONTACT PAIR`, heated in a coupled temperature-displacement step; the strips with a `*PLASTIC` not reached | the linear rigid motion prescribed in the same step and model (strips: a linear `*STATIC` step) | 0, 0, 0, 0, 2.4e-4, 0 (ccx's `*RIGID BODY`: 7e-2, 7e-2, 7e-2, 7e-2, 1.7e-2, 4.3e-2) |
| `energy_dynamic`, `_after_frequency`, `energy_coupled` (generated) | a one-DOF cube pulled in a static step (also after a `*FREQUENCY` step), then let go in an implicit `*DYNAMIC` step or heated in a transient coupled temperature-displacement step | u0 cos ωt and ω / 2π; u0 + α ΔT L | 3.4e-4 of u0, 2.7e-7; exact (ccx stopped: energies first needed after step 1) |
| `energy_history_static`, `_dynamic`, `energy_field_output` (generated) | the one-DOF cube with Abaqus' energy output: preselected history in a static step, `*ENERGY OUTPUT ALLIE, ALLKE` under a load applied at once in an implicit `*DYNAMIC` step, field `SENER, ELSE, EVOL` | k u0² / 2; k u² / 2 and m v² / 2 of u0 (1 − cos ωt); 5e-4, 1 | exact; 3.4e-4 of 5e-4; 4e-5 (the .frd's extrapolation) (dropped before) |
| `contact_output_cpress_cfn` (generated) | a rigid flat punch with `*CONTACT OUTPUT` CPRESS (field) and CFN1-3, CFNM (history) | the punch's reference-node force | exact (dropped before) |
| `el_file_u1_ener`, `el_file_depvar_sdv`, `el_file_carried_sdv`, `el_file_plastic_sdv` (generated) | a `U1` cantilever with `VARIABLE=ALL` (`ENER`); cubes with `S, SDV` requested: `*DEPVAR` in a linear static step, then (NLGEOM, or a plastic material) `*FREQUENCY` and `*STEADY STATE DYNAMICS` steps ccx carried `SDV` into | P L³ / 3 E I; 100 / E; the same decks without `SDV` | exact (ccx stopped / segfaulted) |
| `rigid_tie_symmetric_layup` (generated) | a `[0/90]s` `S4R` strip tied to a clamped rigid plate | the strip with its four plies listed | exact (half the thickness: 3.3× too soft) |
| `approximate_blank_nu` (generated) | `--approximate` beside an `*ELASTIC` row with a blank ν at the cube's temperature | uniaxial stress, ν 0 | exact (ν 0.475) |
| `assembly_bolts`, `_blank` (generated) | two instances, one turned, of a part with a `*PRE-TENSION SECTION` and a `*DISTRIBUTING COUPLING`; blank fields in the normal and the instance lines | F L / E A, F / E A | 1e-6 (ccx stopped on the part's names; blanks: 4× off) |
| `instance_blank_orientation`, `_distribution`, `_beam_n1` (generated) | an orthotropic cube, then a `B31` cantilever, in a moved and turned instance, blank fields in its lines, the material axes, a `*TRANSFORM` and n1 | uniaxial stress in material axis 2; F L³ / 3 E I; the decks written with zeros | 0, 2.5e-3; identical (before: axes unturned, off by 2.1 × max |u|; 4× the deflection) |
| `perturbation_restore_*` (generated) | cubes given a `*CLOAD`, a pressure, a prescribed displacement and a temperature, a `*FREQUENCY` (or `*STEP, PERTURBATION` + `*BUCKLE`) step changing them all (or, after a `*FREQUENCY` step, a `*MODAL DYNAMIC` one changing the loads), then a static step giving nothing | the first step's state; each cube's corner must move | exact (before: 0.49 off) |
| `modal_own_loads` (generated) | a cube loaded statically (a `*CLOAD`, a pressure, gravity, a traction), then `*FREQUENCY` and a `*MODAL DYNAMIC` step with loads of its own | the same deck without the static loads | exact (before: 0.013 off) |
| `modal_bc_value`, `frequency_bc_value` (generated) | a `*BOUNDARY` value in a `*MODAL DYNAMIC` step, or in the `*FREQUENCY` step before it (masses on springs, a bar of `C3D8`), also given in a static step before, and with a force; or `FIXED` in the `*FREQUENCY` step after a static step that moved the node | the closed form of the force alone, or the deck without the value | 1e-9 or exact (before: the support moved, the masses up to 8 times its motion) |
| `frequency_bc_value ..., a static step after it` (generated) | the bar pushed in a static step (linear; under `NLGEOM`, preloaded), the value again, or `FIXED`, in the `*FREQUENCY` step, then a static step without a card | the deck without the value in the `*FREQUENCY` step | frequencies and last step identical |
| `matrix_generate_free` / `_held` / `_massless` (generated) | a `C3D8` unit cube's `*MATRIX GENERATE`: free; with BCs in the step, an `*EQUATION` and a point mass; `STIFFNESS` alone without `*DENSITY` | the exact brick stiffness and consistent mass (over the free DOFs, the equation's dependent DOF eliminated) | 2e-14 |
| `buckle_gravity_preload` (generated) | a `C3D8` column under gravity in a static step, then a `*BUCKLE` step loaded at its top (`*STEP, PERTURBATION` and a plain `*STEP`) | the same gravity as nodal forces (exact on bricks) | exact (ccx aborted after the buckle step; the plain step ignored the preload) |
| `frequency_preload` (generated) | the `buckle_gravity_preload` column under gravity in a static step, then a `*FREQUENCY` step: with `NLGEOM` and a plain `*STEP`; without `NLGEOM` and `*STEP, PERTURBATION` | the same written with `PERTURBATION`; the unloaded column | exact (before: 25.02 Hz for 20.74, 20.74 for 25.02) |
| `buckle_self_weight_then_static` (generated) | the column buckling under its weight and a top load, then a static step pulling its top sideways | the buckle step alone; the static step alone | exact (ccx aborted after the static step) |
| `buckle_displacement` (generated) | a `C3D20R` column pushed down at its top in a `*STEP, PERTURBATION` `*BUCKLE` step; the same push as a static preload before a buckling step loaded at mid-height | the top tied and given the static reaction as a force; Euler | 2.4e-7; Euler 0.4 % (ccx 2.23 as written: 2.389 for 40.87, only the top moved) |
| `buckle_displacement_approximate` (generated) | `--approximate`: the column pushed down in a static step and again in a `*STEP, PERTURBATION` `*BUCKLE` step | the push without the preload | 1e-6 (with `PERTURBATION`: 2.389) |
| `buckle_factors_near_one` (generated) | the `buckle_gravity_preload` column at about 10 times its buckling load | the factors of its spectrum (from a run at a low load) nearest 1; the `--run` digest's warning | 1e-5 (ccx returns those, not the lowest) |
| `s4r_plate_static`, `_freq`, `_buckle` (generated) | a simply supported `S4R` plate, a/t 100, 20 × 20: pressure, frequency, a push at half the buckling load; flagged reduced physics, `--approximate` writes `S4` | Kirchhoff plate (Navier; π√(D/ρt)/a²; 4π²D/a²) | 3 % as `S4`: 0.8 %, 0.2 %, 0.8 % (as `S4R`: 0.046×, 4.6×, 43×) |
| `s4r_coarse_plate_static`, `_freq`, `_buckle` (generated) | the same plate on 4 × 4 elements, 25 thicknesses wide: `--approximate` writes `S8R` (`S4` locks there) | the same | 3 % as `S8R`: 1.7 %, 0.9 %, 1.8 % |
| `one_point_cps4r`, `_cpe4r`, `_m3d4r`, `_b31r` (generated) | one-point `C3D8R` expansions: a `CPS4R` cantilever 0.001 thick and a `CPE4R` one in mm (40 × 8, elements 12.5 times their brick's depth), a stretched `M3D4R` membrane under pressure (16 × 16, a/t 500), a `B31R` cantilever (10 elements, L/a 10); flagged, `--approximate` writes `CPS4` / `CPE4` / `M3D4` / `B31` | Timoshenko beam; the membrane's 0.07367 q a²/N | 4 %: 2.8 %, 3.0 %, 0.1 %, 0.4 % (as written: 0.46×, 0.49×, 0.008×, 2.8×) |
| `plastic_strip_cpe4`, `plastic_cylinder_cax4` (generated) | plastic `CPE4` / `CAX4`: a plane-strain strip of 4 × 4 elements bent to 20 times its first-yield rotation, a thick cylinder (b = 2a, 4 elements through the wall, ν 0.4999) at 0.9 times its limit pressure; flagged, `--approximate` writes `CPE8R` / `CAX8R` | the plastic moment; Hill's inner displacement | 1 %: 0.01 %, 0.006 % (as written: 1.63×, 0.044×) |
| `plastic_strip_c3d8`, `creep_cylinder_cax4`, `incompressible_cylinder_c3d8` (generated) | `C3D8` / `CAX4` where the material keeps its volume: the strip above as `C3D8` bricks; the thick cylinder as 4 `CAX4` under Norton creep; a quarter cylinder of 6 × 6 `C3D8` at ν 0.499; flagged, `--approximate` writes `C3D8I` / `CAX8R` | the plastic moment; the steady creep rate; Lamé's displacement | 1 % (1.5 % on `C3D8I` at ν 0.499): 0.01 %, 0.01 %, 0.57 % (as written: 1.64×, 0.003×, 0.58×) |
| `s3_roof` (generated) | the Scordelis-Lo roof on 16 × 16 squares per quarter, two `S3` each; flagged, `--approximate` writes `S6` | the published 3.6288 in | 1 %: 0.4 % (as written: 0.21×) |
| `plastic_shell_s6`, `plastic_shell_s4` (generated) | a plastic strip of `S6` / `S4` in 4-point bending pushed to 6 times its elastic deflection at the limit load; flagged, `--approximate` writes 2 equal layers (`S4` → `S8R`) | the limit load | 1 %: 0.2 %, 0.03 % (as written: 0.87×, 1.16×) |
| `distributing_axi_weights`, `free_surface_trimmed`, `elcopy_reflect_faces`, `steady_blank_period` (generated) | a distributing coupling on the free surface (no face label: trimmed) of a `CAX4` annulus and of a `C3D8` layer; a `C3D20R` cube and its `*ELCOPY, REFLECT` mirror pressed on `P3` / `P6`; a steady-state heat transfer step with a blank period | the uniform pressure (Abaqus' `xcouplingd_std_tarea_cax4` / `_c3d8`); the mirror image; the period written out | 2e-4 (ccx's axisymmetric sector), exact; exact; identical (before: 0.26, 0.28 off; ccx `*ERROR`, step time NaN) |
| `long_numbers` (generated) | a `C3D8` cube, its modulus and nodal forces written in 23 and 22 characters | 4F/E | 6 digits (ccx 2.23 as written: "*ERROR reading *CLOAD"; the modulus read as 1) |
| `t139_system`, `t139_controls`, `t139_model_change` (generated) | a `C3D8` bar given in a turned, shifted `*SYSTEM` frame (a node cylindrical); `*CONTROLS, ANALYSIS=DISCONTINUOUS` in an `NLGEOM` step; `*MODEL CHANGE, REMOVE` without `TYPE` in step 2 (two clamped `C3D8`) | the bar given globally; the step without the card; the first element alone | exact (before: the frame read as global; ccx's 'parameter not recognized'; ccx stopped) |
| `initial_gradient`, `op_new_gradient` (generated) | an `S8R` plate / `B32` cantilever with an initial temperature gradient and no step `*TEMPERATURE`; a plate heated with a gradient, then `*TEMPERATURE, OP=NEW` | the same without the gradient; the initial values written out | 1e-5 / 1e-9 of \|u\| (before: shrank 0.0325; stayed bent) |
| `offset_gradient_s8r`, `_s8` (generated) | an `OFFSET=0.5` plate heated with a gradient | its mid-surface twin | 1e-7 of \|u\| at the corners (before: 0.0167 for 0.01) |
| `offset_gradient_beam` (generated) | an `OFFSET=SPOS` `S8R` heated with a gradient, a `B32` on its edge | the beam's axis at the line's temperature: no stretch | 1e-6 (before: 6.7e-4) |
| `dragged_mass` `moving` (generated) | a unit mass dragged through a `DASHPOTA` by a BC whose ramp runs on through a second `*DYNAMIC` step | m x'' = c (v_b − x') | 1e-6, the printed digits (before: 0.195125 for 0.195) |
| `free_mass`, `_nlgeom`, `_explicit` (generated) | a point mass on a node of no other element pushed in `*DYNAMIC` | F t²/2m | 1e-6 (before: 0) |
| `membrane_velocity` (generated) | a free `M3D8` square with an initial velocity, some nodes under a `*TRANSFORM` | rigid flight; the untransformed twin | 1e-9 (before: 5.9e-5) |
| `shared_ref_coupling`, `plane_rb_coupling` (generated) | two kinematic couplings on one reference node; a `CPE4` edge coupled to a `B21` end node | one coupling of all the nodes; the block without the beam | 1e-9 of \|u\|, out of plane 0 (before: 9e-4; 0.035) |
| `knot_drilling` (generated) | an `S4` plate with knot beams on loaded nodes (its modal steps) | the plate without the modal steps (no knots) | 1e-9 of \|u\| (before: 0.11 of it) |
| `released_knot` (generated) | an `S4` strip clamped at both ends, the far clamp released by `*BOUNDARY, OP=NEW` in an `NLGEOM` step (knot beams there) and pulled | the step alone | 1e-4 (before: ccx stopped) |
| `knot_buckle`, `knot_transform`, `knot_moment`, `released_knot_oblique` (generated) | an `S4` cantilever off the global axes whose tip a `*MODAL DYNAMIC` step loads, buckled; `knot_drilling` with a `*TRANSFORM` turned 90° about x on the knotted line; a strip off the axes bent 0.5 rad by an in-plane tip moment under `NLGEOM`, knot beams at the tip; `released_knot` off the axes | the cantilever / plate without knots; the strips in the xy-plane | 1e-6, 1e-5 in `NLGEOM` (before: factor 0.93 for 3.18; 0.36 of \|u\|; with the BC hold 10 % off, then ccx stopped; ccx stopped) |
| `general_cload_ssd`, `_md` (generated) | a `CPS4` strip: a static step's `*CLOAD`, then `*FREQUENCY` and steady-state / modal dynamics under a pressure (not flagged) | the same without the `*CLOAD` | identical |
| `knot_axial`, `transformed_beam_moment` (generated) | a slender `B31` cantilever with a knotted tip pulled; a tip moment about a `*TRANSFORM` axis off the section axes | P L/E A; the moment's global components on a knot | 1e-6; 1e-7 of \|u\| (before: 1.3e-2; 4x) |
| `composite_shell`, `assembly_two_blocks` | accepted and solved; a node moves | — | — |

`python validate_with_ccx.py --list` names every check with a line each, as the list below
does (single ccx defects and the differences between 2.23 and 2.24 among them).

### All checks

<!-- checks: generated by docs/generate_reference.py from --list -->

198 checks:

- `nle10_thickplate`: NAFEMS LE10: run and check the benchmark stress
- `nle10_surface_elements`: the same plate, its pressure carried by SFM3D8 surface elements (needs `nle10_thickplate`)
- `beam_circ_cantilever`: circular-section cantilever on linear beams: tip deflection vs beam theory
- `beam_pipe_box_cantilever`: pipe and box cantilevers: tip deflections vs beam theory
- `beam_u1_sections`: sections ccx's expanded beams cannot carry, as ccx's U1 beam element
- `coupling_shell_plate`: rigid coupling on shell nodes vs the same plate as solids under \*Rigid Body
- `coupling_bc_bars`: BCs on rigid-coupling members that the reference node's BCs impose
- `beam_circ_rotation_bcs`: circular-section beams with rotational BCs: deflections vs beam theory
- `beam_circ_explicit`: circular-section beam in an explicit dynamic step: end deflection vs beam theory
- `beam_circ_explicit_uncapped`: the same beam without the cap: a diverged run, which the solve judge must catch (needs `beam_circ_explicit`; measures `explicit_beam`)
- `planar_pinned_beams`: planar beams on pinned supports: frequencies and buckling vs beam theory
- `planar_b22_two_elements`: two B22 elements: the mesh on which Abaqus' quadratic beam is exact
- `distribution_orientations`: per-element \*DISTRIBUTION orientations vs one \*ORIENTATION per element
- `mpc_lever_joints_link`: \*MPC: a rigid lever (BEAM), joints (PIN / TIE) and a rigid link (LINK)
- `connector_elements`: connector elements (CONN3D2)
- `boundary_op_new`: \*BOUNDARY, OP=NEW in a later step on a clamped beam and plate
- `dload_op_new`: \*DSLOAD and \*DLOAD, OP=NEW in one step
- `dload_op_new_body_force`: body forces after \*DLOAD, OP=NEW
- `face_load_overlap`: face loads of different sources from different steps
- `load_overlap`: concentrated and distributed loads of other sources, amplitudes
- `thermal_expansion_aniso`: isotropic \*Elastic beside an orthotropic / anisotropic \*Expansion
- `thermal_expansion_elastic_forms`: orthotropic / anisotropic \*Elastic forms beside an ANISO \*Expansion
- `rigid_body_bc_bars`: BCs on \*RIGID BODY nodes, moved to the reference node
- `nodal_force_loads`: distributed loads ccx has no card for, applied as consistent nodal forces
- `dload_blank_fields`: body loads written with blank fields
- `input_comment_blank_lines`: blank positional data lines with comments around them
- `thermal_no_initial_temperature`: \*Temperature without initial temperatures
- `connector_transform`: connector elements on nodes with a \*TRANSFORM
- `mpc_transform`: \*MPC PIN / TIE / LINK on nodes with a \*TRANSFORM
- `shell_rotation_bcs`: two rotational BCs on a shell node, the free axis in the shell plane
- `s8r_corner_transform_bcs`: translational BCs on S8R corner nodes with a \*TRANSFORM
- `rotations_nonlinear_solver`: shell/beam rotations in a step ccx runs nonlinear without NLGEOM (measures `nonlinear_rotations`)
- `velocity_bcs`: \*BOUNDARY, TYPE=VELOCITY / ACCELERATION -> integrated displacement BCs
- `default_amplitude_bars`: displacement BCs without AMPLITUDE: Abaqus' default amplitude
- `coupled_quasistatic_bars`: transient coupled temperature-displacement steps without inertia
- `beam_output_requests`: output requests at beam nodes: field output for a node set, history at a node
- `preselected_output`: Abaqus' preselected and default field output
- `cps4i_slab`: CPS4I / CPE4I as C3D8I slabs: pure bending, exactly
- `tied_node_reactions`: RF over a held set whose nodes the converter ties copies to: the applied load
- `ply_model_change`: a split composite element removed by \*MODEL CHANGE: as its plies written by hand
- `sets_read_by_entry`: sets of regularly spaced members on the cards whose ccx reader does not expand a GENERATE range, vs the members out of order; elements a \*MODEL CHANGE names twice; a PLANE whose first nodes lie on a line (not \*RIGID BODY, ELSET=, whose crash on a range is random)
- `shell_pressure_sides`: shell pressure on SPOS / SNEG faces and element-based P, against Navier
- `kinematic_all_dofs`: \*KINEMATIC without DOF lines: all DOFs, like a rigid body
- `assembly_comma_names`: part, instance, material and set names that hold a comma
- `distributing_mass_ref`: a test mass on a distributing coupling's reference node
- `shaker_assembly`: a CAE shaker-table model: bolts, a test mass, modes and base excitation
- `ssd_prestressed_bar`: steady-state dynamics on the modes about an NLGEOM preload
- `equation_rotation_joint`: two beams joined by \*EQUATION on DOFs 1-6 (knots for the rotations)
- `kinematic_coupling_cards_merged`: two legacy \*KINEMATIC COUPLING cards (or one and a \*COUPLING) on one reference node
- `tie_slave_trimmed`: a \*TIE slave surface far larger than its master: the nodes near it tied
- `tie_default_tolerance`: a \*TIE without POSITION TOLERANCE across a gap: Abaqus' default
- `tie_equations_nearest`: ties written as equations: each slave node within Abaqus' tolerance tied to its nearest master point, on the shapes ccx's own tie search mis-tied
- `tie_s2s_weights`: ties across unlike meshes with surface-to-surface weights: patch tests, a strip, a curved interface
- `tie_equation_procedures`: two blocks tied by the converter's equations vs merged: frequency, buckling, implicit and explicit dynamics, heat transfer, coupled
- `tie_rigid_members`: ties on nodes a \*RIGID BODY or kinematic coupling moves: the tied nodes join it, as merged
- `tie_transformed_nodes`: ties whose slave or master nodes have a \*TRANSFORM, vs merged (with BCs on the slave nodes: wrong as ccx's \*TIE; without, or on the master: regression guards)
- `abaqus_tie_rows`: the weights of a surface-to-surface tie, node by node, against Abaqus 2026's of reference cases tie\_rows\_3on2, tie\_rows\_tet10, tie\_rows\_tet\_on\_hex, tie\_rows\_quad\_3on2, tie\_rows\_plane, tie\_rows\_plane\_quad and tie\_rows\_cax (C3D8, C3D10, C3D10 on C3D8, C3D20, CPE4, CPE8R and CAX4 faces)
- `abaqus_tie_overhang`: a slave face that reaches beyond the master's edge is tied whole where half of it or more lies on the master, the master's face extended: Abaqus 2026's displacements of reference cases tie\_overhang and tie\_overhang\_s2s (C3D8, 0.05 to 0.95 of the face beyond the edge); CPE4 edges by analogy
- `abaqus_tie_shell_side`: a shell half its thickness off the solid it is tied to: the shell's side is tied, so its rotation moves the joint: Abaqus 2026's numbers of reference cases tie\_rows\_shell and tie\_shell\_rotation, and skins on unlike meshes or across a gap against the same skin of bricks
- `abaqus_inactive_bc`: a \*BOUNDARY on a DOF that an \*EQUATION, a kinematic coupling or a \*TIE eliminates is ignored: Abaqus 2026's displacements of reference cases bc\_on\_dependent, coupling\_axis\_bc, tie\_held\_slave\_many, tie\_held\_slave\_one, bc\_on\_mpc\_pin, bc\_on\_mpc\_tie and bc\_on\_mpc\_beam; \*TRANSFORM and heat transfer by analogy
- `tie_unlike_shared_nodes`: a tie across unlike meshes whose slave nodes a shell or membrane shares or that have a \*TRANSFORM has the plain tie's weights (Abaqus 2026's of reference case tie\_rows\_3on2), by analogy: that case has no such nodes
- `tie_held_slaves`: BCs on the slave nodes of a tied membrane skin, of a solid that shares them with a shell or membrane, and of plane / axisymmetric parts, vs merged
- `tie_node_matching`: ties whose slave nodes all sit on master nodes: the same faces (C3D8, an S4 skin) as merged; triangles on quadrilaterals averaged, as Abaqus averages C3D10 faces: a uniform pull exact
- `tie_shell_skin_equations`: a shell skin tied to a solid face by equations vs merged: static, a BC on slave DOFs, frequency, NLGEOM with a 30 degree rigid turn
- `explicit_pair_rigid_first`: an Abaqus/Explicit contact pair naming its rigid master first
- `assembly_rotated_instances`: assembly flattening: a turned instance against the same model written flat
- `pretension_one_member_set`: \*PRE-TENSION SECTION, NODE= / ELEMENT= a one-member set (as Abaqus allows)
- `pretension_cut`: a truss / beam cut (ELEMENT=)
- `coupling_ref_node_forms`: a coupling's REF NODE= at the assembly level
- `distributing_coupling`: \*COUPLING + \*DISTRIBUTING
- `truss_below_beams`: a truss numbered below the beams at a node they share
- `truss_shell_node`: a truss at a shell node without a beam
- `truss_spc_index`: ccx 2.23 overwrites one entry of its BC index per truss node (gen3dtruss.f) (measures `truss_bc_index`)
- `linked_couplings`: couplings and rigid bodies whose reference nodes are shared or joined (\*MPC, \*RIGID BODY, connectors, \*EQUATION)
- `large_shared_coupling`: two \*DISTRIBUTING couplings of 36 to 441 nodes on shared or joined reference nodes
- `joined_couplings`: couplings with joined reference nodes whose equations lead through a \*RIGID BODY to themselves
- `dcoup3d_verification`: the legacy \*DISTRIBUTING COUPLING (DCOUP3D) vs Abaqus' own results
- `distributing_plane_two_thicknesses`: \*COUPLING + \*DISTRIBUTING on plane-element edges of two section thicknesses (needs `distributing_coupling`)
- `distributing_membrane_skin`: \*COUPLING + \*DISTRIBUTING on an M3D4 / M3D3 skin on the block's top (needs `distributing_coupling`)
- `damage_johnson_cook`: Johnson-Cook damage initiation: ccx's indicator, the model unchanged
- `rigid_elements`: rigid elements and analytical rigid surfaces
- `umat`: user materials on a stock ccx: the name guard and --abaqus-umat (measures `umat_dfgrd`)
- `matrix_generate`: \*MATRIX GENERATE: ccx's MATRIXSTORAGE files against the exact brick matrices
- `t147`: task 147: \*IMPERFECTION, data lines and FILE= (--run's two passes)
- `nodal_clash`: code check G1-1: 2-point / 2 x 2 loads whose nodal forces would clash keep their line
- `nodal_clash_sp`: code check D1-1: ... and a static perturbation step's change of a TIME=TOTAL TIME load
- `ssd_load_case`: code checks G1-2, D1-5, D1-6: steady-state dynamics BC values (ignored), DIRECT (stops)
- `results_digest`: the --run results digest (abq2ccx.ccx\_results\_digest) against the references above (needs `planar_pinned_beams`)
- `composite_shells`: composite shells: S4R -> S8R, SC8R / SC6R -> one solid per ply
- `shell_material_axes`: material axes of plain shell and membrane sections, and \*DISTRIBUTION ones
- `orientation_initial_states`: initial stresses and plastic strains given in an orientation's axes
- `deformation_plasticity`: \*Deformation Plasticity on an orientation
- `quad_membranes`: quadratic membranes
- `shell_reference_pressure`: shell / membrane pressure on the reference surface
- `membrane_ties`: a \*TIE / tied pair / kinematic coupling on membrane faces
- `t150`: task 150: OFFSET TO NODES orientations, value distributions, integrated output
- `review1`: decks the converter got wrong before the 19 Oct 2026 code review
- `review1_linear_rigid`: review 1: rigid constraints in steps without NLGEOM that ccx runs through its nonlinear solver; \*DYNAMIC after a static step (group `review1`)
- `review1_output`: review 1: \*EL FILE, \*EL PRINT ELKE, contact and energy output requests (group `review1`)
- `review1_ties_input`: review 1: ties of layups, unterminated steps, blank fields, part-level constraints in instances (group `review1`)
- `review1_perturbation`: review 1: the steps after a linear perturbation step: base state, BCs, moments, NLGEOM, equations (group `review1`)
- `review1_eigen_modal`: review 1: contact output, Riks, complex frequency and print requests around eigenvalue and modal steps (group `review1`)
- `review1_perturbation_loads`: review 1: loads after modal dynamic steps; a static perturbation step's loads, load cases and temperatures (group `review1`)
- `review1_loads_base_state`: review 1: time periods, \*BUCKLE loads, load keys, shell and beam temperatures, the base state of \*FREQUENCY and \*BUCKLE (group `review1`; measures `s4_gradient`, `turned_expansion`)
- `review1_elements`: review 1: reduced integration, locking, S3 and shell section integration (group `review1`)
- `review1_cards_masses`: review 1: long numbers, parameter names, \*INCLUDE, knot BCs, added masses and beam materials (group `review1`)
- `review1_materials_instances`: review 1: material cards, field variables, springs and dashpots in rotated instances (group `review1`)
- `review1_damping`: review 1: \*DAMPING and \*MODAL DAMPING (group `review1`)
- `review1_springs_connectors`: review 1: point masses, springs, connectors, JOINTC, shared reference nodes (group `review1`)
- `review1_couplings_beams`: review 1: coupling orientations, a beam's pre-tension, beams in general directions (group `review1`)
- `abbreviated_indented`: indented keyword lines and abbreviations, read as Abaqus reads them
- `self_contact_approx`: self-contact under --approximate
- `clearance_main_secondary`: Abaqus 2022+ MAIN / SECONDARY read as MASTER / SLAVE
- `general_contact_approx`: general contact under --approximate
- `shell_tie_fallback`: shell ties with no exact ccx form
- `explicit_coupled_approx`: Abaqus/Explicit's coupled step under --approximate
- `review2_r20`: cards ccx 2.23 stopped or crashed on as they were written (code review 2, R20)
- `t91`: task 91: cards ccx 2.23 stopped on, or solved wrong, as they were written
- `t95`: task 95: task 91's follow-ups
- `step_rules`: one rule per step question (the walkers of the deck's steps agree)
- `step_rule_leftovers`: step-rule leftovers (task 103)
- `shell_body_forces`: \*DLOAD BX / BY / BZ on shells
- `rotary_body_loads`: \*DLOAD CENT and ROTA, which ccx 2.23 lacks
- `rigid_ref_nodes`: rigid-body reference nodes (task 115)
- `eigen_modal_knots`: eigenvalue and modal steps with knots (code review 3, B08 / B17)
- `t116`: task 116: cards ccx stopped on without a warning
- `input_side`: input side (task 119) (measures `quadratic_2d_body`)
- `t135`: task 135: output frequency, absolute amplitudes, flags (measures `explicit_dashpot`, `dashpot_current_line`)
- `explicit_mass_scaling`: explicit mass scaling
- `t124`: task 124: conversions ccx 2.23 stopped or looped on: exact forms
- `t133`: task 133: \*BOUNDARY, FIXED on \*TRANSFORM translations
- `fixed_helper`: \*BOUNDARY, FIXED on \*TRANSFORM translations moved by loads: helper nodes
- `opnew_helper`: \*TRANSFORM node BCs before \*BOUNDARY, OP=NEW: equations and ties kept
- `contact_property_tables`: contact property tables ccx reads otherwise than Abaqus
- `t129`: task 129: \*TIE of conventional shells on solid faces: Abaqus ties the shell nodes
- `tie_leftovers`: offset shells on solid nodes, \*TIE TIED NSET, tied pairs' slave trimming
- `tie_offset_knots`: offset shells tied by their nodes: knot beams, as merged with the solid
- `tie_2d_faces`: \*TIE slaves on plane / axisymmetric element faces: equations of their nodes
- `tied_pair_shared`: a TIED \*CONTACT PAIR whose slave shares nodes with its master
- `midside_bc`: a card that moves one end of an edge the converter put a node on
- `t141`: task 141: \*EMBEDDED ELEMENT as host-interpolation \*EQUATIONs
- `t139`: task 139: \*SYSTEM frames, \*CONTROLS ANALYSIS=DISCONTINUOUS, \*MODEL CHANGE w/o TYPE
- `t145`: task 145: Norton creep past ccx's singular-matrix stop (an increment cap)
- `t155`: task 155: unprobed suspects
- `sc_stacks`: continuum shells stacked through the thickness: odd stacks flagged, bonded stacks not
- `s8r_strip_s8`: S8R strips one element wide written as S8 under --approximate; \*BUCKLE flagged
- `norton_creep_floor`: Norton creep below ccx's 1e-20 floor on A t^m: warned, reduced physics
- `t123`: silently wrong answers (task 123)
- `kinematic_rotation_only`: a \*KINEMATIC of rotations only on shell / beam nodes: knot ties to a ROT NODE
- `connector_large_motion`: connector springs turned or moved past the model's span where ccx takes current lengths
- `dashpot_nonlinear`: \*DASHPOT, NONLINEAR tables as linear dashpots
- `spring_rotated_instance`: rotational springs of a part in a turned instance
- `spring_dofs_masses`: SPRING1 / SPRING2 on rotations and constrained DOFs; point masses only constraints tie
- `shell_knot_limits`: knot drilling holds: \*MODAL DYNAMIC decks, \*TRANSFORM nodes, BCs in some steps (a \*BOUNDARY on the normal's largest component)
- `static_then_heat`: a \*STATIC step, then \*HEAT TRANSFER, no initial temperatures
- `shell_finite_rotation`: shell-node rotations about two axes under NLGEOM: the rotation vector as ccx's mean-rotation angles
- `table_temperatures`: temperature-dependent material data without initial temperatures
- `frequency_card_fields`: \*FREQUENCY data lines of each eigensolver: the eigenfrequencies of the plain card (ccx reads a 4th field as a mass-scaling increment)
- `heat_loads_kept`: heat fluxes across a \*CLOAD, OP=NEW and after \*FREQUENCY / \*BUCKLE steps: the top temperature of a heated cube stays q L / k
- `history_output_global_axes`: history \*NODE OUTPUT on a \*TRANSFORM node: printed in global axes, as the .frd
- `beam_section_forces`: beam SF / SM as ccx's \*EL FILE, SECTION FORCES: a cantilever against beam theory
- `friction_stick_slope`: a block pushed sideways under pressure: the friction force mu N (ccx 2.24 has no default stick slope)
- `friction_slope_knot_first`: a block on HARD contact held by friction under half its limit side load, then slid, the converter's soft knot material first in the deck: the normal approach p / K and mu N of the twin with the steel first (ccx's defaults from that material let it sink in and slide)
- `hyperelastic_zero_higher_d`: a Yeoh cube with D2 = D3 = 0 in confined compression: the stresses against the closed form (ccx 2.24 stops on a zero D2)
- `explicit_increment_by_version`: explicit C3D8R and C3D8I bars: ccx's stable increment against the converter's estimate for the ccx that runs (2.24 changed both elements' factors), and the C3D8R bar's 20 output frames against 1-D wave theory
- `rigid_partial_shell_ref`: a \*KINEMATIC coupling of DOF 3 only on a shell reference node, converted for the ccx that runs: ccx 2.23 stops on its RIGID MPCs, ccx 2.24 runs them without coupling it (the converter flags reduced physics for 2.24)
- `dynamic_from_stressed_state`: a cantilever loaded at its tip in a \*STATIC step, then held in an implicit \*DYNAMIC step: the tip stays put on C3D8 and, on ccx 2.24, on C3D8R; ccx 2.23 loses the equilibrium on C3D8R, and the converter flags that for 2.23 (measures `reduced_dynamic`)
- `surface_combine_union`: \*SURFACE, COMBINE=UNION of two surfaces that share a face: a pressure on it reacts once
- `conductivity_aniso_order`: \*CONDUCTIVITY, TYPE=ANISO (Abaqus' constant order) on a cube under a uniform temperature gradient, plain and turned, against the closed form
- `hyperelastic_parameter_order`: \*HYPERELASTIC, N=2, OGDEN (N before the model keyword) against the card written in ccx's order by hand
- `johnson_cook_material_names`: two Johnson-Cook materials named alike in 9 characters (CAE's Material-1, Material-2) against the same deck with distinct names
- `z_rectangular_orientation`: \*ORIENTATION, SYSTEM=Z RECTANGULAR on an orthotropic block vs the rectangular card of the same axes
- `spherical_orientation_solid`: spherical and turned cylindrical \*ORIENTATION on orthotropic solids vs one hand-written orientation per element
- `empty_instance_set_cards`: cards on a part's set that names no label of its instance (left empty), a \*TIE of a surface on it among them, vs the deck without them: the deck runs, the same displacements
- `legacy_coupling_beside_coupling`: a legacy \*KINEMATIC COUPLING (shell members with rotations) beside a \*COUPLING of translations on one reference node vs one legacy card of all their lines
- `buckle_load_stiffness`: a ring under external pressure: ccx's \*BUCKLE gives the dead load's 4 EI/R^3 (flagged: Abaqus' has the load stiffness, 3 EI/R^3), an NLGEOM \*STATIC step on an imperfect ring the pressure's 3 EI/R^3
- `buckle_data_line`: a clamped arch's buckling factors from Abaqus \*BUCKLE data lines (maximum eigenvalue, number of vectors, iterations), against the dense eigenvalues of ccx's matrices, more factors than ccx's default number of Lanczos vectors has equations for, and a pillar of 18 equations under a rigid plate of 256 nodes
- `buckle_plane_elements`: columns and tubes of the 2-D elements for which ccx's \*BUCKLE gives twice the factor (CPE4, CPS4, CAX4, CPE8R, CPS8R, CAX8R), also with a preload, written by --approximate, loaded through a connector, or beside removed or rigid elements, against the same bricks and the elements ccx has right (measures `plane_buckle`)
- `buckle_heated_preload`: a \*BUCKLE step after a preload that also heats a column free to expand: ccx adds the thermal strain to the buckling load's stresses, so the converter warns, reduced physics; not where the expansion is 0 (measures `heated_buckle`)
- `frequency_pressure_stiffness`: \*FREQUENCY about an NLGEOM state under pressure, where ccx counts the pressure's load stiffness twice: a ring at half its buckling pressure (against the closed form) and a turned shell plate (against the straight one, not flagged) come out right with the ccx deck's pressures halved in that step, and a quarter pipe with faces at 45 degrees between y and z, on which ccx may stop, after a stretch by a millionth too
- `buckle_later_steps`: \*STATIC steps after a \*BUCKLE step whose load is doubled (CPE8R): its loads do not carry on, but an NLGEOM step starts from its displacements, so it stops where they are large and ramps a prescribed displacement and a new support from there: warned (measures `buckle_state`)
- `lost_iterations`: \*STATIC steps without NLGEOM after a \*FREQUENCY or \*BUCKLE step: ccx solves them linearly, without looking for contact and with a foam's initial stiffness, or crashes with a deformation plasticity material (in \*BUCKLE too), up to a step under NLGEOM: warned (measures `lost_iterations`)
- `plane_spring_nodes`: nodes of plane and axisymmetric models that only springs, dashpots, gaps, connectors or point masses use, held in DOFs 1 and 2 or on in-plane springs: they are held in the plane
- `buckle_springs`: a clamped column braced at its top by a spring: ccx's \*BUCKLE counts the spring twice (flagged), half the stiffness gives the closed form, also on CPE8R with its loads doubled; a NONLINEAR one counts with its slope at zero after a preload, half the slope there is right; beside a pin-ended SPRINGA strut the factor is far too high (flagged) (measures `spring_buckle`)
- `abaqus_axi_spring`: springs and dashpots of an axisymmetric model carry the whole ring's stiffness and damping: the ring on two springs of reference case axi\_spring against Abaqus 2026's 0.01, the other spring, table, connector and dashpot forms, a \*FREQUENCY and \*DYNAMIC steps against the closed form; under a pressure the mean of Abaqus' two displacements
- `abaqus_shell_offset`: supports, loads and connections of shells with a section OFFSET act at the nodes, on the reference surface: the pinned strip of reference case shell\_offset\_pinned against Abaqus 2026's 0.006214, others against beam theory, a \*FREQUENCY and an NLGEOM step against bricks
- `abaqus_clearance`: \*CLEARANCE on a contact pair without TYPE, which ccx applies in face-to-face contact only: the two pressed blocks of reference case contact\_clearance against Abaqus 2026's 100; gaps, an overclosure, uneven and quadratic meshes, NLGEOM and closing again against the closed form; sheared with friction
- `abaqus_elgen_direction`: \*ELGEN keeps the node that gives a beam's n1 direction, but with ALL NODES: the cantilever of reference case elgen\_orientation\_node against Abaqus 2026's 0.00843, and against the elements written out
- `offset_shell_ties`: shells with a section OFFSET tied to each other: lap, T and butt joints with the load along and across the shells, sides held and in a \*FREQUENCY step, against the strips joined node by node by \*MPC, BEAM; a joint that is a hinge in ccx is warned of and flagged
- `offset_knots_iterated`: supports and loads of shells with a section OFFSET in steps ccx iterates: a pinned strip under NLGEOM, beside two bodies in contact and yielding, beside a clamped strip and a rigid body, with a turned support, pulled by equations or a distributing coupling, of two sections, against bricks, some with a second step; with face-to-face contact and equations or joined couplings, and with later or sudden steps in which ccx stops on the turned nodes, the midsurface, flagged
- `abaqus_static_dashpot`: a dashpot in a \*STATIC step, where ccx has none (flagged): reference case dashpot\_static against Abaqus 2026's 3.697e-4; the stand-in the warning names, \*DYNAMIC, APPLICATION=QUASI-STATIC with a negligible density
- `abaqus_mass_scaling_steps`: mass scaling factors that change between steps or within a section, as point masses that \*MODEL CHANGE switches: reference case explicit\_scaling\_later (Abaqus 2026 and R2017x), a brick on its own stiffness against the closed form, a distorted bar against its twin with the masses in the densities
- `abaqus_hydro_level`: a hydrostatic pressure whose zero level cuts element faces, at Abaqus' integration points: reference case hydro\_zero\_level (Abaqus 2026: 0.11383545 and 0.030502117) on springs, walls of six element types
- `abaqus_printed_values`: reactions and stresses that ccx prints otherwise than Abaqus 2026 for the same solution, as the output reference and the --run digest say: reference cases rf\_loaded\_support (4, 2, 2, 2) and stress\_after\_rotation (S11, S22 swapped with an \*ORIENTATION), and the .dat's 2 degree sector
- `other_decks`: other decks: confirm they are accepted and solve
- `loads_around_films`: a second pressure or flux on a face after a \*FILM or \*RADIATE card: added, not in place of the first
- `ssd_imaginary_nodal_loads`: IMAGINARY tractions, hydrostatic pressures and beam loads in \*STEADY STATE DYNAMICS: out of phase, as nodal forces too
- `later_load_ramps`: distributed loads, fluxes, films and radiation a later step adds: every increment starts from the load's own value

<!-- end of the generated checks -->

### Random decks, every increment — `tests/check_load_ramps.py`

The checks above compare the end of a step. This script compares every increment: random decks of
five separate cubes or plates with three or four steps: loads on amplitudes, `OP=NEW`, several names for one
face, sets that overlap, prescribed displacements, `*FREQUENCY`, `*BUCKLE` and steady-state dynamics steps in
between, faces at 45 degrees, or heat loads, against a hand model of Abaqus' load rules. It found that ccx starts
the ramps of a step from other loads' values once a step adds a load.

```bash
python3 tests/check_load_ramps.py                      # 60 decks, about 20 s; needs ccx
python3 tests/check_load_ramps.py --seed 500 --decks 300 --mode amp,bc --keep failed
```

A seed always gives the same deck. A deck that differs is a failure unless the converter flagged it as reduced
physics (two amplitudes on one face, which ccx cannot have). It is not part of CI: run it after a
change to how loads, amplitudes or steps are written.

## 3. Corpus — `corpus/` and `tests/test_corpus.py`

[`corpus/manifest.py`](../corpus/manifest.py) lists 1052 genuine Abaqus decks: 1022 from
about 180 public repositories and 30 NAFEMS benchmark decks of the Abaqus 2017 documentation
([published answers](#published-answers)). They cover CAE exports with parts and
assemblies, UMAT/VUMAT and UEL decks, cohesive, explicit and coupled models, mesh-generation
cards, `*Parameter` decks, across composites, geotechnics, biomechanics, fracture, forming,
thermal analysis, FEA-tool test suites and teaching material. CalculiX-native decks are excluded on purpose: they would just
pass through. The files are not committed (licenses vary); `corpus/fetch.py` downloads them
into `corpus/files/` (gitignored), content-deduplicated, with the files their cards read by
`INPUT=` (`*INCLUDE`, data cards) from next to them (`--companions` fetches only those). It
writes the bytes as fetched and names a deck that differs from its `sha256`. 19 checksums were
taken of copies that an earlier `fetch.py` had re-encoded (a byte that is no UTF-8 became
U+FFFD), so a new download of those decks is expected to differ: `ashenoneme_*` (13),
`chenyizh0u_c30` and `c30l`, `xzhang66_beam_cps4_10` and `cps4i_10`,
`gut_aachen_cube_pp_subrtest` and `zhouchaunge_basic_20model`. The converter reads both
forms alike. The checksums cover the decks, not the files they read.

Most URLs name a branch, which moves. [`tools/pin_corpus_urls.py`](../tools/pin_corpus_urls.py)
asks GitHub (`gh api`) for the commit that holds each deck's local bytes and, with `--write`,
puts that commit's URL into the manifest:

```bash
python3 tools/pin_corpus_urls.py --limit 20
```

Each entry has its URL, license, what it exercises, `sha256` (of its file in
`corpus/files/`: `python corpus/fetch.py --verify` checks them), and:

| Field | Meaning |
| --- | --- |
| `expect_solve=True` | the deck must solve in ccx |
| `parse_only=True` | a mesh-only deck (no `*STEP`); ccx must accept it |
| `source_unloaded=True` | it solves, but the source deck loads nothing (an empty `*STEP`); kept as a conversion check, out of the headline count |
| `reduced_physics='<what>'` | it solves, but the conversion drops or replaces part of the Abaqus model (a constitutive behaviour, an element formulation, a section control, an interaction, a load, the geometry), so not its own problem; kept as a conversion check, out of the headline count |
| `solver_differs='<why>'` | the conversion keeps the deck's physics, but ccx's solution is not the deck's: the deck relies on solver behaviour ccx 2.23 lacks (a part that only contact holds drifts away before the contact closes; a `*BUCKLE` step loaded far above its lowest buckling load, whose lowest factors ccx does not return); found in the results; out of the headline count |
| `note` | why a deck does not solve, or what a gated one depends on |
| `reference=dict(...)` | its published answer: the quantity and where ccx writes it (`read`), the NAFEMS `target`, Abaqus' result for the deck's mesh (`abaqus`), a tolerance (`tol`), the `source` page; `ccx` and `why` where ccx answers differently for a reason traced to ccx |
| `umat=dict(...)` | the [UMAT tier](#the-umat-tier)'s recipe: the deck's UMAT sources (`repo`, pinned in `UMAT_SOURCES`), the files to `build`, `fflags`, `patch`, `stretch` / `uexternaldb`, `reduced_physics` besides the UMAT, and a `twin` or `reference` to match |

The tests:

Every test converts for the ccx the gate runs (`gate_target()`: `abq2ccx.ccx_target_for` of
its version, as `--run` converts), for 2.23 without one: the manifest's flags are those of the
2.23 conversion.

* `test_corpus_converts` — every deck converts without a crash and with no dangling
  reference. Always runs.
* `test_corpus_loads` — every step an `expect_solve` deck loads in Abaqus still carries a
  load after conversion (the converter's load audit), and `source_unloaded` flags exactly
  the decks that load nothing. Always runs.
* `test_corpus_fidelity` — `reduced_physics` flags exactly the `expect_solve` decks whose
  conversion records reduced physics (`Converter.reduced_physics`): no deck counts as a
  faithful solve while the converter drops its material model or replaces its element;
  `solver_differs` sits only on `expect_solve` decks. Always runs.
* `test_corpus_solves` (under pytest, this one and the next two only with
  `ABQ2CCX_CORPUS_SOLVE=1`) — runs every `expect_solve` and `parse_only` deck in ccx (300 s and
  100 MB of output each, one thread, as validate runs it) and names every deck that fails, after
  all have run. The judge, `classify_ccx_run` (shared with
  `--run` and `validate_with_ccx.py`), calls a run **solved** when ccx exits 0, prints "Job
  finished" without an `*ERROR` or a crash message on stdout or stderr, runs analysis steps
  that each show a solve (the structure of the step's matrix or its number of equations),
  and writes only finite results to the `.dat` print blocks and the `.frd`; **unsolved**
  when a step shows none (ccx 2.23 runs a step that sets up no equations to "Job finished"
  and exit 0); **nonfinite** when it finishes with NaN/Inf (likewise for a diverged
  solution); **matrices** when a matrix generation step (`*FREQUENCY, SOLVER=MATRIXSTORAGE`)
  wrote fresh, finite `.sti` / `.mas` / `.dof` files (ccx stops there, exit 0 without "Job
  finished"; such a deck must give it); **accepted** for a mesh-only deck that reads cleanly;
  **failed** otherwise.
* `test_classify_ccx_run` — the judge itself, including the "Job finished, then abort" case
  of issue #3, a `*DYNAMIC` step that sets up no equations (kinematic couplings), and
  NaN/Inf results as ccx 2.23 writes them, also as `-NAN(IND)` (a Windows
  build whose printf is the UCRT's, as conda-forge's is) and `1.#QNAN` and `-1.#IND` (msvcrt's).
* `test_corpus_references` — every `expect_solve` deck with a `reference` gives its
  published answer in ccx ([published answers](#published-answers)).
* `test_hood_hinge_keeps_one_mechanism_mode` — the hood-hinge deck's hinge leaves exactly
  one mechanism mode besides the six rigid-body modes.
* `test_umat_manifest`, `test_fetch_umat` — the `umat` recipes and their pinned sources hang
  together; `fetch.py --umat` saves only files with the pinned sha256. Always run, as do the
  tests of the tools (`fetch.py`, `pin_corpus_urls.py`, `corpus_census.py`, `check_dist.py`).
* `test_corpus_umat` — [the UMAT tier](#the-umat-tier), with `ABQ2CCX_CCX_SRC` set.

**Results on ccx 2.23** (conda-forge's build 2; on ccx 2.24, built from its sources, every
gated deck gives the same outcome, `tools/corpus_census.py` at 1.8.0): all 1052 decks convert with no dangling
reference. 247 are gated `expect_solve`: **181 solve the deck's own physics**; 14 are
`source_unloaded`, two are `solver_differs` (a snap-fit insert that only contact holds drifts
out of its buckle; a plate pushed about 1240 times past its buckling load, whose lowest factors
ccx's `*BUCKLE` does not return) and 59 (8 of them also unloaded, 1 also `solver_differs`) are `reduced_physics` — concrete damaged
plasticity (2), UHARD / VUHARD hardening (2), field-dependent elasticity set by USDFLD or a
user field (3), Chaboche back-stresses (3), `HOURGLASS=ENHANCED` (1), `CPE4H` (2),
`CPS6M`/`CPE6M` (4), `C3D10M`/`C3D10HS` (2), `STRI3` (2), linear circular-section beams run as
`B32R` (3), I-section `B21` beams run as ccx's Euler–Bernoulli `U1` (3), general contact (2), a
dropped `*IMPERFECTION` (1), planar beams whose eigenmodes include twist (1), a modal step superposing more modes than the deck's `*FREQUENCY` range (1), plain `S4R` shells, which ccx bends only
through hourglass stiffness (13), `CPS4R` elements five times as wide as their thickness, whose
hourglass stiffness that thin depth inflates (1), `CPE4` / `CAX4` / `C3D8` of a plastic or
nearly incompressible material, which lock (7), `S3R` shells, which ccx runs as one locking
`C3D6` wedge (3), plastic shell sections, which ccx integrates at 2 Gauss points through the
thickness (2), a `*FREQUENCY` step after a pressure step, where ccx counts the pressure's load stiffness twice (1). 221 mesh-only
decks are accepted. The other 584 stop first on, or (the last row) run without, what they need:

| Decks | First blocker |
| ---: | --- |
| 349 | a user material (UMAT/VUMAT; 13 solve with their own UMAT: [the UMAT tier](#the-umat-tier)) |
| 66 | a user element (UEL) |
| 45 | an incomplete or invalid source deck (undefined sets or materials, a template's values, missing *INCLUDE files, CAE fragments) |
| 28 | an explicit coupled temperature–displacement step |
| 29 | no convergence or divergence (19), or more than the gate's 300 s (10) |
| 16 | NLGEOM follower tractions (they convert with `--approximate`) |
| 12 | other ccx errors, one or a few decks each |
| 26 | an element type, beam section, user subroutine or physics ccx lacks (piezoelectric, thermal-electrical, Eulerian and infinite elements; I and general beam sections where ccx's `U1` beam cannot carry them; cohesive, acoustic, pore-pressure, Holzapfel fibre models) |
| 13 | Abaqus general contact (8), an XFEM crack (1), Hashin damage of composite plies (2) or the only path of the load, kinematic couplings of some translations in an explicit NLGEOM step (2): ccx has none of them, and the converted deck runs without it — not the deck's physics, so not gated |

Every one of them was checked to fail no worse than the original, unconverted deck. Fixing
a first error often only exposes a second, fundamental one behind it, so the converter aims
to translate or clearly flag each incompatibility rather than to make a deck run at any
cost.

### Census: what changes between two ccx binaries

[`tools/corpus_census.py`](../tools/corpus_census.py) converts each gated deck once per
target (`--all`: every deck; `--only NAME,...`), for each `--ccx` its own version as `--run`
converts, and runs it in each `--ccx` as the gate does, `--jobs` decks at
once (3). Each binary gets a JSON-lines file with every deck's verdict, first `*ERROR`, seconds
and a fingerprint of its results; a stopped run goes on where it was. `--compare` prints the
verdicts that changed and the results more than 1e-4 apart. A deck's ccx run can take about
7 GB, and the tool does not take the machine-wide gate lock: do not run it beside the corpus
gate.

```bash
python3 -I tools/corpus_census.py --ccx 223=/path/to/ccx-2.23 --ccx 224=/path/to/ccx-2.24
```

```bash
python3 -I tools/corpus_census.py --compare ccx-census/223.jsonl ccx-census/224.jsonl
```

### The UMAT tier

13 user-material decks carry a `umat` recipe: their UMAT's sources, pinned to a commit with each
file's sha256 (`corpus/fetch.py --umat` downloads them into `corpus/files/umat/`; they were read
as data and scanned for system calls and file access outside the job folder before they were
pinned), and how to build them. With `ABQ2CCX_CCX_SRC` naming ccx 2.23's source folder, in the
user guide's `--abaqus-umat` build environment (an active conda environment with its compilers,
SPOOLES, ARPACK and LAPACK), `test_corpus_umat` builds one ccx per UMAT with
`tools/build_ccx_umat.py` (ccx's objects once, cached in `~/.cache/abq2ccx`), converts each deck
with `--abaqus-umat` and runs it with `OMP_NUM_THREADS=1`: it must solve under the expect_solve
rules with its own loads, `reduced_physics` flagging what else the conversion drops, and match
its twin (the same model with Abaqus' built-in material, run in the same ccx: the last
displacements and stresses within 1e-6) or the source repository's published curve:

| Decks | UMAT | Checked against | Found |
| --- | --- | --- | --- |
| `jenspfeifle_umat_iso`, `_v0`, `_v90` | isotropic and transversely isotropic Hooke | the deck with `*ELASTIC` / `*ELASTIC, TYPE=ANISO` | 2e-10 |
| `cmmai_uplate` | elastic, `CPE3` / `CPE4` | the corpus' `cmmai_plate` | 8e-15 |
| `sina_taghizadeh_neohookeansimpleextensionumat`, `…simpleshearumat` | compressible neo-Hookean from DFGRD1, NLGEOM (built with `--stretch`) | the repository's decks with `*HYPERELASTIC, NEO HOOKE` | 1e-15 (in shear 37 % off without `--stretch`) |
| `bristolcompositesinstitute_single_element` | elastic, modern Fortran (`-ffree-form`, an `#include` patch) | `*ELASTIC` | 3e-17 (`reduced_physics`: `*HOURGLASS STIFFNESS`) |
| `sergiolucarini_elastoplastic` | J2 plasticity, `CPS6` | the deck's own `*ELASTIC` + `*PLASTIC` material | 8e-16 |
| `sergiolucarini_crystalplasticity` | polycrystal crystal plasticity: 3954 `C3D10`, NLGEOM, 172 state variables (160 s) | the repository's Abaqus stress–strain curve | 0.25 %; 1.1 % at the yield knee, where Abaqus' curve overshoots |
| `irfancn_viscoelastic_input`, `xjtu_zhou_group_316sstest_es`, `migueljgoliveira_abaqus_solid1`, `springnuance_job_1` | viscoelastic; viscoplastic 316 steel (80 s); UMMDp's plasticity driver (`-fdec-format-defaults`, a format patch); elastic `.f90` | solve only | (`springnuance_job_1`: `reduced_physics`, `HOURGLASS=ENHANCED`) |

The tier takes about six minutes. A twin catches an interface error: the shear deck built
without `--stretch` is 37 % off its twin.
A twin runs on the same elements, so it shares ccx's element behaviour: where a UMAT's
deformation keeps the volume on `C3D8` / `CPE4` / `CAX4`, both lock alike (the conversion
notes it), and the tier checks the interface, not that locking.

The decks' own expectations stay as they are: a stock ccx stops on the UMAT (or runs its example).

### Published answers

30 decks are Abaqus' own benchmark decks: NAFEMS tests of the Abaqus 2017 Benchmarks Manual,
from the documentation mirror at abaqus-docs.mit.edu (Dassault Systèmes' decks, fetched on
demand and not redistributed). That mirror has been gone since November 2026, so
`corpus/fetch.py` cannot fetch them anew. The 29 that run carry a `reference`, as does the
corpus's copy of Abaqus' LE1 `CPS3` deck: a quantity, where ccx writes it (a `.frd` nodal
stress or temperature, `.dat` eigenfrequencies, integration-point stresses or displacements),
the NAFEMS target and Abaqus' published result for the deck's own mesh.
`test_corpus_references` runs them in ccx and compares; `python tests/test_corpus.py` prints
the comparison.

The yardstick is Abaqus' result for the same mesh: it has the same discretization error, so
the tolerance only covers what the two codes do differently with one mesh — ccx's
one-element-thick expansion of plane, shell and beam elements, its nodal extrapolation, the
digits Abaqus prints: 0.5 % for temperatures and frequencies, 1 % for stresses and
displacements. A conversion error moves an answer far more (NAFEMS T3 on ccx's own time
increments: −16 %). Where ccx answers differently for a reason traced to ccx and checked
independently, the entry records ccx's value and `why`: the check then holds ccx to that value
within the same tolerance, so a conversion change still shows, and fails once ccx reaches
Abaqus' value.

On ccx 2.23, 23 match Abaqus:

| Test | Element, mesh | Quantity | ccx | Abaqus | NAFEMS |
| --- | --- | --- | --- | --- | --- |
| LE1 | `CPS8`, `CPS8R`, `CPS6` fine; `CPS3` coarse | σyy at D, MPa | 92.79, 90.14, 94.36; 51.32 | 92.81, 90.07, 94.01; 51.04 | 92.7 |
| LE2 | `S8R`, 10° (`*NMAP`) | outer tangential stress at E | 59.78 | 59.7 | 60 |
| LE5 | `S8R` | σxx at A | −110.02 | −109.85 | −108 |
| LE10 | `C3D20R` fine; `C3D10` coarse, fine | σyy at D | −5.528; −5.448, −5.769 | −5.53; −5.44, −5.77 | −5.38 |
| T2 | `DC2D8`; `C3D8T` coupled | T at B, °C | 653.85 | 653.85 | 653.84 (927 K) |
| T3 | `DC2D8` fine, transient | T at 0.08 m, 32 s | 36.15 | 36.09 | 36.60 |
| T4 | `DC3D20` coarse | T at E | 17.895 | 17.89 | 18.3 |
| FV32 | `CPS8` | modes 1–6, Hz | ≤ 0.22 % off Abaqus | 44.636 … 391.55 | 44.623 … 391.44 |
| FV41, FV42 | `CAX8` | modes 2–6, 1–5 | all of Abaqus' digits | 243.50 …; 370.97 … | 243.53 …; 369.91 … |
| FV52 | `C3D20` | modes 4–10 | all of Abaqus' digits | 44.796 … 206.64 | 44.092 … 200.13 |
| NL1 | `CPE4R`, perfect and hardening plasticity | von Mises after each of 8 steps | Abaqus' 16 values (≤ 0.01 %) | 3.824 … 7.297 | 3.917 … 7.322 |
| NL2 | `CAX8R`, plasticity | σrr, σθθ at 8 Gauss radii, 80 and 160 MPa | ≤ 0.35 % off | the targets, but 95.8 for σθθ at r = 124.2 under 80 MPa | 98.5 there |
| NL6 | `B22`, NLGEOM | ux/L, uy/L after both load steps | −0.4503, 0.7242; −1.5818, 0.4231 | −0.447, 0.723; −1.577, 0.427 | −0.440, 0.719; −1.577, 0.421 |
| Creep 1(a), 2(a) | `CPS8R`, Norton creep | creep plus elastic εxx at 1000 h | 10.00098; 5.00069 | 10.001; 5.0007 | 10.001; 5.0007 |
| Creep 5(a) | `CPE8R`, plane strain | creep plus elastic εxx, εyy at 1000 h | 0.13274, −0.13184 | 0.13273, −0.13183 | the same |

Seven differ for a reason traced to ccx:

| Test | Element | ccx | Abaqus | Why |
| --- | --- | --- | --- | --- |
| LE10 | `C3D20` coarse | −7.343 | −6.72 | ccx extrapolates a `C3D20`'s 27 integration-point stresses to the nodes by a least-squares fit of its 20 nodal functions, Abaqus through all 27 points: ccx's own integration-point stresses give −6.724 Abaqus' way |
| T1 | `CPS8` | 52.86 | 51.53 | ccx's plane-stress element is a slab with a free thickness (σzz = 2.8 MPa at D, the hot spot's edge); a 2-D plane-stress solution of the mesh gives 51.533 |
| T4 | `DC3D8` fine | 17.954 | 18.91 | ccx integrates `*FILM` consistently, Abaqus lumps it on first-order elements: a separate solution gives 17.954 and 18.914 |
| FV52 | `C3D8I` | 44.18 … 205.15 | 44.092 … 200.13 | Abaqus lumps first-order masses (Theory Guide, "Implicit dynamic analysis") and condenses the incompatible modes, which ccx keeps as DOFs with a consistent mass: a separate solution gives 44.12 … 156.5 Abaqus' way, 44.18 … 157.9 ccx's |
| FV12 | `S8R` | mode 9: 7.653 | 7.559 | ccx's `S8R` is a one-layer `C3D20R` solid: modes 4–8 within 0.26 %, mode 9 a coarse-mesh error (ccx: 7.375 at 8 × 8) |
| FV2 | `B22` | 11.34, 18.06, 45.90, 59.30 | 11.34, 17.68, 45.69, 57.75 | ccx's beam is a 3-D brick whose clamped or knotted end section cannot contract with Poisson's ratio (0.3): modes 2 and 10, whose arms the crossing clamps, come out 2–3 % stiff on 4 elements an arm (one such arm: 18.08, 59.63 Hz; with ν = 0 17.72, 58.45) |
| FV4 | `B32` | 1.769, 1.770, 7.399, 10.43, 20.02, 32.55 | 1.722, 1.726, 7.412, 9.955, 18.17, 27.05 | ccx's beam is one 20-node brick per element: on the deck's three, modes 1–2 come out 2.7 % and mode 6 20 % stiff; on 30 elements ccx is within 0.8 % of Abaqus |

The creep tests run because the converter caps their `*VISCO` increments: ccx stops on a
singular matrix once one increment's creep strain passes about 16 elastic strains (Abaqus
takes increments of about 100 h). The other one does not run in ccx 2.23: NL5 stops at about
90° of end rotation ("increment size smaller than minimum") on 8 or 32 elements, as `B32` or
`B32R`. These decks also found converter faults, fixed with them: `*NFILL` sets without their
bounding nodes, one `*EQUATION` card with several set equations, 2-D and axisymmetric
heat-transfer elements, `*NMAP`, `PERIODIC` amplitudes, and the increments and initial
temperatures of transient heat transfer.

### Adding a deck

Append an entry to `corpus/manifest.py` (name, raw URL, license, what it exercises; the
`sha256` of the file `fetch.py` saves), run `python corpus/fetch.py`, then `python tests/test_corpus.py`. Gate a deck with
`expect_solve=True` only when it solves under its own loads (add `reduced_physics` with the
reason if the conversion report ends with "Reduced physics", and `solver_differs` if ccx's
results are not the deck's — a part that flies away, contact that never closes), and give a
non-solving deck a `note` with its first ccx error. A deck with a published answer gets a
`reference`.
