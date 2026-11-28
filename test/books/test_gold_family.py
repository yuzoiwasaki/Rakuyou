"""Ensure the family is exact-position coverage, including reviewed transpositions."""
import json
from pathlib import Path
import unittest
from tools.analysis.white_gold_family import expand

ROOT = Path(__file__).resolve().parents[2]


class GoldFamilyTest(unittest.TestCase):
    def test_transposed_edge_routes_reach_gold32(self):
        from test.books.test_operational_shin_book import OperationalBookTest
        helper = OperationalBookTest()
        fixtures = {f['id']:f for f in expand(json.loads(
            (ROOT/'test/analysis/white_gold_family_positions.json').read_text()))}
        engine = helper.engine(max_ply=64)
        try:
            for reply, other in [('4g4f','3i2h'),('3i2h','4g4f')]:
                moves = fixtures['edge_rook81_'+reply]['moves']
                self.assertEqual(engine.choose_move(moves,1,30)[::2],('8b8a','dedicated_book'))
                moves = moves+['8b8a',other]
                self.assertIn(other,helper.legal(engine,moves[:-1]))
                self.assertEqual(engine.choose_move(moves,1,30)[::2],('4a3b','dedicated_book'))
        finally:
            engine.close()

    def test_pawn44_keeps_bishop_exchange_closed_and_later_moves_searched(self):
        from test.books.test_operational_shin_book import OperationalBookTest
        helper = OperationalBookTest()
        entry = next(e for e in helper.entries()
                     if e['id']=='white_silver_family_keep62_pawn44')
        engine = helper.engine(max_ply=64)
        try:
            moves = entry['moves']
            self.assertEqual(engine.choose_move(moves,1,30)[::2],
                             ('4c4d','dedicated_book'))
            # Opening P34 alone permits Bx22; P44 first blocks that diagonal.
            old = moves+['6b5b','5h4g','3c3d']
            new = moves+['4c4d','3g3f','3c3d']
            self.assertIn('7g2b+',helper.legal(engine,old))
            self.assertNotIn('7g2b+',helper.legal(engine,new))
            for reply in ('3g3f','5h4g'):
                self.assertEqual(engine.choose_move(moves+['4c4d',reply],1,30)[2],
                                 'search')
        finally:
            engine.close()

    def test_knight33_does_not_prescribe_the_following_defense(self):
        from test.books.test_operational_shin_book import OperationalBookTest
        helper = OperationalBookTest()
        entry = next(e for e in helper.entries()
                     if e['id']=='white_silver_family_knight33_before_pawn24')
        engine = helper.engine(max_ply=64)
        try:
            moves = entry['moves']
            self.assertEqual(engine.choose_move(moves,1,30)[::2],
                             ('2a3c','dedicated_book'))
            for reply in ('9f9e','2g2f'):
                self.assertIn(reply,helper.legal(engine,moves+['2a3c']))
                self.assertEqual(engine.choose_move(moves+['2a3c',reply],1,30)[2],
                                 'search')
        finally:
            engine.close()

    def test_rejected_early_gold32_preserves_existing_behavior(self):
        from test.books.test_operational_shin_book import OperationalBookTest
        helper = OperationalBookTest()
        fixtures = expand(json.loads((ROOT/'test/analysis/white_gold_family_positions.json').read_text()))
        engine = helper.engine(max_ply=64)
        try:
            for f in fixtures:
                if f['id'].startswith('early_gold32') or f['id'].startswith('pawn46_gold32'):
                    result = engine.choose_move(f['moves'],1,30)
                    if f['id']=='early_gold32_4g4f':
                        # This transposes into the existing R81 entry.
                        self.assertEqual(result[::2],('8b8a','dedicated_book'))
                    else:
                        self.assertEqual(result[2],'search')
        finally:
            engine.close()


if __name__ == '__main__':
    unittest.main()
