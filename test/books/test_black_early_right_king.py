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
            self.assertEqual(e.choose_move(moves[:10], 1, 30)[2], 'search')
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


if __name__ == '__main__':
    unittest.main()
