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
        """Return the plugboard pairs as a tuple."""
        return self._pairs

    def swap(self, signal):
        """Return the partner of signal, or signal itself if it is not paired."""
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
        """Return the rotor's name."""
        return self._name

    @property
    def position(self):
        """Return the current rotor position as a letter."""
        return ALPHABET[self._position]

    @position.setter
    def position(self, letter):
        """Set the rotor position after checking the letter is valid."""
        if not isinstance(letter, str):
            raise ValueError("Expected one uppercase letter A-Z")
        self._position = _index(letter.upper())

    @property
    def at_notch(self):
        """Return whether the rotor is currently at its notch."""
        return self._position == self._notch

    def advance(self):
        """Move the rotor forward by one position, wrapping from Z to A."""
        self._position = (self._position + 1) % 26

    def forward(self, signal):
        """Pass the signal through the rotor in the forward direction."""
        offset = self._position
        return (self._forward[(signal + offset) % 26] - offset) % 26

    def backward(self, signal):
        """Pass the signal through the rotor in the backward direction."""
        offset = self._position
        return (self._reverse[(signal + offset) % 26] - offset) % 26


class Reflector:
    """Fixed, reciprocal wiring with no letter connected to itself."""

    def __init__(self, wiring):
        mapping = _permutation(wiring)
        for i in range(26):
            if mapping[i] == i or mapping[mapping[i]] != i:
                raise ValueError("Reflector must pair different contacts reciprocally")
        self._mapping = mapping

    def reflect(self, signal):
        """Return the reflected signal number."""
        return self._mapping[signal]


class EnigmaMachine:
    """Coordinates left, middle, and right rotors, reflector, plugboard."""

    def __init__(self, left, middle, right, reflector, plugboard):
        names = [left.name, middle.name, right.name]
        if len(set(names)) != 3:
            raise ValueError("Rotor names must be distinct")
        self._left = left
        self._middle = middle
        self._right = right
        self._reflector = reflector
        self._plugboard = plugboard

    @property
    def positions(self):
        """Return the current positions of all three rotors, e.g. 'ADU'."""
        return self._left.position + self._middle.position + self._right.position

    def set_positions(self, letters):
        """Validate and reset all three rotor positions."""
        if not isinstance(letters, str) or len(letters) != 3:
            raise ValueError("Starting windows must be three letters")
        letters = letters.upper()
        for letter in letters:
            _index(letter)
        self._left.position = letters[0]
        self._middle.position = letters[1]
        self._right.position = letters[2]

    def _step_rotors(self):
        right_at_notch = self._right.at_notch
        middle_at_notch = self._middle.at_notch
        if middle_at_notch:
            self._left.advance()
        if right_at_notch or middle_at_notch:
            self._middle.advance()
        self._right.advance()

    def encipher_letter(self, letter):
        """Advance the rotors and encrypt one letter."""
        signal = _index(letter.upper())
        self._step_rotors()
        signal = self._plugboard.swap(signal)
        signal = self._right.forward(signal)
        signal = self._middle.forward(signal)
        signal = self._left.forward(signal)
        signal = self._reflector.reflect(signal)
        signal = self._left.backward(signal)
        signal = self._middle.backward(signal)
        signal = self._right.backward(signal)
        signal = self._plugboard.swap(signal)
        return ALPHABET[signal]

    def process_text(self, message):
        """Encrypt the text while ignoring non-letter characters."""
        result = ""
        for ch in message.upper():
            if ch in ALPHABET:
                result += self.encipher_letter(ch)
        return result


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