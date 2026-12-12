"""My own tests for the Phase 2 Bombe simulator."""

import unittest

from bombe_starter_simplified import BombeSimulator, CribMenu

INTERCEPT_A = 'CLLRHUOGSYSDBJNMEBPBEVSGHYBSB'
INTERCEPT_B = 'PBFOFEPATRCLANWUMDYLLECSCMBTU'
CRIB = 'WETTERVORHERSAGE'
ORDER = ('I', 'II', 'III')


class TestBombeStudent(unittest.TestCase):

    def test_invalid_crib_offset_rejected(self):
        """A crib offset with a self-encryption collision must be rejected."""
        with self.assertRaises(ValueError):
            CribMenu('QAXD', 'AB', 1)

    def test_empty_crib_rejected(self):
        """A crib with no letters is invalid."""
        with self.assertRaises(ValueError):
            BombeSimulator(INTERCEPT_A, '123!')

    def test_contradiction_rejected(self):
        """A wrong plugboard guess leads to a contradiction (ValueError)."""
        attack = BombeSimulator(INTERCEPT_B, CRIB)
        with self.assertRaises(ValueError):
            attack.propagate(attack.menu(0), ORDER, 'PRA', 'E', 'A')

    def test_short_crib_gives_nonunique_candidates(self):
        """A 2-letter crib lets many wrong keys survive (false positives)."""
        attack = BombeSimulator(INTERCEPT_A, 'WE')
        matches = attack.search_no_plugboard(orders=[ORDER], offsets=[0])
        self.assertGreater(len(matches), 1)


if __name__ == '__main__':
    unittest.main()