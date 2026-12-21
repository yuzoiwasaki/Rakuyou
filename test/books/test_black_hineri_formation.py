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
                    ('black_hineri_early_exchange_rook26', (7, 11, 13, 15, 17)),
                    ('black_hineri_pawn74_retreat_rook36', range(11, 22, 2))]:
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

    def test_route_isolation_and_unregistered_continuations(self):
        e = self.helper.engine(route='hineri')
        try:
            end = self.entries['black_hineri_pawn74_retreat_rook36']
            for reply in ('4c4d', '5c5d', '1c1d'):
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
