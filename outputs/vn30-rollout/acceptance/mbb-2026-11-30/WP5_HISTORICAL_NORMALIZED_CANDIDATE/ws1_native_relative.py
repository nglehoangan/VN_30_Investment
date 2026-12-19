"""Exercise qualified synthetic P/E operands on the existing native Method A bridge."""
from copy import deepcopy
from datetime import date
from pathlib import Path
import json,subprocess
from historical_parameter_policy import Anchor,select_history,relative_reference
from historical_normalized import primary_band
here=Path(__file__).resolve().parent
fixture=json.loads((here/"WS2_NATIVE_RECEIPTS.json").read_bytes())["VAL-PRIMARY"]["input"]
history=[Anchor(f"FY{year}",date(year+1,3,20),date(year+1,3,21),100,10,12,10**9,price,"CONTROLLED",True,True)
              for year,price in [(2022,100),(2023,120),(2024,140)]]
selected=select_history(history,date(2026,11,30),"normalized_pe")
missing={"selected":None}
reference=relative_reference(100,10,10**9,missing,selected,missing,missing)
assert reference["valueVnd"]==120 and reference["multiple"]==12
fixture["assessment"]["baseline"]["assumptions"][1]["value"]=reference["multiple"]
model=fixture["assessment"]["packet"]["initial"]["models"]["VAL-PRIMARY"]
model["proposal"]["band"]=primary_band(reference["valueVnd"],100)
model["proposal"]["points"]=6

def run(args):
    return json.loads(subprocess.check_output(["node","tools/scoring/vn30_wr01_native.mjs"],
                                             input=json.dumps(args),text=True))
native=run(fixture)
assert native["points"]==6 and native["route"]=="A" and native["routes"]["A"]["valueRange"]==[120,120,120]
pb=deepcopy(fixture)
pb["assessment"]["packet"]["initial"]["models"]["VAL-PRIMARY"]["method"]="HISTORICAL_RELATIVE_PB"
blocked=run(pb)
assert "SECTOR_OR_MODEL_SCOPE_UNQUALIFIED" in blocked["routes"]["A"]["gaps"]
(here/"WS1_CONTROLLED_RELATIVE_NATIVE.json").write_text(json.dumps({
    "scope":"CONTROLLED_ONLY","normalizedPeReference":reference,"native":native,
    "historicalPbWithoutRegistration":blocked},indent=2)+"\n")
print("Controlled native normalized P/E 6/8. Unregistered historical P/B rejected.")
