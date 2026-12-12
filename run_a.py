from bombe_starter_simplified import BombeSimulator

attack = BombeSimulator('CLLRHUOGSYSDBJNMEBPBEVSGHYBSB', 'WETTERVORHERSAGE')
order = [('I', 'II', 'III')]

print('B2.1 offsets:', attack.alignments())
print('B2.2 offset 0:', attack.search_no_plugboard(orders=order, offsets=[0]))
print('B2.3 all offsets:', attack.search_no_plugboard(orders=order))
import time
start = time.perf_counter()
attack.search_no_plugboard(orders=order)
print('B3.3 time:', round(time.perf_counter() - start, 2), 'seconds')

from enigma_starter_simplified import make_machine
print('B2.4 plaintext:', make_machine(positions='MCK').process_text('CLLRHUOGSYSDBJNMEBPBEVSGHYBSB'))