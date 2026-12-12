"""Phase 2 STUDENT STARTER: simplified, Bombe-inspired Enigma cryptanalysis.

Uses the historical Enigma I rotor wirings and Phase 1's *simplified* model:
all rings fixed at A, three rotors I/II/III, Reflector B, correct double-stepping.

Important historical distinction: this is a SOFTWARE TEACHING MODEL, not an
accurate electrical/emulation model of a Turing-Welchman Bombe. In particular
its full-stepping rotor core and partial plugboard propagation are pedagogical
choices. A returned stop is a HYPOTHESIS, not a proven complete Enigma key.

Complete TODOs 1-7. This depends on your COMPLETED Phase 1 starter module.

Run public tests:
    python -m unittest -v test_bombe_public_simplified.py

Examples in docstrings describe expected results and may fail until TODOs
have been completed. Python 3.10+; standard library only.
"""
from __future__ import annotations

from collections import Counter
from itertools import permutations, product

from enigma_starter_simplified import (
    ALPHABET, ROTOR_SPECS, REFLECTOR_B,
    Rotor, Reflector, make_machine,
)


def normalize(text: str) -> str:
    """Uppercase and keep ASCII A-Z only.

    >>> normalize('Weather report: 06:30!')
    'WEATHERREPORT'
    """
    if not isinstance(text, str):
        raise ValueError('Expected text')
    return ''.join(c for c in text.upper() if c in ALPHABET)


def crib_alignments(ciphertext: str, crib: str) -> list[int]:
    """Return zero-based crib offsets without a same-letter collision.

    >>> crib_alignments('QAXD', 'AB')
    [0, 2]
    >>> crib_alignments('AXYZ', 'A')
    [1, 2, 3]
    """
    result = []
    for offset in range(len(ciphertext) - len(crib) + 1):
        ok = True
        for j in range(len(crib)):
            if crib[j] == ciphertext[offset + j]:
                ok = False
        if ok:
            result.append(offset)
    return result



class CribMenu:
    """A crib aligned against intercepted ciphertext, stored as letter edges.

    Each edge is (absolute_message_index, plaintext_letter, ciphertext_letter).
    The graph links plaintext and ciphertext letters, but edge labels preserve
    message position because each position has a DIFFERENT rotor permutation.

    >>> m = CribMenu('QAZB', 'HI', 1)
    >>> m.edges
    ((1, 'H', 'A'), (2, 'I', 'Z'))
    """
    def __init__(self, ciphertext: str, crib: str, offset: int):
        self._ciphertext = normalize(ciphertext)
        self._crib = normalize(crib)
        if not self._crib:
            raise ValueError('Crib must contain letters')
        if not isinstance(offset, int) or offset not in crib_alignments(self._ciphertext, self._crib):
            raise ValueError('Offset out of bounds or self-encryption collision')
        self._offset = offset
        self._edges = tuple((offset+j, p, c)
                            for j, (p, c) in enumerate(zip(self._crib, self._ciphertext[offset:offset+len(self._crib)])))

    @property
    def offset(self) -> int:
        return self._offset

    @property
    def edges(self) -> tuple[tuple[int, str, str], ...]:
        return self._edges

    @property
    def crib(self) -> str:
        return self._crib

    def degrees(self) -> dict[str, int]:
        """Count incident edges; a repeated letter may make a useful test letter."""
        counts = Counter()
        for index, p, c in self._edges:
            counts[p] += 1
            counts[c] += 1
        return dict(counts)

    def suggested_test_letter(self) -> str:
        """Choose a frequently occurring letter in the menu (ties alphabetical)."""
        deg = self.degrees()
        best = max(deg.values())
        candidates = [letter for letter in deg if deg[letter] == best]
        return min(candidates)


