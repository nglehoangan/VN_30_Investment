"""Replay the isolated TCB annual research calculations."""
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import json

source = Path(__file__).parent / 'sources'


def read(name):
    return json.loads((source / name).read_bytes(), parse_float=D)


def checked_rows(request):
    assert request['httpStatus'] == 200
    assert sha256(request['rawResponse'].encode()).hexdigest() == request['sha256']
    return json.loads(request['rawResponse'], parse_float=D)['Data']['Data']


def replay():
    stock = read('TCB.json')
    assert (stock['symbol'], stock['exchange']) == ('TCB', 'HOSE')
    requests = {(q['url'], q['receivedAt'], q['sha256']): {r['Ngay']: r for r in checked_rows(q)}
                for q in stock['requests']}
    index = {}
    for item in read('VNINDEX-monthly.json'):
        rows = checked_rows(item['request'])
        eligible = sorted((('-'.join(reversed(r['Ngay'].split('/'))), r) for r in rows), key=lambda x: x[0])
        day, row = eligible[-1]
        assert row['Symbol'] == 'VNINDEX' and day == item['date'] and row['GiaDongCua'] == item['close']
        index[item['month']] = item
    actions = {'2024-05-21': (1, 1500), '2024-06-20': (2, 0), '2025-09-30': (1, 1000)}
    monthly = {}
    previous = None
    for row in stock['prices']:
        raw = row['raw']
        assert requests[row['sourceUrl'], row['receivedAt'], row['responseSha256']][raw['Ngay']] == raw
        assert raw['Symbol'] == 'TCB' and row['date'] == '-'.join(reversed(raw['Ngay'].split('/')))
        bucket = monthly.setdefault(row['date'][:7], {'gross': D(1), 'price': D(1)})
        close = D(raw['GiaDongCua']) * 1000
        if previous is not None:
            factor, cash = actions.get(row['date'], (1, 0))
            bucket['gross'] *= (close * factor + cash) / previous
            bucket['price'] *= close * factor / previous
        previous = close
        bucket['date'] = row['date']
        bucket['close'] = close
    # CaféF returned zero TCB rows on the final two January sessions. Keep the
    # secondary raw close outside the collector and label affected windows.
    january = monthly['2026-01']
    assert january['date'] == '2026-01-28' and january['close'] == 34500
    assert any(q['parameters']['StartDate'] == '01/29/2026'
               and q['parameters']['EndDate'] == '01/30/2026' and not checked_rows(q)
               for q in stock['requests'])
    bridge = D(35900) / january['close']
    for field in ('gross', 'price'):
        january[field] *= bridge
        monthly['2026-02'][field] /= bridge
    january.update(date='2026-01-30', close=D(35900))
    assert set(monthly) == set(index) and all(monthly[m]['date'] == index[m]['date'] for m in monthly)
    dates = sorted(monthly)
    returns = [{'month': current, 'monthEnd': monthly[current]['date'],
                'tcbCloseVnd': monthly[current]['close'], 'vnindexClosePoints': index[current]['close'],
                'gross': monthly[current]['gross']-1, 'splitOnly': monthly[current]['price']-1,
                'index': D(index[current]['close'])/D(index[prior]['close'])-1}
               for prior, current in zip(dates, dates[1:])]

    def slope(sample, kind):
        x, y = [r['index'] for r in sample], [r[kind] for r in sample]
        a, b = sum(x)/len(x), sum(y)/len(y)
        return sum((i-a)*(j-b) for i,j in zip(x,y))/sum((i-a)**2 for i in x)

    betas = []
    for end, probes in [('2025-12',{12:'1.037731',24:'1.146233',36:'1.181770',60:'1.320861'}),
                        ('2026-03',{36:'1.197225',60:'1.299975'})]:
        for n, expected in probes.items():
            sample = [r for r in returns if r['month'] <= end][-n:]
            assert len(sample) == n and sample[-1]['month'] == end
            gross = slope(sample,'gross')
            betas.append(dict(end=end,months=n,gross=gross,splitOnly=slope(sample,'splitOnly'),
                              exploratory=D(expected),delta=gross-D(expected),
                              sourceStatus='SECONDARY_JANUARY_CLOSE_SENSITIVITY' if end=='2026-03' else 'CAFEF_RAW_CLOSES'))
    tax = D('6583.594')/D('32538.066')
    earnings = D('25290.230')-D('35.379')
    book = (D('145419.155')+D('170044.504'))/2
    tcbs = (D(5683)-D(3850))*D('.887')
    cases = []
    for name, items, extra in [('conservative',['1652.376','1354.286','1049.645','487.264'],tcbs),
                               ('central',['807.693','216.086','524.822','243.632'],tcbs/2),
                               ('favorable',['108.043'],D(0))]:
        cost = sum(map(D,items))
        net = earnings-cost*(1-tax)
        cases.append(dict(name=name,pretax=cost,earnings=net,roe=100*net/book,
                          zeroTaxCreditRoe=100*(earnings-cost)/book,tcbsSensitivity=extra,
                          roeWithUnallocatedOverlapSensitivity=100*(net-extra)/book))
    return dict(beta=betas,returns=returns,tax=tax,earnings=earnings,averageCommonBook=book,roe=cases,
                adjustedCAPMPct=D('4.11')-D('2.56')+D('1.20')*D('8.13'),
                grossCAPMPct=D('4.11')+D('1.20')*D('8.13'),
                mbsPct=D('4')+D('.8')*D('8.5'),hscPct=(D('3.43')**(D(1)/9)-1)*100,
                tcbsClosingOwnershipSensitivity=(D(5683)-D(3850))*D('.7982'))


if __name__ == '__main__':
    print(json.dumps(replay(),indent=2,default=str))
