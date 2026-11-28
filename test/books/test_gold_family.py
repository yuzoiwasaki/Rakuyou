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
