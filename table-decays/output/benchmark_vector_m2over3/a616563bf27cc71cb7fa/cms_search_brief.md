# CMS literature search · benchmark_vector_m2over3

Run `a616563bf27cc71cb7fa` · pp at 13.6 TeV · 6 of 6 discovered production channels in scope · 6 histories · 6 with calculated rates.

## Model facts

- `x` (X), scalar, colour triplet, weak singlet, electric charge -1/3 e. Conjugate: `xbar`.
- `y` (Y), vector, colour antitriplet, weak singlet, electric charge -2/3 e. Conjugate: `ybar`.
- Enabled decay operators: `D(X) X Y†` = `0.1`, `Q^2 X` = `0.01`, `X dc† uc†` = `0.1`.
- The new quark couplings are restricted to the first generation. Intermediate Standard Model resonances can produce other flavours.

## Topology search vocabulary

Counts refer to outgoing partons before showering, hadronization, jet clustering and selection. Tops remain terminal. Resolved jets, merged jets and tagging efficiencies must be checked in each analysis.

4 structural families. Every family has a signed example. Examples with calculated rates are ordered by the leading individual σ × BR. Each history retains its flavours in the ranked CSV. Rates from different histories are not added.

### Single dijet resonance (2 histories)

2 jet-producing partons. One produced parent has two terminal jet-producing daughters.

- Search terms: dijet resonance, two-jet invariant mass, qq dijet resonance.
- A direct decay of a new resonance has a qq parton pair, including charge conjugates.
- Example: `p p > xbar` · `xbar → (d u)` · terminals `d u`.
- ID `H12455c75e55f162d8d79d01ea3c930d24256048cce89223371be160ac227ce25` · cascade BR 1 · σ × BR 21.95 pb ± 0.072779 pb (integration error).

### Pair-produced dijet resonances (1 history)

4 jet-producing partons. Two directly produced parents of the same species each have a two-parton decay.

- Search terms: pair-produced dijet resonances, paired dijet mass, four-jet final state, qq dijet resonance.
- A direct decay of a new resonance has a qq parton pair, including charge conjugates.
- Example: `p p > xbar x` · `xbar → (d u); x → (u~ d~)` · terminals `u~ d~ d u`.
- ID `H781e04bcf1712b49d3422bc5241cfc0dc3cc00b5c1a9a38de9dd3be2b0b5eeef` · cascade BR 1 · σ × BR 1.42384 pb ± 0.00583826 pb (integration error).

### Pair-produced cascade (1 history)

8 jet-producing partons. Two directly produced parents of the same species feed the multijet final state.

- Search terms: pair-produced multijet resonances, hadronic cascade, qq dijet resonance, dijet subresonance in a cascade.
- A direct decay of a new resonance has a qq parton pair, including charge conjugates.
- A dijet decay occurs below a production root.
- Example: `p p > y ybar` · `y → (x → (u~ d~) x → (u~ d~)); ybar → (xbar → (d u) xbar → (d u))` · terminals `u~ u~ d~ d~ d d u u`.
- ID `H7fb85a65841941548372245a712bbcd898b084662ae3dab94aa405fd2a921eb9` · cascade BR 1 · σ × BR 0.0443764 pb ± 0.000254702 pb (integration error).

### Associated production with hadronic decays (2 histories)

6 jet-producing partons. Two different new species occur at the production roots.

- Search terms: associated production, hadronic resonance cascade, qq dijet resonance, dijet subresonance in a cascade.
- A direct decay of a new resonance has a qq parton pair, including charge conjugates.
- A dijet decay occurs below a production root.
- Example: `p p > x ybar` · `x → (u~ d~); ybar → (xbar → (d u) xbar → (d u))` · terminals `u~ d~ d d u u`.
- ID `H04a20fbc3785e9c5a5900c6b2d1c38204e49f1daaffbd5611171789500becb96` · cascade BR 1 · σ × BR 3.101e-05 pb ± 1.9401e-07 pb (integration error).

## Model-name search vocabulary


### Descriptive names supported by the model

- **colour-antitriplet vector** — The model specifies this colour representation and spin for y.
- **colour-triplet scalar** — The model specifies this colour representation and spin for x.
- **scalar diquark** — A colour-triplet or sextet scalar decays directly to two quarks or two antiquarks. Example: `p p > xbar`, `xbar → (d u)` (`H12455c75e55f162d8d79d01ea3c930d24256048cce89223371be160ac227ce25`).

### Simplified-model analogies

- **pair-produced RPV squarks decaying to dijets** — R-parity-violating squark searches consider a similar pair of coloured scalars. Here the produced particles are conjugate triplets and each decays to two quarks or two antiquarks. Check the charges and flavours in the analysis. Example: `p p > xbar x`, `xbar → (d u); x → (u~ d~)` (`H781e04bcf1712b49d3422bc5241cfc0dc3cc00b5c1a9a38de9dd3be2b0b5eeef`).

## Benchmark details for the coverage check

- `x`: mass 400 GeV, width 0.0803732 GeV, Γ/m 0.000200933, proper decay length cτ 2.45513e-12 mm.
- `y`: mass 1000 GeV, width 0.0143239 GeV, Γ/m 1.43239e-05, proper decay length cτ 1.3776e-11 mm.
- For the Y → X X cascade (including conjugates), mX/mY = 0.4.
- Tree-level production with nn23lo1, dynamical scale choice 3. Decays through 2 bodies. Loop-induced production and higher-body decays can be missing.
- Individual histories can overlap. Width truncation and the hadronic filter can omit probability. Calculated production rates are parton-level predictions before detector acceptance and efficiency.

## Prompt for a CMS literature review

Use this whole brief as input to a web-enabled literature search. Find CMS proton–proton searches that could cover the signals above. Return a shortlist of analyses and their applicability.

1. Run two independent searches from the start. In the first, combine the topology vocabulary with CMS, jet multiplicity, resonance pairing, flavour and substructure. In the second, use the descriptive model names and each qualified simplified-model analogy. Search each term even if the other search returns no match. Record which query found each analysis. Leave benchmark masses out of both first passes.
2. Verify candidates in CMS public results and the paper or CMS Physics Analysis Summary. Cross-check identifiers with INSPIRE and look for official HEPData or CMS auxiliary material. Distinguish preliminary and published versions and deduplicate them using the CMS analysis ID. Never invent citations.
3. After discovery, compare collider energy, luminosity, resolved/boosted object definitions, triggers, flavour or missing-momentum requirements, mass ranges and ratios, widths, decay lengths and stated efficiencies. Give one row per analysis with CMS ID, citation and primary link, matching history IDs or family, search route, selection, relevant figure/table, scope of coverage and any recast inputs still needed. Mark each as direct topology match, analogy only, or incompatible. Explain the reason. If evidence is unavailable, say so.
4. Keep the package benchmark separate from the experimental model. A shared jet count or a proxy name does not establish an exclusion. Do not quote a bound for this model without a justified acceptance and efficiency comparison and a matching limit definition.

[Run report](report.html) · [All ranked histories and signed final states](exports/b101df3a8fe37d3198951324/ranking.csv)
