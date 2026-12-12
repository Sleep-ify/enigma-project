# Simplified Enigma I Simulator

## 1. About the Project

This project is a simplified version of the Enigma I machine used during World War II. It is written in Python and allows users to encrypt messages using rotors, a reflector, and a plugboard.

The main purpose of this project is to understand how the Enigma machine works and how the different parts work together to encrypt a message.

## 2. Files

- `enigma.py` – the Enigma simulator
- `test_enigma_public_simplified.py` – the public reference tests (provided)
- `test_enigma_student.py` – my own tests

## 3. Requirements

- Python 3.10 or newer
- No extra libraries or third-party packages are needed.

## 4. How to Run

1. Open a terminal in the folder where `enigma.py` is saved.
2. Run the program using:

```bash
python enigma.py
```

3. Enter the starting rotor positions. The default position is `AAA`.
4. Enter plugboard pairs if needed, for example `AB CD`. Leave it empty if you do not want to use any pairs.
5. Enter the message you want to encrypt.

The program will show the encrypted message and the final rotor positions.

**To decrypt**, run the program again with the same starting windows and plugboard pairs, and enter the ciphertext as the message. Because Enigma is reciprocal, the original message comes back.

## 5. Example

```text
Starting windows [AAA]: AAA
Plugboard pairs (e.g. AB CD):
Message: HELLOWORLD
Output: ILBDAAMTAZ
Final windows: AAK
```

## 6. How the Program Works

The program uses four main classes:

- **Plugboard:** Swaps letters based on the pairs entered by the user. Each letter can only be used once.
- **Rotor:** Handles the letter conversion using its wiring. It can move forward and has a notch that controls when the other rotors move.
- **Reflector:** Changes the signal direction by connecting each letter to another letter.
- **EnigmaMachine:** Connects all the parts together and controls the rotor movement and encryption process.

When encrypting a letter, the rotors move first. The signal then passes through the plugboard, the three rotors, the reflector, and back through the rotors and plugboard to produce the final letter.

## 7. Project Limitations

This is a simplified Enigma I simulator, so it does not include every feature of the original machine.

- All ring settings are fixed at A.
- Only rotors I, II, and III are included.
- Only reflector B is included.
- The program supports up to 10 plugboard pairs.
- Spaces, numbers, and other non-letter characters are ignored and do not move the rotors.
- It does not include the original machine's full daily settings or historical operating procedures.

## 8. Testing

Run all the tests using:

```bash
python -m unittest test_enigma_public_simplified test_enigma_student -v
```

The program can be checked using the reference test messages:

| Input | Expected Output |
|---|---|
| AAAAA | BDZGO |
| HELLOWORLD | ILBDAAMTAZ |

Other tests check invalid plugboard pairs, rotor positions, forward and backward conversion, rotor double-stepping, and encryption/decryption.

These tests help make sure that each part works correctly and that the machine produces the expected results.