"""Keep the B33 right-king routes conditional on reviewed opponent replies."""
import unittest

from test.books import test_operational_shin_book as operational


class BlackPawn76RightKingTest(unittest.TestCase):
    def setUp(self):
        self.helper = operational.OperationalBookTest()
        self.entries = {e['id']: e for e in self.helper.entries()}

    def test_complete_routes_without_floating_rook(self):
        e = self.helper.engine()
        try:
            for route, end, plies in [
                    ('king31', 'rook29', range(11, 32, 2)),
                    ('king32', 'gold58', range(11, 22, 2)),
                    ('exchange', 'rook29', range(11, 34, 2))]:
                entry = self.entries['black_pawn76_right_king_' + route + '_' + end]
                moves = entry['moves'] + [entry['book_move']]
                for ply in plies:
                    self.assertEqual(e.choose_move(moves[:ply-1], 1, 30)[::2],
                                     (moves[ply-1], 'dedicated_book'))
                if route == 'king32':
                    self.assertEqual(len(moves), 21)
                    self.assertEqual(moves[-1], '4i5h')
                    self.assertNotIn('4g4f', moves)
                else:
                    self.assertTrue({'3h4g', '4i5h', '2h2i'} <= set(moves))
                self.assertFalse({'2h2f', '5g5f'} & set(moves))
                # Early pawn moves can transpose into the same P76 entry.
                transposed = moves[:10]
                transposed[1], transposed[3] = transposed[3], transposed[1]
                self.assertEqual(e.choose_move(transposed, 1, 30)[::2],
                                 ('7g7f', 'dedicated_book'))
        finally:
            e.close()

    def test_other_replies_and_later_play_remain_searched(self):
        e = self.helper.engine()
        try:
            for key, reply in [('king31_silver38', '9c9d'),
                               ('king32_silver38', '9c9d'),
                               ('exchange_silver38', '9c9d'),
                               ('king31_rook29', '4a3b'),
                               ('king32_gold58', '6a5b'),
                               ('king32_gold58', '3c4b'),
                               ('king32_gold58', '7d7e'),
                               ('exchange_rook29', '4c4d')]:
                entry = self.entries['black_pawn76_right_king_' + key]
                moves = entry['moves'] + [entry['book_move'], reply]
                self.assertIn(reply, self.helper.legal(e, moves[:-1]))
                self.assertEqual(e.choose_move(moves, 1, 30)[2], 'search')
            # In the K32/S73 branch, forcing P46-S47 allows a P75-P76 attack.
            root = self.entries['black_pawn76_right_king_king32_silver38']['moves']
            attack = root + '3i3h 6b7c 4g4f 7d7e 3h4g 7e7f'.split()
            self.assertIn('6g7f', self.helper.legal(e, attack))
            self.assertEqual(e.choose_move(attack, 1, 30)[2], 'search')
        finally:
            e.close()


if __name__ == '__main__':
    unittest.main()
