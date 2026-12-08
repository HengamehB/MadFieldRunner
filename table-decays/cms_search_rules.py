"""Translate saved PDG decay trees into CMS search language, without detector inference."""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256


RULES_VERSION = 'cms-search-rules-v1'

# The vocabulary is editorial. The predicates in classify_history provide the
# evidence for each term. Masses, branch probabilities and rates are irrelevant
# to these names and are supplied separately by the brief.
TOPOLOGIES = {
    'dijet': ('Single dijet resonance', ('dijet resonance', 'two-jet invariant mass')),
    'resonant_pair': ('Heavy resonance decaying to two dijet resonances',
                      ('resonant production of paired dijet resonances', 'four-jet resonance', 'dijet mass pairing')),
    'pair': ('Pair-produced dijet resonances',
             ('pair-produced dijet resonances', 'paired dijet mass', 'four-jet final state')),
    'trijet': ('Single three-parton resonance', ('three-jet resonance', 'trijet invariant mass')),
    'paired_trijet': ('Pair-produced three-parton resonances', ('pair-produced three-jet resonances', 'six-jet final state')),
    'pair_cascade': ('Pair-produced cascade', ('pair-produced multijet resonances', 'hadronic cascade')),
    'associated': ('Associated production with hadronic decays', ('associated production', 'hadronic resonance cascade')),
    'cascade': ('Single hadronic cascade', ('hadronic resonance cascade', 'multijet resonance')),
    'top': ('Terminal-top signature', ('top quark final state',)),
    'other': ('Other parton-level topology', ()),
}

# Keep descriptive names and topology analogies in separate vocabularies so a
# borrowed interpretation can be distinguished from measured model details.
MODEL_TERMS = {
    'scalar_qq': ('scalar diquark', 'A colour-triplet or sextet scalar decays directly to two quarks or two antiquarks.'),
    'heavy_diquark': ('heavy diquark decaying to paired dijet resonances',
                      'The scalar four-parton parent also has a recorded direct decay to two quarks or two antiquarks.'),
}
ANALOGIES = {
    'rpv_squark': ('pair-produced RPV squarks decaying to dijets',
                   'R-parity-violating squark searches consider a similar pair of coloured scalars. Here the produced particles are conjugate triplets and each decays to two quarks or two antiquarks. Check the charges and flavours in the analysis.'),
    'rpv_squark_top': ('RPV squark pair decays with top quarks',
                       'Conjugate colour-triplet scalars each decay to two quarks or two antiquarks, including top flavour. Compare the experimental top-decay selection.'),
    'gluino': ('RPV gluino three-quark decay',
               'A colour-octet spin-1/2 state yields three quarks or three antiquarks on its own branch. Compare its charge and production mechanism with the gluino interpretation.'),
}


@dataclass(frozen=True)
class SearchSignature:
    key: str
    family: str
    description: str
    terms: tuple
    reasons: tuple
    analogies: tuple
    counts: tuple
    model_terms: tuple


_CATEGORIES = ('light quarks', 'charm quarks', 'bottom quarks', 'tops', 'gluons', 'other terminals')
_JETS = ('light quarks', 'charm quarks', 'bottom quarks', 'gluons')
_SM_RESONANCES = {6: 'top', 23: 'Z', 24: 'W', 25: 'Higgs'}


def _category(pdg):
    absolute = abs(pdg)
    if absolute in (1, 2, 3):
        return 'light quarks'
    return {4: 'charm quarks', 5: 'bottom quarks', 6: 'tops', 21: 'gluons'}.get(absolute, 'other terminals')


def _same_sign_quarks(pdgs):
    return (len(pdgs) == 2 and all(1 <= abs(pdg) <= 6 for pdg in pdgs)
            and (pdgs[0] > 0) == (pdgs[1] > 0))


def _scalar_diquark(particle):
    return (particle.get('is_new') and particle.get('spin') == 1
            and abs(particle.get('color') or 0) in (3, 6))


