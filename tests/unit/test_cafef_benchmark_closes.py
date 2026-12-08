import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    'cafef_fetch', ROOT / 'skills/fetch-cafef-price-history/scripts/fetch.py')
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)

START = dt.date(2026, 11, 1)
END = dt.date(2026, 11, 30)


def row(day, close=1805, symbol='VNINDEX'):
    return {'Symbol': symbol, 'Ngay': f'{day:02d}/11/2026',
            'GiaMoCua': 1800, 'GiaCaoNhat': 1810, 'GiaThapNhat': 1790, 'GiaDongCua': close}


def receipt(rows, total):
    params = {'ExchangeType': 'HOSE', 'Symbol': 'VNINDEX',
              'StartDate': '11/01/2026', 'EndDate': '11/30/2026',
              'PageIndex': 1, 'PageSize': 30}
    raw = json.dumps({'Success': True, 'Data': {'Data': rows, 'TotalCount': total}})
    return {'parameters': params, 'url': collector.ENDPOINT+'?'+urlencode(params),
            'rawResponse': raw, 'httpStatus': 200, 'sha256': hashlib.sha256(raw.encode()).hexdigest()}


class BenchmarkCloseTest(unittest.TestCase):
    def test_qualified_close_and_conflicting_bar(self):
        capture = receipt([row(30), row(29, 1815)], 2)
        result = collector.benchmark_closes([capture], START, END)
        self.assertEqual(result['closes']['2026-11-30'],
                         {'indexPoints': 1805, 'responseSha256': capture['sha256'],
                          'pointer': '/Data/Data/0/GiaDongCua'})
        self.assertEqual(result['excluded']['2026-11-29']['reason'],
                         'CLOSE_NOT_CORROBORATED_BY_OHLC_BOUNDS')

    def test_rejects_corrupt_receipt_and_scope(self):
        cases = [
            {**receipt([row(30)], 1), 'sha256': '0'*64},
            receipt([row(30, symbol='MBB')], 1),
            receipt([row(30), row(30)], 2),
            receipt([row(30)], 2),
        ]
        for capture in cases:
            with self.subTest(capture=capture), self.assertRaises(ValueError):
                collector.benchmark_closes([capture], START, END)


if __name__ == '__main__':
    unittest.main()
