"""Keep the reviewed hineri entries conditional and stop before development choices."""
import unittest

from test.books import test_operational_shin_book as operational


class BlackHineriFormationTest(unittest.TestCase):
    def setUp(self):
        self.helper = operational.OperationalBookTest()
        self.entries = {e['id']: e for e in self.helper.entries()}

    def test_reviewed_lines_and_transpositions(self):
        e = self.helper.engine(route='hineri')
        try:
            for key, plies in [
                    ('black_low_formation_rook26_after_silver42_exchange', (11, 13, 19)),
                    ('black_low_formation_rook26_after_silver42_king41', range(11, 16, 2)),
                    ('black_low_formation_pawn76_after_bishop42', range(11, 18, 2)),
                    ('black_low_formation_pawn76_after_pawn44', range(11, 18, 2)),
                    ('black_low_formation_pawn76_after_capture', range(11, 24, 2)),
                    ('black_hineri_early_exchange_rook26', (7, 11, 13, 15, 17)),
                    ('black_hineri_pawn74_capture_pawn34', range(11, 20, 2))]:
                entry = self.entries[key]
                moves = entry['moves'] + [entry['book_move']]
                for ply in plies:
                    self.assertEqual(e.choose_move(moves[:ply-1], 1, 30)[::2],
                                     (moves[ply-1], 'dedicated_book'))
                transposed = entry['moves'].copy()
                transposed[1], transposed[3] = transposed[3], transposed[1]
                self.assertEqual(e.choose_move(transposed, 1, 30)[::2],
                                 (entry['book_move'], 'dedicated_book'))
        finally:
            e.close()

    def test_early_king_scope(self):
        e = self.helper.engine(route='hineri')
        try:
            fork = self.entries['black_low_formation_silver38']['moves']
            for reply in ('3a2b', '7a6b', '3a4b'):
                moves = fork + ['3i3h', reply]
                self.assertEqual(e.choose_move(moves, 1, 30)[::2],
                                 ('4h3i', 'dedicated_book'))
            for continuation in ('3i3h 8e8f', '3i3h 3a2b 4h3i 8e8f',
                                 '3i3h 7a6b 4h3i 5a4a 2h2f 4c4d 7g7f 5c5d'):
                moves = fork + continuation.split()
                self.assertIn(moves[-1], self.helper.legal(e, moves[:-1]))
                self.assertEqual(e.choose_move(moves, 1, 30)[2], 'search')
            self.helper.select_route(e, 'right_king')
            self.assertEqual(e.choose_move(fork + ['3i3h', '3a2b'], 1, 30)[2],
                             'search')
        finally:
            e.close()

    def test_route_isolation_and_unregistered_continuations(self):
        e = self.helper.engine(route='hineri')
        try:
            end = self.entries['black_hineri_pawn74_capture_pawn34']
            for reply in ('6a5b', '5c5d', '1c1d'):
                root = end['moves'] + [end['book_move']]
                self.assertIn(reply, self.helper.legal(e, root))
                self.assertEqual(e.choose_move(root + [reply], 1, 30)[2], 'search')
            silver = self.entries['black_hineri_pawn74_silver38']
            root = silver['moves'] + [silver['book_move']]
            self.assertIn('1c1d', self.helper.legal(e, root))
            self.assertEqual(e.choose_move(root + ['1c1d'], 1, 30)[2], 'search')
            self.helper.select_route(e, 'right_king')
            # The existing right-king move remains available at the shared fork.
            fork = self.entries['black_hineri_pawn74_rook26']['moves']
            self.assertEqual(e.choose_move(fork, 1, 30)[::2],
                             ('7g7f', 'dedicated_book'))
            unique = self.entries['black_hineri_early_exchange_pawn96']['moves']
            self.assertEqual(e.choose_move(unique, 1, 30)[2], 'search')
            shared = self.entries['black_early_rook_pawn26_after_pawn85']
            self.assertEqual(e.choose_move(shared['moves'], 1, 30)[::2],
                             ('2g2f', 'dedicated_book'))
        finally:
            e.close()
