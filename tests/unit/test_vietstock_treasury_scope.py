import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('vietstock_fetch', ROOT / 'skills/fetch-vietstock-dividend-pdfs/scripts/fetch.py')
fetch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch)


class TreasuryScope(unittest.TestCase):
    def test_distinguishes_zero_bytes_from_empty_json_array(self):
        with self.assertRaisesRegex(ValueError, 'EMPTY_RESPONSE'):
            fetch.treasury_page(b'', 'ACB', 1, 20)
        self.assertEqual(fetch.treasury_page(b'[]', 'ACB', 1, 20), ([], None))

    def test_rejects_dividend_schema_wrong_ticker_and_truncated_pages(self):
        for body in [b'[[{"Code":"ACB"}],[1]]', b'[{"StockCode":"VNM","TotalRecord":1}]',
                     b'[{"StockCode":"ACB","TotalRecord":2}]',
                     b'[{"StockCode":"ACB","TotalRecord":1,"TransferTypeID":1}]']:
            with self.subTest(body=body), self.assertRaises(ValueError):
                fetch.treasury_page(body, 'ACB', 1, 20)
        with self.assertRaisesRegex(ValueError, 'pagination'):
            fetch.treasury_page(b'[]', 'ACB', 2, 20)
        self.assertEqual(fetch.treasury_page(b'[{"StockCode":"ACB","TotalRecord":1}]','ACB',1,20)[1], 1)
