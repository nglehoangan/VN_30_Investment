"""Isolated display projection. Campaign acceptance consumes the original signed receipt."""

def proposal_display(native, maximum):
    confirmed = native.get("points")
    if type(confirmed) is int and 0 <= confirmed <= maximum:
        return {"status": "NUMERIC_PROPOSAL", "points": confirmed, "band": native["band"]}
    forecast = native.get("provisionalForecast", {})
    points = forecast.get("points")
    if (confirmed is None and native.get("status") == "PROPOSED_ONLY"
            and forecast.get("status") == "PROPOSED_ONLY" and type(points) is int
            and 0 <= points <= maximum and forecast.get("route") in ("B", "A")
            and isinstance(forecast.get("band"), str) and forecast["band"]
            and isinstance(forecast.get("candidateHash"), str)
            and len(forecast["candidateHash"]) == 64
            and all(c in "0123456789abcdef" for c in forecast["candidateHash"])
            and forecast.get("formalScore") is None and forecast.get("rankingEligible") is False
            and forecast.get("investmentActionable") is False):
        return {"status": "FORECAST_PROPOSED_ONLY", "points": points, "band": forecast["band"],
                "route": forecast["route"], "candidateHash": forecast["candidateHash"],
                "effectivePoints": None, "requiresForecastReview": True}
    return {"status": "OPEN", "points": None, "band": None}
