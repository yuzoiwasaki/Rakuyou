"""Validate optional route tags without changing legacy book output."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from tools.books.build_operational_shin_book import compile_operational_book


class ShinBookRouteFormatTest(unittest.TestCase):
    def test_two_routes_and_invalid_duplicates(self):
        entry = dict(id='right', side='black', moves=['5i4h', '3c3d'],
                     book_move='7i6h', route='right_king')
        other = dict(entry, id='hineri', route='hineri', book_move='2g2f')
        data = dict(initial_position='startpos', entries=[entry, other])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'book.json'
            path.write_text(json.dumps(data))
            text = compile_operational_book(path)
            self.assertIn('| 7i6h right_king', text)
            self.assertIn('| 2g2f hineri', text)
            for route in ('right_king', 'unknown', None):
                bad = copy.deepcopy(data)
                bad['entries'][1]['route'] = route
                path.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    compile_operational_book(path)
            bad = dict(initial_position='startpos', entries=[
                dict(entry, side='white', moves=['7g7f'])])
            path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                compile_operational_book(path)
