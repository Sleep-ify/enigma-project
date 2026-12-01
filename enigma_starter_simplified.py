"""Student starter: simplified Enigma I simulator (all rings fixed at A).

Implement TODO 1-8. Do not add ring-setting controls for Phase 1.
No third-party packages required; Python 3.10+.
"""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ROTOR_SPECS = {
    "I": ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
    "II": ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
}
REFLECTOR_B = "YRUHQSLDPXNGOKMIEBFZCWVJAT"


def _index(letter):
    """Convert uppercase A-Z to 0..25; reject invalid input."""
    if not isinstance(letter, str) or len(letter) != 1 or letter not in ALPHABET:
        raise ValueError("Expected one uppercase letter A-Z")
    return ord(letter) - ord("A")


def _permutation(wiring):
    """Check a 26-letter permutation and return its integer mapping."""
    if not isinstance(wiring, str) or len(wiring) != 26 or set(wiring) != set(ALPHABET):
        raise ValueError("Wiring must be a permutation of A-Z")
    return tuple(_index(letter) for letter in wiring)


class Plugboard:
    """Swaps up to 10 distinct letter pairs, such as AB and CD."""

    def __init__(self, pairs=()):
        # TODO 1: Create _mapping and _pairs, as immutable tuples.
        # Validate that each pair has distinct A-Z letters, no letter is
        # used twice, and there are at most 10 pairs.
        raise NotImplementedError("TODO 1: Plugboard.__init__")

    @property
    def pairs(self):
        # TODO 1: Return an immutable list of normalized pairs.
        raise NotImplementedError("TODO 1: Plugboard.pairs")

    def swap(self, signal):
        # TODO 1: Given integer 0..25, return the corresponding output.
        raise NotImplementedError("TODO 1: Plugboard.swap")


class Rotor:
    """Wired rotor with a changing position; all ring settings fixed at A."""

    def __init__(self, name, wiring, notch, position="A"):
        self._name = name
        self._forward = _permutation(wiring)
        inverse = [0] * 26
        for i, output in enumerate(self._forward):
            inverse[output] = i
        self._reverse = tuple(inverse)
        self._notch = _index(notch)
        self._position = 0
        self.position = position  # Calls the setter from TODO 2.

    @property
    def name(self):
        return self._name

    @property
    def position(self):
        # TODO 2: Return visible window letter, e.g., 'D'.
        raise NotImplementedError("TODO 2: Rotor.position getter")

    @position.setter
    def position(self, letter):
        # TODO 2: Validate one A-Z letter (accept lowercase too), and store
        # its index in self._position. Reject nonstrings and invalid letters.
        raise NotImplementedError("TODO 2: Rotor.position setter")

    @property
    def at_notch(self):
        # TODO 3: Return True if visible window equals the notch letter.
        raise NotImplementedError("TODO 3: Rotor.at_notch")

    def advance(self):
        # TODO 3: Move forward once, wrapping Z to A.
        raise NotImplementedError("TODO 3: Rotor.advance")

    def forward(self, signal):
        # TODO 4: offset = self._position (ring is fixed at A).
        # Apply forward permutation at (signal+offset)%26; subtract offset.
        raise NotImplementedError("TODO 4: Rotor.forward")

    def backward(self, signal):
        # TODO 4: Same formula, using self._reverse for inverse traversal.
        raise NotImplementedError("TODO 4: Rotor.backward")


class Reflector:
    """Fixed, reciprocal wiring with no letter connected to itself."""

    def __init__(self, wiring):
        # TODO 5: Build self._mapping using _permutation(wiring).
        # Reject any map with map[i] == i or map[map[i]] != i.
        raise NotImplementedError("TODO 5: Reflector.__init__")

    def reflect(self, signal):
        # TODO 5: Return the mapped integer (0..25).
        raise NotImplementedError("TODO 5: Reflector.reflect")


class EnigmaMachine:
    """Coordinates left, middle, and right rotors, reflector, plugboard."""

    def __init__(self, left, middle, right, reflector, plugboard):
        # TODO 6: Reject duplicate rotor names and store each component.
        raise NotImplementedError("TODO 6: EnigmaMachine.__init__")

    @property
    def positions(self):
        # TODO 6: Return L-M-R window letters, for example 'ADU'.
        raise NotImplementedError("TODO 6: EnigmaMachine.positions")

    def set_positions(self, letters):
        # TODO 6: Validate all three letters FIRST, then reset positions.
        raise NotImplementedError("TODO 6: EnigmaMachine.set_positions")

    def _step_rotors(self):
        # TODO 7: Check middle and right notch states BEFORE movement.
        # Right moves always; middle moves if right OR middle is at its
        # notch; left moves if middle is at its notch.
        raise NotImplementedError("TODO 7: EnigmaMachine._step_rotors")

    def encipher_letter(self, letter):
        # TODO 8: Convert to index; step BEFORE electrical traversal;
        # plugboard -> right/middle/left forward -> reflector ->
        # left/middle/right backward -> plugboard -> letter.
        raise NotImplementedError("TODO 8: EnigmaMachine.encipher_letter")

    def process_text(self, message):
        # TODO 8: Process uppercase A-Z; drop other characters without
        # advancing the rotors. Return a ciphertext string.
        raise NotImplementedError("TODO 8: EnigmaMachine.process_text")


def make_machine(positions="AAA", pairs=(), order=("I", "II", "III")):
    """Provided factory: construct the 4 classes using historical wirings."""
    if not isinstance(order, (tuple, list)) or len(order) != 3 or len(set(order)) != 3:
        raise ValueError("Order must specify three distinct rotor names")
    if not isinstance(positions, str) or len(positions) != 3:
        raise ValueError("Starting windows must be three letters")
    positions = positions.upper()
    for letter in positions:
        _index(letter)
    rotors = []
    for name, letter in zip(order, positions):
        if name not in ROTOR_SPECS:
            raise ValueError(f"Unknown rotor: {name}")
        wiring, notch = ROTOR_SPECS[name]
        rotors.append(Rotor(name, wiring, notch, position=letter))
    return EnigmaMachine(*rotors, Reflector(REFLECTOR_B), Plugboard(pairs))


def main():
    print("Enigma I text simulator (simplified: all rings fixed at A)")
    positions = input("Starting windows [AAA]: ").strip().upper() or "AAA"
    pairs = input("Plugboard pairs (e.g. AB CD): ").strip().upper().split()
    try:
        machine = make_machine(positions=positions, pairs=pairs)
        message = input("Message: ")
        print("Output:", machine.process_text(message))
        print("Final windows:", machine.positions)
    except ValueError as error:
        print("Invalid configuration:", error)


if __name__ == "__main__":
    main()
