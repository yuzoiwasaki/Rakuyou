"""Keep the low Black formation conditional on the opponent's actual setup."""
import unittest

from test.books import test_operational_shin_book as operational


class BlackLowFormationTest(unittest.TestCase):
    def setUp(self):
        self.helper = operational.OperationalBookTest()
        self.entries = {e['id']: e for e in self.helper.entries()}

    def entry(self, suffix):
        return self.entries['black_low_formation_' + suffix]

    def test_edge_pawn_transposition_reaches_knight77(self):
        entry = self.entry('knight77_before_bogin')
        moves = entry['moves'].copy()
        # P94 / P14 can be played in either order around Black's R76.
        moves[37], moves[39] = moves[39], moves[37]
        e = self.helper.engine()
        try:
            for n in range(37, len(moves)):
                self.assertIn(moves[n], self.helper.legal(e, moves[:n]))
            self.assertEqual(e.choose_move(moves, 1, 30)[::2],
                             ('8i7g', 'dedicated_book'))
        finally:
            e.close()

    def test_bogin_does_not_force_knight_pawn_silver_sequence(self):
        entry = self.entry('rook76_after_silver64')
        moves = entry['moves'] + [entry['book_move'], '6a7b']
        e = self.helper.engine()
        try:
            # G72 / G83 / G84 make the quiet N77-P56-S57 plan unsafe.
            for continuation in ([], ['8i7g', '7b8c'],
                                 ['8i7g', '7b8c', '5g5f', '8c8d']):
                position = moves + continuation
                for n in range(len(entry['moves']), len(position)):
                    self.assertIn(position[n], self.helper.legal(e, position[:n]))
                self.assertEqual(e.choose_move(position, 1, 30)[2], 'search')
        finally:
            e.close()

    def test_silver66_respects_limit_and_later_branches_are_not_registered(self):
        entry = self.entry('silver66')
        for limit, expected in [(44, 'search'), (50, 'dedicated_book')]:
            e = self.helper.engine(max_ply=limit)
            try:
                result = e.choose_move(entry['moves'], 1, 30)
                self.assertEqual(result[2], expected)
                if expected == 'dedicated_book':
                    self.assertEqual(result[0], '5g6f')
            finally:
                e.close()
        later = entry['moves'] + ['5g6f', '5c6d', '9g7i', '3c3d']
        self.assertFalse(any(x['moves'] == later for x in self.entries.values()))
        e = self.helper.engine()
        try:
            # Both reviewed plans and K28 remain legal after S66, not prescribed.
            self.assertTrue({'8g8f', '7i5g', '3i2h'} <= self.helper.legal(e, later))
            self.assertEqual(e.choose_move(later, 1, 30)[2], 'search')
        finally:
            e.close()


if __name__ == '__main__':
    unittest.main()
