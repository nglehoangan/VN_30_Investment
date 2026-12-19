"""Candidate BANK Method A selection. This module is outside the active registry."""
from dataclasses import dataclass
from datetime import date
from math import isfinite
from statistics import median

@dataclass(frozen=True)
class Anchor:
    period: str
    available: date
    observed: date
    group_common_book_bn: float
    normalized_common_earnings_bn: float | None
    reported_common_earnings_bn: float
    comparable_shares: int
    raw_close_vnd: float
    evidence: str
    entitlement_qualified: bool = False
    normalization_qualified: bool = False

    def multiples(self):
        market_bn = self.raw_close_vnd * self.comparable_shares / 10**9
        return {
            "pb": market_bn / self.group_common_book_bn,
            "normalized_pe": market_bn / self.normalized_common_earnings_bn if self.normalized_common_earnings_bn else None,
            "reported_pe": market_bn / self.reported_common_earnings_bn,
        }


def select_history(rows, cutoff, metric):
    if metric not in ("pb", "normalized_pe"):
        raise ValueError("HNV_UNSUPPORTED_COMPARABLE_METRIC")
    eligible = {}
    for row in sorted(rows, key=lambda item: item.observed):
        if not row.evidence.strip() or not row.entitlement_qualified or not row.available <= row.observed < cutoff:
            continue
        if (cutoff - row.observed).days > 5 * 365 + 2 or (row.observed - row.available).days > 7:
            continue
        operands = (row.group_common_book_bn, row.raw_close_vnd, row.reported_common_earnings_bn)
        if any(not isfinite(value) or value <= 0 for value in operands) or type(row.comparable_shares) is not int or row.comparable_shares <= 0:
            continue
        if metric == "normalized_pe" and (not row.normalization_qualified or row.normalized_common_earnings_bn is None or row.normalized_common_earnings_bn <= 0 or not isfinite(row.normalized_common_earnings_bn)):
            continue
        eligible.setdefault(row.period, row)
    if len(eligible) < 3:
        return {"metric": metric, "selected": None, "eligiblePeriods": list(eligible), "reason": "HNV_THREE_ELIGIBLE_ANNUAL_ANCHORS_REQUIRED"}
    values = [v.multiples()[metric] for v in eligible.values()]
    return {"metric": metric, "selected": median(values), "min": min(values), "max": max(values),
            "eligiblePeriods": list(eligible), "reason": None}


def select_peer(rows, cutoff, metric, issuer):
    """Peer fallback after own history. All fields are scoped achieved metrics, never forecasts."""
    def comparable(row):
        return (row["bank"] != issuer["bank"] and row["market"] == issuer["market"] and row["scope"] == "CONSOLIDATED_COMMON" and
                row["model"] == issuer["model"] and row["entitlement"] and row["source"] and
                row["available"] <= cutoff and 0 <= (cutoff - row["observed"]).days <= 90 and
                row["observed"] <= row["available"] and
                abs(row["roe"] - issuer["roe"]) <= .05 and
                abs(row["npl"] - issuer["npl"]) <= .01 and abs(row["car"] - issuer["car"]) <= .02 and
                isfinite(row[metric]) and row[metric] > 0)

    qualified = {}
    for row in sorted(rows, key=lambda item: item["observed"], reverse=True):
        if comparable(row):
            qualified.setdefault(row["bank"], row[metric])
    return {"metric": metric, "selected": median(qualified.values()) if len(qualified) >= 3 else None,
            "peerCount": len(qualified), "reason": None if len(qualified) >= 3 else "HNV_PEER_SCOPE_AND_RISK_COMPARABILITY_UNQUALIFIED"}


def default_parameters(norm_earnings, current_book, dated_common_payouts, history, peers=None):
    """Select economic defaults in fixed order. Missing support remains visible."""
    if not isfinite(norm_earnings) or norm_earnings <= 0 or not isfinite(current_book) or current_book <= 0:
        raise ValueError("HNV_ESSENTIAL_COMMON_BASIS")
    payouts = [v for v in dated_common_payouts if isfinite(v) and 0 <= v <= 1]
    chosen_pb = history["selected"] if history["selected"] is not None else (peers or {}).get("selected")
    return {
        "normalizedCommonEarningsBn": norm_earnings, "currentCommonBookBn": current_book,
        "defaultEarningsGrowth": 0.0, "defaultGrowthClass": "ASSUMPTION",
        "retention": 1 - median(payouts) if len(payouts) >= 3 else None,
        "exitPb": chosen_pb,
        "valuationScenario": "MEDIAN_QUALIFIED_REFERENCE",
        "returnScenario": "FLAT_EARNINGS_WITH_SUPPORTED_CONTRACTION",
        "impairmentScenario": "SUPPORTED_DOWNSIDE_WITH_BOOKED_RECURRING_INCREMENTAL_BRIDGE",
    }


def downside_exit(selected_pb, entry_pb, supported_lower_observation):
    if any(v is None or not isfinite(v) or v <= 0 for v in (selected_pb, entry_pb, supported_lower_observation)):
        return None
    if supported_lower_observation >= entry_pb:
        return None
    return min(selected_pb, entry_pb, supported_lower_observation)