def _core_tables(order: tuple[str, str, str], positions: str, last_index: int) -> list[tuple[int, ...]]:
    """Compute electrical core permutation for *every* absolute message index.

    No plugboard. Rotor stepping occurs once BEFORE each table is sampled.
    It reuses Phase 1's public Rotor interface, not private machine fields.
    """
    w0, n0 = ROTOR_SPECS[order[0]]
    w1, n1 = ROTOR_SPECS[order[1]]
    w2, n2 = ROTOR_SPECS[order[2]]
    left = Rotor(order[0], w0, n0, position=positions[0])
    middle = Rotor(order[1], w1, n1, position=positions[1])
    right = Rotor(order[2], w2, n2, position=positions[2])
    reflector = Reflector(REFLECTOR_B)

    tables = []
    for i in range(last_index + 1):
        # Step BEFORE sampling (same order as Phase 1 _step_rotors).
        right_at_notch = right.at_notch
        middle_at_notch = middle.at_notch
        if middle_at_notch:
            left.advance()
        if right_at_notch or middle_at_notch:
            middle.advance()
        right.advance()

        table = []
        for x in range(26):
            signal = right.forward(x)
            signal = middle.forward(signal)
            signal = left.forward(signal)
            signal = reflector.reflect(signal)
            signal = left.backward(signal)
            signal = middle.backward(signal)
            signal = right.backward(signal)
            table.append(signal)
        tables.append(tuple(table))
    return tables


def _assign(mapping: dict[str, str], a: str, b: str) -> bool:
    """Try to extend an involution with a <-> b; raise on contradiction."""
    if mapping.get(a, b) != b or mapping.get(b, a) != a:
        raise ValueError('Contradictory plugboard assignment')
    changed = (a not in mapping or b not in mapping)
    mapping[a] = b
    mapping[b] = a
    return changed


def _pair_count(mapping: dict[str, str]) -> int:
    return sum(a < b for a, b in mapping.items())


