"""Keep unrestored branches and unselected routes outside book play."""
import unittest

from test.books import test_operational_shin_book as operational


class BlackBishop33BookRemovalTest(unittest.TestCase):
    def setUp(self):
        self.helper = operational.OperationalBookTest()
        self.entries = {e['id']: e for e in self.helper.entries()}

    def test_unselected_hineri_and_unrestored_branches_return_to_search(self):
        low = ('5i4h 3c3d 7i6h 8c8d 6i7h 8d8e '
               '2g2f 4a3b 2f2e 2b3c').split()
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
            self.helper.select_route(e, 'hineri')
            self.assertEqual(e.choose_move(positions[-1], 1, 30)[::2],
                             ('4h3i', 'dedicated_book'))
            for moves in positions[:2]:
                self.assertEqual(e.choose_move(moves, 1, 30)[2], 'search')
            # Floating-rook rules from the other opening remain operational.
            entry = self.entries['floating_s42_ply23']
            self.assertEqual(e.choose_move(entry['moves'], 1, 30)[::2],
                             ('2d2f', 'dedicated_book'))
        finally:
            e.close()


if __name__ == '__main__':
    unittest.main()
