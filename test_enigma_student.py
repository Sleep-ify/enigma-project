"""My own tests for the simplified Enigma simulator."""

import unittest

from enigma import Plugboard, Rotor, make_machine, ROTOR_SPECS


class TestEnigmaStudent(unittest.TestCase):

    def test_invalid_plugboard_overlap(self):
        """A letter cannot be used in two pairs."""
        with self.assertRaises(ValueError):
            Plugboard(["AB", "BC"])

    def test_invalid_rotor_position(self):
        """A rotor position must be a letter A-Z."""
        wiring, notch = ROTOR_SPECS["I"]
        rotor = Rotor("I", wiring, notch)
        with self.assertRaises(ValueError):
            rotor.position = "1"

    def test_forward_backward_inverse(self):
        """backward(forward(x)) must give back x."""
        wiring, notch = ROTOR_SPECS["I"]
        rotor = Rotor("I", wiring, notch, position="D")
        for x in range(26):
            self.assertEqual(rotor.backward(rotor.forward(x)), x)

    def test_double_step(self):
        """ADU -> ADV -> AEW -> BFX."""
        machine = make_machine(positions="ADU")
        for expected in ("ADV", "AEW", "BFX"):
            machine.encipher_letter("A")
            self.assertEqual(machine.positions, expected)

    def test_nonletters_ignored(self):
        """Spaces and punctuation are skipped and do not move the rotors."""
        a = make_machine().process_text("HELLO WORLD!")
        b = make_machine().process_text("HELLOWORLD")
        self.assertEqual(a, b)

    def test_round_trip_with_plugboard(self):
        """Decrypting with a fresh machine gives the original message."""
        settings = dict(positions="MCK", pairs=("AB", "CD", "EF"))
        ciphertext = make_machine(**settings).process_text("ATTACK")
        plaintext = make_machine(**settings).process_text(ciphertext)
        self.assertEqual(plaintext, "ATTACK")


if __name__ == "__main__":
    unittest.main()