"""Check per-game selection, route isolation, and legacy-book compatibility."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from test.books import test_operational_shin_book as operational

ROOT = Path(__file__).resolve().parents[2]


class ShinBookRouteSelectionTest(unittest.TestCase):
    def setUp(self):
        self.helper = operational.OperationalBookTest()
        self.entries = {e['id']: e for e in self.helper.entries()}
        self.root = self.entries['black_low_formation_silver38']['moves']

    def test_usi_game_selection_reload_and_fallback(self):
        e = self.helper.engine(route=None)
        try:
            e.new_game()
            route = e.wait_for('info string ShinBook route: ', 30).split()[-1]
            expected = '3i3h' if route == 'hineri' else '7g7f'
            other = ('black_pawn76_right_king_exchange_silver38' if route == 'hineri'
                     else 'black_low_formation_king39')
            self.assertEqual(e.choose_move(self.entries[other]['moves'], 1, 30)[2],
                             'search')
            chosen, _, source = e.choose_move(self.root, 1, 30)
            self.assertEqual(source, 'dedicated_book')
            self.assertIn(chosen, ('7g7f', '3i3h'))
            self.assertEqual(chosen, expected)
            e.send('isready')
            e.wait_for('readyok', 30)
            transposed = self.root.copy()
            transposed[1], transposed[3] = transposed[3], transposed[1]
            for moves in (self.root, transposed, self.root):
                self.assertEqual(e.choose_move(moves, 1, 30)[::2],
                                 (chosen, 'dedicated_book'))
            for route, expected, other in [
                    ('hineri', '3i3h', 'black_pawn76_right_king_exchange_silver38'),
                    ('right_king', '7g7f', 'black_low_formation_king39')]:
                self.helper.select_route(e, route)
                self.assertEqual(e.choose_move(self.root, 1, 30)[::2],
                                 (expected, 'dedicated_book'))
                self.assertEqual(e.choose_move(self.entries[other]['moves'], 1, 30)[2],
                                 'search')
            # A fresh game can still enter either route, without forcing a switch.
            e.new_game()
            self.assertIn(e.choose_move(self.root, 1, 30)[0], ('7g7f', '3i3h'))
        finally:
            e.close()
        for own, limit in ((False, 52), (True, 10)):
            e = self.helper.engine(own=own, max_ply=limit, route=None)
            try:
                self.assertEqual(e.choose_move(self.root, 1, 30)[2], 'search')
            finally:
                e.close()

    def test_seeded_native_route_selection(self):
        binary = ROOT / 'results/shin-book-tools/native-test'
        if not binary.is_file():
            self.skipTest('make shin-book-test first')
        transposed = self.root.copy()
        transposed[1], transposed[3] = transposed[3], transposed[1]
        fixtures = [('root', self.root)]
        for name in ('black_pawn76_right_king_exchange_silver38',
                     'black_low_formation_king39', 'base_silver42'):
            entry = self.entries[name]
            fixtures.append((entry['book_move'], entry['moves']))
        fixtures.append(('root', transposed))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'fixtures.txt'
            path.write_text(''.join(move + ' ' + ' '.join(moves) + '\n'
                                    for move, moves in fixtures))
            result = subprocess.run([str(binary), str(operational.builder.OUTPUT), str(path)],
                                    capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('PASS 1000 games', result.stdout)
