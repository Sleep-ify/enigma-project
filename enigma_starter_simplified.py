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
        pairs = list(pairs)
        if len(pairs) > 10:
            raise ValueError("Plugboard letters must be distinct and unused")
        
        mapping = list(range(26))
        used = []
        clean_pairs = []

        for pair in pairs:
            pair = pair.upper()
            if len(pair) != 2 or pair[0] == pair[1]:
                raise ValueError("Plugboard letters must be distinct and unused")
            if pair[0] in used or pair[1] in used:
                raise ValueError("Plugboard letters must be distinct and unused")
            used.append(pair[0])
            used.append(pair[1])

            a = _index(pair[0])
            b = _index(pair[1])
            mapping[a] = b
            mapping[b] = a
            clean_pairs.append("".join(sorted(pair)))

        self._mapping = tuple(mapping)
        self._pairs = tuple(sorted(clean_pairs))

    @property
    def pairs(self):
        return self._pairs

    def swap(self, signal):
        return self._mapping[signal]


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
        return ALPHABET[self._position]

    @position.setter
    def position(self, letter):
        if not isinstance(letter, str):
            raise ValueError("Expected one uppercase letter A-Z")
        self._position = _index(letter.upper())

    @property
    def at_notch(self):
        return self._position ==  self._notch

    def advance(self):
        self._position = (self._position + 1) % 26
        
    def forward(self, signal):
        offset = self._position
        return (self._forward[(signal + offset) % 26] - offset) % 26

    def backward(self, signal):
        offset = self._position
        return (self._reverse[(signal + offset) % 26] - offset) % 26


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
    