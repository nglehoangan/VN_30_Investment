"""Isolated WP5 operand preparation candidate. No authority, scoring store or publication writes."""
from math import isfinite

def epv(earnings, shares, ke, maintenance):
    if not all(isfinite(x) for x in (earnings, shares, ke, maintenance)):
        raise ValueError("HNV_NONFINITE_OPERAND")
    if shares <= 0 or earnings <= 0 or not 0 < ke < 1 or not 0 <= maintenance <= earnings:
        raise ValueError("HNV_EPV_INPUT_DOMAIN")
    return (earnings - maintenance) * 10**9 / shares / ke

def flat_book(book, earnings, shares, price, exit_pb, schedule):
    if not all(isfinite(x) and x > 0 for x in (book, earnings, shares, price, exit_pb)) or len(schedule) != 5:
        raise ValueError("HNV_BOOK_INPUT_DOMAIN")
    rows = []
    seen_losses = set()
    for year, flow in enumerate(schedule, 1):
        distribution, loss, capital, issue_price, loss_id = flow
        if not all(isfinite(x) and x >= 0 for x in flow[:4]) or distribution > earnings:
            raise ValueError("HNV_INCONSISTENT_RETENTION")
        if loss and (not loss_id or loss_id in seen_losses):
            raise ValueError("HNV_DUPLICATE_OR_UNBOUND_LOSS")
        if loss:
            seen_losses.add(loss_id)
        if capital and not issue_price:
            raise ValueError("HNV_FINANCING_WITHOUT_DILUTION")
        added_shares = capital * 10**9 / issue_price if capital else 0
        closing = book + earnings - distribution - loss + capital
        if closing <= 0:
            raise ValueError("HNV_INSOLVENT_BOOK")
        shares += added_shares
        rows.append(dict(year=year, opening=book, earnings=earnings, cashDistribution=distribution,
                         retained=earnings-distribution, incrementalLoss=loss, proceeds=capital,
                         newShares=added_shares, closing=closing, shares=shares, bvps=closing*10**9/shares))
        book = closing
    exit_price = rows[-1]["bvps"] * exit_pb
    return dict(rows=rows, exitPrice=exit_price, zeroCredit=(exit_price/price)**.2-1)

def scope_status(unsupported, *, price, optimistic_value=None, adverse_only=False):
    """Test only the proved one-sided monotonic bound for poor asymmetry."""
    unsupported = list(unsupported)
    return dict(
        dependencies=unsupported,
        poorAsymmetryDominance=bool(adverse_only and optimistic_value is not None and optimistic_value <= price),
        admissible=not unsupported,
    )

def retained_residual_income(path, opening_book, earnings, shares, ke, opening_loss):
    """Reproduce the retained capital-retention screen without changing the P&L paths."""
    current = opening_book - opening_loss
    initial = current
    income_value = current
    earning_assets = earnings
    checkpoints = []
    for row in path["years"]:
        future_assets = row["earningAssetsClosingTn"] * 1000
        profit = row["commonEarningsTn"] * 1000
        keep = max(0, current * (future_assets / earning_assets - 1))
        dividend = max(0, min(.2947 * max(profit, 0), profit - keep))
        income = profit - ke * current
        income_value += income / (1 + ke)**row["year"]
        checkpoints.append(dict(opening=current, retained=profit-dividend, residual=income, dividend=dividend))
        current += profit - dividend
        earning_assets = future_assets
    terminal_roe = min(ke, path["years"][-1]["commonEarningsTn"] * 1000 / checkpoints[-1]["opening"])
    growth = path["terminalGrowth"]
    if not 0 <= growth < ke or terminal_roe <= growth:
        raise ValueError("HNV_TERMINAL_DOMAIN")
    value = income_value + current * (terminal_roe - ke) / (ke - growth) / (1 + ke)**5
    return dict(value=value * 10**9 / shares, terminalROE=terminal_roe, rows=checkpoints)

def primary_band(intrinsic, price):
    """Proposed Type A thresholds; this function is outside the registered engine."""
    if not all(isfinite(x) and x > 0 for x in (intrinsic, price)):
        raise ValueError("HNV_INVALID_MARKET_OR_VALUE")
    ratio = intrinsic / price
    cuts = [(0.70, "Clearly overvalued"), (0.80, "Very expensive"),
            (0.90, "Expensive"), (0.97, "Slightly expensive"),
            (1.03, "Fair"), (1.15, "Moderately attractive")]
    return next((label for limit, label in cuts if ratio < limit), "Attractive")

def mos_band(intrinsic, price, downside_contained):
    if not all(isfinite(x) and x > 0 for x in (intrinsic, price)):
        raise ValueError("HNV_INVALID_MARKET_OR_VALUE")
    cushion = 1 - price/intrinsic
    if cushion <= 0:
        return "Poor asymmetry"
    if cushion < 0.10:
        return "Thin/meaningful downside"
    if cushion < 0.25 or not downside_contained:
        return "Balanced/fair"
    return "Attractive asymmetry"

def decision_sufficiency(outcomes, selected):
    """Classify an explicit tested set; never claim assurance outside that set."""
    if selected not in outcomes or not outcomes:
        raise ValueError("HNV_SCENARIO_SELECTION_UNBOUND")
    reference = outcomes[selected]
    return {"selected": selected, "testedCount": len(outcomes),
            "disagreements": [name for name, label in outcomes.items() if label != reference],
            "scope": "Enumerated cases only; approval and affirmative selected evidence still required."}