def model_search_terms(particles, diquark_pdgs=()):
    """Mass-independent model names justified by a particle record or measured decay."""
    colours = {3: 'triplet', -3: 'antitriplet', 6: 'sextet', -6: 'antisextet', 8: 'octet'}
    spins = {1: 'scalar', 2: 'fermion', 3: 'vector'}
    result = []
    for species in sorted({abs(pdg) for pdg, item in particles.items() if item.get('is_new')}):
        choices = [particles[n] for n in (species, -species) if n in particles]
        # Some declared antitriplets are the negative-PDG representative while
        # their conjugates have positive PDG. Identify the declared field by name.
        declared = next((p for p in choices if p.get('role') and
                         p['role'].casefold() == str(p.get('name', '')).casefold()), None)
        particle = declared or choices[0]
        colour, spin = colours.get(particle.get('color')), spins.get(particle.get('spin'))
        name = particle.get('name') or particle.get('role') or str(species)
        if declared is None and len(choices) == 2 and abs(particle.get('color') or 0) in (3, 6):
            colour = '/'.join((colours[abs(particle['color'])], colours[-abs(particle['color'])]))
            name = 'the particle and its conjugate'
        if colour and spin:
            result.append((f'colour-{colour} {spin}', f'The model specifies this colour representation and spin for {name}.'))
        if _scalar_diquark(particle) and species in diquark_pdgs:
            result.append(('scalar diquark', f'{name} has a direct decay to two quarks or two antiquarks.'))
    return tuple(result)


def _digest(label, children):
    return sha256('|'.join((label, *sorted(children))).encode('utf-8')).hexdigest()


@dataclass
class _Branch:
    pdg: int
    particle: dict
    daughters: tuple
    counts: Counter
    quarks: int
    antiquarks: int
    direct_dijet: bool
    paired_dijets: bool
    dijet_modes: frozenset
    sm_parents: frozenset
    nested_dijets: bool
    analogies: frozenset
    key: str
    conjugate_key: str

    @property
    def jets(self):
        return sum(self.counts[k] for k in _JETS)

    @property
    def only_jets(self):
        return self.jets > 0 and not (self.counts['tops'] or self.counts['other terminals'])


