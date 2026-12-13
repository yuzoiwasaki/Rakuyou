"""Keep the bishop13 pawn exchange local to the reviewed replies."""
import unittest

from test.books import test_operational_shin_book as operational


class WhiteBishop13Gold34Test(unittest.TestCase):
    def test_reviewed_route_and_unregistered_replies(self):
        helper = operational.OperationalBookTest()
        entries = {e['id']: e for e in helper.entries()}
        final = entries['white_bishop13_exchange_gold34']
        moves = final['moves'] + [final['book_move']]
        engine = helper.engine()
        try:
            for ply in (44, 46, 48, 50, 52):
                self.assertEqual(engine.choose_move(moves[:ply-1], 1, 30)[::2],
                                 (moves[ply-1], 'dedicated_book'))
            transposed = final['moves'].copy()
            transposed[10], transposed[12] = transposed[12], transposed[10]
            self.assertEqual(engine.choose_move(transposed, 1, 30)[::2],
                             ('4c3d', 'dedicated_book'))
            for suffix, reply in [('bishop13', '4f4e'),
                                  ('pawn35', '4i3h'),
                                  ('bishop35', 'P*3f'),
                                  ('bishop13_return', '6h6i'),
                                  ('gold34', '6h4h'),
                                  ('gold34', '9f9e')]:
                entry = entries['white_bishop13_exchange_' + suffix]
                history = entry['moves'] + [entry['book_move']]
                self.assertIn(reply, helper.legal(engine, history))
                self.assertEqual(engine.choose_move(history + [reply], 1, 30)[2],
                                 'search')
        finally:
            engine.close()


if __name__ == '__main__':
    unittest.main()