def fund_capital_maintenance(capital, rwa, floor, retained, expected_rwa_growth, additional_loss):
    if any(v is None or not isfinite(v) or v < 0 for v in (capital,rwa,floor,retained,expected_rwa_growth,additional_loss)):
        return None
    if rwa <= 0 or not 0 < floor < 1:
        raise ValueError("HNV_CAPITAL_OR_RWA_DOMAIN")
    stressed_rwa = rwa * (1 + expected_rwa_growth)
    shortfall = max(0, floor * stressed_rwa - (capital - additional_loss + retained))
    return {"stressedRWA": stressed_rwa, "incrementalFundingNeed": shortfall, "zeroDilutionPermitted": shortfall == 0}


def funded_loan_plan(opening_loans, loan_target, net_deposit_capacity, net_wholesale_capacity,
                     liquidity_reserve, equity_proceeds, issue_price, starting_shares):
    inputs=(opening_loans,loan_target,net_deposit_capacity,net_wholesale_capacity,
            liquidity_reserve,equity_proceeds,issue_price,starting_shares)
    if any(v is None or not isfinite(v) for v in inputs):
        return None
    if min(opening_loans,loan_target,starting_shares) <= 0 or min(liquidity_reserve,equity_proceeds,issue_price) < 0:
        raise ValueError("HNV_FUNDING_INPUT_DOMAIN")
    if equity_proceeds and not issue_price:
        raise ValueError("HNV_STRESS_FINANCING_PRICE_REQUIRED")
    net_funding=net_deposit_capacity+net_wholesale_capacity-liquidity_reserve
    closing_loans=min(loan_target,opening_loans+net_funding)
    if closing_loans < 0:
        raise ValueError("HNV_UNFUNDED_OR_NONVIABLE_BALANCE_SHEET")
    added=equity_proceeds*10**9/issue_price if equity_proceeds else 0
    return {"closingLoansBn":closing_loans,"fundedGrowth":closing_loans/opening_loans-1,
            "newShares":added,"incumbentDilution":added/(starting_shares+added)}


def residual_impairment(cohorts):
    if not cohorts or len({c["id"] for c in cohorts}) != len(cohorts):
        return None
    loss=0
    for row in cohorts:
        amounts=(row.get("loss"),row.get("recovery"),row.get("booked"),row.get("recurring"))
        if not row.get("qualified") or any(v is None or not isfinite(v) or v < 0 for v in amounts):
            return None
        gross,recovery,booked,recurring=amounts
        loss+=max(0,gross-recovery-booked-recurring)
    return loss


def dominance(reference, alternatives, all_material_effects_adverse, selected_qualified, price):
    return (selected_qualified and bool(alternatives) and all_material_effects_adverse and
            0 < reference <= price and all(0 < v <= reference for v in alternatives))


def select_normalized_earnings(approved, reconciled, reported, normalization_required):
    """Use first supported scope, not the numerically most favorable observation."""
    candidates = ((approved, "APPROVED_NORMALIZATION"), (reconciled,"QUALIFIED_RECONCILIATION"),
                  (None if normalization_required else reported,"REPORTED_WITH_NO_MATERIAL_ADJUSTMENT"))
    return next(({"value":value,"basis":basis} for value,basis in candidates
                 if value is not None and isfinite(value) and value > 0),
                {"value":None,"basis":"HNV_NORMALIZED_COMMON_EARNINGS_REQUIRED"})


def relative_reference(book, earnings, shares, pb_history, pe_history, pb_peers, pe_peers):
    if not isinstance(shares,int) or shares <= 0 or not isfinite(book) or book <= 0:
        raise ValueError("HNV_ESSENTIAL_COMMON_BASIS")
    for metric,basis,data in (("pb","OWN_HISTORY",pb_history),("normalized_pe","OWN_HISTORY",pe_history),
                              ("pb","MATCHED_PEERS",pb_peers),("normalized_pe","MATCHED_PEERS",pe_peers)):
        multiple=data.get("selected")
        if multiple is None:
            continue
        base=book if metric=="pb" else earnings
        if base is None or not isfinite(base) or base <= 0:
            continue
        return {"metric":metric,"basis":basis,"multiple":multiple,"valueVnd":base*10**9/shares*multiple}
    return {"valueVnd":None,"reason":"HNV_NO_QUALIFIED_RELATIVE_VALUATION_REFERENCE"}


def retention_after_capital(earnings, historical_retention, maintenance_minimum):
    """Use a matched historical payout anchor subject to the minimum capital requirement."""
    if any(v is None or not isfinite(v) for v in (earnings,historical_retention,maintenance_minimum)):
        return None
    if earnings <= 0 or not 0 <= historical_retention <= 1 or maintenance_minimum < 0:
        raise ValueError("HNV_CAPITAL_RETENTION_DOMAIN")
    retained=min(earnings,max(earnings*historical_retention,maintenance_minimum))
    return {"retained":retained,"distributable":earnings-retained,
            "remainingShortfall":max(0,maintenance_minimum-retained)}


def return_point_in_band(irr, band, lower_supported_irr, evidence_stronger, no_rerating):
    """Band metadata is passed from the canonical native definitions."""
    if not isfinite(irr) or not isfinite(no_rerating) or not band or band["min"] > band["max"]:
        raise ValueError("HNV_RETURN_BAND_CONTEXT")
    lower,upper=band["min"],band["max"]
    if lower >= 6:
        return 6 if no_rerating >= .15 else None
    if not (upper==lower+1 and evidence_stronger and lower_supported_irr is not None and isfinite(lower_supported_irr)):
        return lower
    midpoints={0:.04,2:.10,4:.135}
    return upper if lower in midpoints and irr >= midpoints[lower] and lower_supported_irr >= midpoints[lower] else lower
