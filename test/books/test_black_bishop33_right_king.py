"""Prefer P76 and the reviewed right-king setup against B33."""
import unittest

from test.books import test_operational_shin_book as operational


class BlackBishop33RightKingTest(unittest.TestCase):
    def setUp(self):
        self.helper = operational.OperationalBookTest()
        self.entries = {e['id']: e for e in self.helper.entries()}

    def test_pawn76_and_transposed_opening(self):
        e = self.helper.engine()
        try:
            for suffix in ('gold32', 'pawn74'):
                moves = self.entries['black_bishop33_pawn76_' + suffix]['moves']
                transposed = moves.copy()
                transposed[1], transposed[3] = transposed[3], transposed[1]
                for position in (moves, transposed):
                    self.assertEqual(e.choose_move(position, 1, 30)[::2],
                                     ('7g7f', 'dedicated_book'))
        finally:
            e.close()

    def test_silver67_first_completes_right_king_without_floating(self):
        entry = self.entries['black_right_king_silver67_first_rook29']
        moves = entry['moves'] + [entry['book_move']]
        e = self.helper.engine()
        try:
            for ply, move in [(11, '7g7f'), (13, '6g6f'), (15, '8h7g'),
                              (17, '6h6g'), (19, '3i3h'), (21, '4g4f'),
                              (23, '3h4g'), (25, '4i5h'), (27, '3g3f'),
                              (29, '2i3g'), (31, '2h2i')]:
                self.assertEqual(e.choose_move(moves[:ply-1], 1, 30)[::2],
                                 (move, 'dedicated_book'))
            self.assertNotIn('2h2f', moves)
            self.assertNotIn('5g5f', moves)
            # Other opponent replies must still return to search.
            other = moves[:19] + ['9c9d']
            self.assertIn(other[-1], self.helper.legal(e, other[:-1]))
            self.assertEqual(e.choose_move(other, 1, 30)[2], 'search')
        finally:
            e.close()

    def test_removed_bishop33_floating_branches_return_to_search(self):
        low = self.entries['black_bishop33_pawn76_gold32']['moves']
        blocked = ('5i4h 3c3d 7i6h 8c8d 6i7h 8d8e 7g7f 8e8f '
                   '8g8f 8b8f 6h7g 8f8b P*8g 7a7b 2g2f 7b8c '
                   '2f2e 2b3c').split()
        e = self.helper.engine()
        try:
            positions = [blocked, blocked + ['2h2f', '8c7d'],
                         low + ('2h2f 3a2b 2f3f 5a4a 3f3d 8e8f '
                                '8g8f 8b8f P*8g 8f8b 3i3h 7a6b '
                                '3d3f 5c5d').split()]
            for moves in positions:
                self.assertEqual(e.choose_move(moves, 1, 30)[2], 'search')
            # Floating-rook rules from the other opening remain operational.
            entry = self.entries['floating_s42_ply23']
            self.assertEqual(e.choose_move(entry['moves'], 1, 30)[::2],
                             ('2d2f', 'dedicated_book'))
        finally:
            e.close()


if __name__ == '__main__':
    unittest.main()
