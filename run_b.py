from bombe_starter_simplified import BombeSimulator, CandidateChecker

ct = 'PBFOFEPATRCLANWUMDYLLECSCMBTU'
crib = 'WETTERVORHERSAGE'
order = ('I', 'II', 'III')

attack = BombeSimulator(ct, crib)
menu = attack.menu(0)
print('C3.1 degrees:', menu.degrees())
print('C3.1 test letter:', menu.suggested_test_letter())

stops = attack.run_menu(menu, order, ['AAA', 'PRA', 'ZZZ'])
print('C3.4 number of stops:', len(stops))
for s in stops:
    print('  window', s['positions'], '| guess', s['guessed_partner'],
          '| pairs', s['pairs'], '| fixed', s['fixed'],
          '| checked', s['checked_edges'], '| unresolved', s['unresolved_edges'])

checker = CandidateChecker(ct, crib, 0)
for s in stops:
    print('D1.3', checker.check(order, s['positions'], s['pairs']))