class BombeSimulator:
    """Search rotor settings and propagate crib-derived plugboard constraints.

    Core search is exhaustive only when the plugboard is disabled. The
    Bombe-inspired method tests ONE guessed plugboard partner for a letter in
    the menu and propagates deductions; it does NOT search every still-unknown
    plugboard connection. Therefore 'stops' are *partial* hypotheses.
    """
    def __init__(self, ciphertext: str, crib: str):
        self._ciphertext = normalize(ciphertext)
        self._crib = normalize(crib)
        if not self._crib:
            raise ValueError('Crib must contain at least one letter')

    @property
    def ciphertext(self) -> str:
        return self._ciphertext

    @property
    def crib(self) -> str:
        return self._crib

    def alignments(self) -> list[int]:
        return crib_alignments(self._ciphertext, self._crib)

    def menu(self, offset: int) -> CribMenu:
        return CribMenu(self._ciphertext, self._crib, offset)

    def search_no_plugboard(self, orders=None, offsets=None, positions=None) -> list[tuple[tuple[str, str, str], str, int]]:
        """Exhaustive exact search for a DISABLED plugboard.

        Returns ALL matches as (order, initial windows, crib offset), sorted
        in order of exploration. Candidates can be nonunique for short cribs.

        >>> c = make_machine(positions='ABC').process_text('HELLOWORLD')
        >>> ('I', 'II', 'III'), 'ABC', 0  # doctest: +SKIP
        """
        if orders is None:
            orders = list(permutations(('I', 'II', 'III')))
        if positions is None:
            positions = [''.join(p) for p in product(ALPHABET, repeat=3)]
        if offsets is None:
            offsets = self.alignments()

        matches = []
        for order in orders:
            for windows in positions:
                for offset in offsets:
                    machine = make_machine(positions=windows, order=order, pairs=())
                    end = offset + len(self._crib)
                    decoded = machine.process_text(self._ciphertext[:end])
                    if decoded[offset:] == self._crib:
                        matches.append((tuple(order), windows, offset))
        return matches

    def propagate(self, menu: CribMenu, order: tuple[str, str, str], positions: str,
                  test_letter: str, guessed_partner: str, max_pairs: int = 10) -> dict:
        """Propagate one hypothesis S(test_letter)=guessed_partner across menu edges.

        At index i, S(C_i) = R_i(S(P_i)). A deduced S(x)=y *also* requires
        S(y)=x (reciprocal plugboard). Return partial mapping and checked-edge
        counts; raise ValueError for contradiction or too many pairs.

        An unvisited edge remains UNCHECKED; a success is a *possible* stop,
        not proof that a complete plugboard consistent with the crib exists.
        """
        tables = _core_tables(order, positions, menu.edges[-1][0])
        mapping = {}
        _assign(mapping, test_letter, guessed_partner)

        changed = True
        while changed:
            changed = False
            for i, p, c in menu.edges:
                if p in mapping:
                    out = ALPHABET[tables[i][ALPHABET.index(mapping[p])]]
                    if _assign(mapping, c, out):
                        changed = True
                if c in mapping:
                    out = ALPHABET[tables[i][ALPHABET.index(mapping[c])]]
                    if _assign(mapping, p, out):
                        changed = True
            if _pair_count(mapping) > max_pairs:
                raise ValueError('Too many plugboard pairs')

        checked = 0
        for i, p, c in menu.edges:
            if p in mapping and c in mapping:
                checked += 1

        pairs = []
        fixed = []
        for a in sorted(mapping):
            if mapping[a] == a:
                fixed.append(a)
            elif a < mapping[a]:
                pairs.append(a + mapping[a])

        return {
            'mapping': dict(mapping),
            'pairs': tuple(pairs),
            'fixed': tuple(fixed),
            'checked_edges': checked,
            'unresolved_edges': len(menu.edges) - checked,
        }

    def run_menu(self, menu: CribMenu, order: tuple[str, str, str],
                 positions_to_try, test_letter: str | None = None,
                 partners: str = ALPHABET, max_pairs: int = 10) -> list[dict]:
        """Generate partial Bombe-inspired stops for the supplied rotor candidates.

        Recommended initial exercise: supply 2-5 possible initial windows, NOT
        all 17,576. The optional partner list enables a classroom hypothesis.
        """
        if test_letter is None:
            test_letter = menu.suggested_test_letter()

        stops = []
        for windows in positions_to_try:
            for partner in partners:
                try:
                    result = self.propagate(menu, order, windows, test_letter,
                                            partner, max_pairs)
                except ValueError:
                    continue
                stop = {
                    'order': tuple(order),
                    'positions': windows,
                    'test_letter': test_letter,
                    'guessed_partner': partner,
                }
                stop.update(result)
                stops.append(stop)
        return stops


class CandidateChecker:
    """Verify FULL candidate configurations using the completed Phase 1 Enigma.

    A Bombe stop usually has only PARTIAL plugboard wiring; this checker
    requires a full hypothesized set of pairs before a conclusive crib test.
    """
    def __init__(self, ciphertext: str, crib: str, offset: int):
        self.menu = CribMenu(ciphertext, crib, offset)
        self._ciphertext = normalize(ciphertext)

    def check(self, order: tuple[str, str, str], positions: str, pairs=()) -> dict:
        machine = make_machine(positions=positions, pairs=pairs, order=order)
        plaintext = machine.process_text(self._ciphertext)
        start = self.menu.offset
        end = start + len(self.menu.crib)
        return {
            'matches_crib': plaintext[start:end] == self.menu.crib,
            'plaintext': plaintext,
            'order': tuple(order),
            'positions': positions,
            'pairs': tuple(pairs),
        }


def main():
    """Run the classroom exercise after completing the TODO methods."""
    ciphertext = 'CLLRHUOGSYSDBJNMEBPBEVSGHYBSB'
    attack = BombeSimulator(ciphertext, 'WETTERVORHERSAGE')
    print('Phase 2 classroom intercept (synthetic data)')
    print('Ciphertext:', ciphertext)
    print('Plausible alignments:', attack.alignments())
    print('Use search_no_plugboard to recover all matching rotor positions.')


if __name__ == '__main__':
    main()