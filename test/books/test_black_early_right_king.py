"""Develop the right-king pieces only against the reviewed opponent setup."""
import unittest

from test.books import test_operational_shin_book as operational


class BlackEarlyRightKingTest(unittest.TestCase):
    def setUp(self):
        self.helper = operational.OperationalBookTest()
        self.entries = {e['id']: e for e in self.helper.entries()}

    def entry(self, suffix):
        return self.entries['black_early_right_king_' + suffix]

    def test_reviewed_sequence_precedes_center_pawn_and_returns_to_search(self):
        end = self.entry('gold58')
        moves = end['moves'] + [end['book_move']]
        e = self.helper.engine()
        try:
            for ply, move in [(19, '6h6g'), (21, '3g3f'), (23, '4g4f'),
                              (25, '2i3g'), (27, '3h4g'), (29, '2h2i'),
                              (31, '4i5h')]:
                self.assertEqual(e.choose_move(moves[:ply-1], 1, 30)[::2],
                                 (move, 'dedicated_book'))
            # P56 has been deferred; bishop, king and later pawn play stay free.
            self.assertNotIn('5g5f', moves)
            later = moves + ['3c5a']
            self.assertIn('3c5a', self.helper.legal(e, moves))
            self.assertIn('5g5f', self.helper.legal(e, later))
            self.assertEqual(e.choose_move(later, 1, 30)[2], 'search')
            # This earlier P74 line does not acquire a new floating-rook rule.
            self.assertEqual(e.choose_move(moves[:10], 1, 30)[::2],
                             ('7g7f', 'dedicated_book'))
        finally:
            e.close()

    def test_other_opponent_replies_do_not_force_development(self):
        e = self.helper.engine()
        try:
            for suffix, reply in [('silver67', '8e8f'),
                                  ('silver47', '9c9d'),
                                  ('knight37', '1c1d')]:
                entry = self.entry(suffix)
                position = entry['moves'] + [entry['book_move']]
                self.assertIn(reply, self.helper.legal(e, position))
                self.assertEqual(e.choose_move(position + [reply], 1, 30)[2],
                                 'search')
        finally:
            e.close()

    def test_gold58_after_rook_retreat_with_early_edge_pawns(self):
        entry = self.entry('edge_gold58')
        self.assertEqual(entry['moves'][-2], '2h2i')
        e = self.helper.engine()
        try:
            self.assertEqual(e.choose_move(entry['moves'], 1, 30)[::2],
                             ('4i5h', 'dedicated_book'))
            # P56 remains legal, but the registered choice completes the gold first.
            self.assertIn('5g5f', self.helper.legal(e, entry['moves']))
            after = entry['moves'] + ['4i5h', '3c5a']
            self.assertIn('3c5a', self.helper.legal(e, after[:-1]))
            self.assertEqual(e.choose_move(after, 1, 30)[2], 'search')
            # A different White reply after R29 does not force G58 globally.
            other = entry['moves'][:-1] + ['9c9d']
            self.assertIn('9c9d', self.helper.legal(e, other[:-1]))
            self.assertEqual(e.choose_move(other, 1, 30)[2], 'search')
        finally:
            e.close()


if __name__ == '__main__':
    unittest.main()