def classify_history(roots, node_for_id, particles, diquark_pdgs=()):
    """Classify one structured forest. Particle spin follows UFO (2J+1).

    node_for_id returns a saved node with pdg and child IDs. An optional
    diquark_pdgs set identifies parents with independent evidence of a qq mode.
    Keys fold light flavours and entire charge-conjugate histories, preserving
    sign relationships, intermediate species, branching and heavy flavour.
    """
    def particle_for(pdg):
        return particles.get(pdg, particles.get(abs(pdg), {}))

    visiting = set()

    @lru_cache(maxsize=512)
    def visit(node_id):
        if node_id in visiting:
            raise ValueError('Cycle in saved history DAG')
        visiting.add(node_id)
        node = node_for_id(node_id)
        pdg = int(node['pdg'])
        particle = particle_for(pdg)
        children = tuple(visit(i) for i in node['children'])
        visiting.remove(node_id)
        daughters = tuple(child.pdg for child in children)
        counts = Counter()
        for child in children:
            counts.update(child.counts)
        if not children:
            counts[_category(pdg)] += 1
        quarks = sum(c.quarks for c in children) if children else int(1 <= pdg <= 6)
        antiquarks = sum(c.antiquarks for c in children) if children else int(-6 <= pdg <= -1)
        new = particle.get('is_new', False)
        direct = new and len(children) == 2 and all(not c.daughters and _category(c.pdg) in _JETS for c in children)
        nested = any(c.direct_dijet or c.nested_dijets for c in children)
        dijet_modes = set().union(*(c.dijet_modes for c in children))
        if direct:
            gluons = sum(abs(i) == 21 for i in daughters)
            if gluons:
                dijet_modes.add('gg' if gluons == 2 else 'qg')
            else:
                dijet_modes.add('qq' if _same_sign_quarks(daughters) else 'quark–antiquark')
        paired = (new and len(children) == 2 and all(c.direct_dijet for c in children)
                  and abs(daughters[0]) == abs(daughters[1]))
        analogies = set().union(*(c.analogies for c in children))
        if _scalar_diquark(particle):
            if _same_sign_quarks(daughters):
                analogies.add('scalar_qq')
            if paired and abs(pdg) in diquark_pdgs:
                analogies.add('heavy_diquark')
        if (new and particle.get('spin') == 2 and abs(particle.get('color') or 0) == 8
                and max(quarks, antiquarks) == 3 and counts.total() == 3):
            analogies.add('gluino')
        sm_parents = set().union(*(c.sm_parents for c in children))
        if children and abs(pdg) in _SM_RESONANCES:
            sm_parents.add(abs(pdg))
        # Two signed canonical hashes avoid expanding a repeated subtree. Choose
        # the overall sign only after joining roots, so relative signs survive.
        label = 'light' if abs(pdg) in (1, 2, 3) else str(abs(pdg))
        self_conjugate = (particle.get('anti_pdg') == pdg or abs(pdg) in (21, 22, 23, 25))
        conjugate = pdg if self_conjugate else -pdg
        def key(signed, values):
            return _digest(('+' if signed >= 0 else '-') + label, values)

        return _Branch(pdg, particle, daughters, counts, quarks, antiquarks, direct, paired, frozenset(dijet_modes),
                       frozenset(sm_parents), nested, frozenset(analogies),
                       key(pdg, (c.key for c in children)), key(conjugate, (c.conjugate_key for c in children)))

    try:
        branches = tuple(visit(i) for i in roots)
    finally:
        visit.cache_clear()
    if not branches:
        raise ValueError('Empty saved history forest')
    counts = Counter()
    for branch in branches:
        counts.update(branch.counts)
    totals = tuple((k, counts[k]) for k in _CATEGORIES if counts[k])
    key = min(_digest('roots', (b.key for b in branches)), _digest('roots', (b.conjugate_key for b in branches)))
    first = branches[0]
    pair = (len(branches) == 2 and all(b.particle.get('is_new') for b in branches)
            and abs(first.pdg) == abs(branches[1].pdg))
    associated = len(branches) == 2 and all(b.particle.get('is_new') for b in branches) and not pair
    only_jets = all(b.only_jets for b in branches)
    single = len(branches) == 1 and first.particle.get('is_new')
    if single and first.direct_dijet:
        group, reason = 'dijet', 'One produced parent has two terminal jet-producing daughters.'
    elif single and first.paired_dijets:
        group, reason = 'resonant_pair', 'One produced parent contains two copies of the same daughter species, each with a two-parton decay.'
    elif pair and all(b.direct_dijet for b in branches):
        group, reason = 'pair', 'Two directly produced parents of the same species each have a two-parton decay.'
    elif counts['tops']:
        group, reason = 'top', 'The saved tree stops at each terminal top or antitop.'
    elif single and only_jets and first.jets == 3:
        group, reason = 'trijet', 'One parent yields three jet-producing partons.'
    elif pair and only_jets and all(b.jets == 3 for b in branches):
        group, reason = 'paired_trijet', 'Two directly produced parents of the same species each yield three jet-producing partons.'
    elif pair and only_jets:
        group, reason = 'pair_cascade', 'Two directly produced parents of the same species feed the multijet final state.'
    elif associated and only_jets:
        group, reason = 'associated', 'Two different new species occur at the production roots.'
    elif single and only_jets:
        group, reason = 'cascade', 'A single new-particle parent yields a hadronic cascade.'
    else:
        group, reason = 'other', 'Use the recorded production and decay tree as the search description.'
    family, vocabulary = TOPOLOGIES[group]
    terms, reasons = list(vocabulary), [reason]
    for mode in sorted(set().union(*(b.dijet_modes for b in branches))):
        terms.append(mode + ' dijet resonance')
        reasons.append(f'A direct decay of a new resonance has a {mode} parton pair, including charge conjugates.')
    if any(b.nested_dijets for b in branches) and group != 'resonant_pair':
        terms.append('dijet subresonance in a cascade')
        reasons.append('A dijet decay occurs below a production root.')
    sm_parents = set().union(*(b.sm_parents for b in branches))
    for pdg in sorted(sm_parents):
        name = _SM_RESONANCES[pdg]
        terms.append(f'{name} in a decay cascade')
        reasons.append(f'The tree contains a decaying {name}.')
    for category, term in [('charm quarks', 'charm jets'), ('bottom quarks', 'b jets')]:
        if counts[category]:
            terms.append(term)
            reasons.append(f'The tree contains terminal {category}.')
    jets = sum(counts[k] for k in _JETS)
    if counts['tops'] and jets:
        terms.append('top quarks with jets')
    description = f'{jets} jet-producing ' + ('parton' if jets == 1 else 'partons')
    if counts['tops']:
        description += f", {counts['tops']} terminal " + ('top or antitop' if counts['tops'] == 1 else 'tops/antitops')
    if counts['other terminals']:
        description += f", {counts['other terminals']} other terminal " + ('particle' if counts['other terminals'] == 1 else 'particles')
    description += '. ' + reason
    analogies = set().union(*(b.analogies for b in branches))
    if (pair and first.pdg == -branches[1].pdg and
            all(_scalar_diquark(b.particle) and abs(b.particle['color']) == 3 and _same_sign_quarks(b.daughters)
                for b in branches)):
        includes_top = any(6 in map(abs, b.daughters) for b in branches)
        analogies.add('rpv_squark_top' if includes_top else 'rpv_squark')
    return SearchSignature(key, family, description, tuple(terms), tuple(reasons),
                           tuple(ANALOGIES[k] for k in sorted(analogies & ANALOGIES.keys())), totals,
                           tuple(MODEL_TERMS[k] for k in sorted(analogies & MODEL_TERMS.keys())))
