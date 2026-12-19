# TCB WR01 bounded revision handoff

**AWAITING_REVIEWER** · BANK · 2026-11-30 · isolated research only.

Original analyst digest `5c2c1e5a004f6cd634bd6fdfe471ddcb3a5cf5c0a9eb303c0002b97be4fbddad`. Revised analyst digest `9cbc0722e90461c81db469ccc8389707eb73c430081f5d1c8fc31e8d73cd7aa3`. Dispatch digest `4f7c9c5070f221829a5d8793217ba213297e6e0cc9bc48cd6de425e2c2e774af`. The other 19 rows are unchanged. The revised proposal has nine numeric rows and 14 N/R rows. Zero score writes.

The original CIO challenge is preserved verbatim in [the reviewer-authored record](TCB_WR01_CIO_CHALLENGE_VERBATIM.txt). The four executable blockers use RB03 as a best-fit mapping for material economic reasoning defects. CIO-01, 02 and 04 also concern incomplete analysis, and the contract supplies no dedicated under-analysis code. RB05 would describe a conclusion-preventing uncertainty, which CIO asked the analyst to test rather than independently establishing in those challenges. This mapping is serialization metadata. No new RV findings or acceptance were authored by Codex.

[Exact revised analyst payload](TCB_WR01_ANALYST_BOUNDED_REVISION.json) · [Existing evidence excerpts and reviewer contract](TCB_WR01_INDEPENDENT_REVIEW_PACKAGE.md)

## Reviewer submission header

```json
{
  "contract": "vn30-wr01-review-v1",
  "dispatchHash": "4f7c9c5070f221829a5d8793217ba213297e6e0cc9bc48cd6de425e2c2e774af",
  "identity": {
    "cutoff": "2026-11-30",
    "methodology": "vn30-unified-research-methodology-v1.0",
    "mode": "full-research-assessment",
    "sector": "BANK",
    "ticker": "TCB",
    "universe": {
      "profile": {
        "path": "docs/fundamental-data-engine/vn30-membership-lifecycle/2026-12-01/MARKET_PROFILE.json",
        "sha256": "b5fa339cbfb0facd91159726f3465851d61dcd84cf2acd5eb8554abaa29a5d48"
      },
      "registryEntryHash": "156a7a11913374b1d4c7e6c783f20babc73dcbb7bc8349b576f3de84b244bf1a",
      "version": "vn30-20260803-lifecycle-20261130"
    }
  },
  "author": "ChatGPT CIO",
  "analystHash": "9cbc0722e90461c81db469ccc8389707eb73c430081f5d1c8fc31e8d73cd7aa3"
}
```

Provide the independent disposition and RV01–RV06 for each revised row. The executable requires a complete 23-rubric reviewer envelope on final submission, so carry the other 19 dispositions into that envelope with the reviewer-authored checks and blockers required by the contract. The first challenge had disposition labels only for those 19. The lifecycle challenge branch recorded the four blockers and did not validate the other labels as a final review.

## FH-STRESS

Revised proposal canonical digest `376f6778cffd1cd9036780fb6fe29c64b868b8e9c034ceee02d5cf781d702ac4`.

```json
{
  "judgment": {
    "band": null,
    "calculations": [
      {
        "refs": [
          "q3-balance",
          "historical-FH-STRESS"
        ],
        "statement": "Illustrative incremental credit expense of 100–200 bp on gross loans is VND 8.685–17.369tn before tax, about 0.59–1.18 times VND 14.677tn reported H1 group net income. This is a deliberately mixed pre-tax/post-tax scale comparison, not a net earnings or capital forecast."
      }
    ],
    "confidence": [
      1,
      0,
      1,
      0,
      1
    ],
    "counterevidence": [
      {
        "refs": [
          "q3-bank-metrics"
        ],
        "statement": "Reported capital and coverage provide a meaningful base buffer. Lower CASA and worsening NPL are adverse; the frozen evidence does not establish how much stress is incremental to existing reserves."
      }
    ],
    "dependency": "Evidence constraining incremental scenario losses and usable mitigation sufficiently to distinguish manageable buffers from material vulnerability.",
    "estimates": [],
    "facts": [
      {
        "refs": [
          "q3-balance"
        ],
        "statement": "Q3 gross customer loans were VND 868.473392tn."
      },
      {
        "refs": [
          "q3-bank-metrics"
        ],
        "statement": "Q2 to Q3 NPL rose from 1.15% to 1.36%, coverage fell from 125.5% to 107%, and Q3 CAR was 15%."
      }
    ],
    "judgment": "The sensitivity establishes potentially material pressure under Method A, without requiring a full capital plan. A static portfolio-wide shock lacks a supported stressed loss or migration rate and offsets. The plausible impact could range from manageable buffering to material vulnerability, so the band remains N/R.",
    "limitations": "Retained evidence only. October conclusions are historical context. November subsequent-event coverage is incomplete.",
    "methodology": "vn30-unified-research-methodology-v1.0",
    "rubric": "FH-STRESS",
    "support": [
      {
        "refs": [
          "q3-balance"
        ],
        "statement": "The sensitivity establishes potentially material pressure under Method A, without requiring a full capital plan. A static portfolio-wide shock lacks a supported stressed loss or migration rate and offsets. The plausible impact could range from manageable buffering to material vulnerability, so the band remains N/R."
      }
    ],
    "whyNoBand": "The sensitivity establishes potentially material pressure under Method A, without requiring a full capital plan. A static portfolio-wide shock lacks a supported stressed loss or migration rate and offsets. The plausible impact could range from manageable buffering to material vulnerability, so the band remains N/R."
  },
  "nrCode": "MATERIAL_ECONOMIC_INSUFFICIENCY",
  "points": null,
  "route": "CANONICAL"
}
```

### Applicable route definitions

```json
{
  "detailedRoute": "Canonical direct assessment where qualified; use exact source amendment.",
  "boundedFallback": "v1.2 public-data stress risk, max 4",
  "researchBands": [
    {
      "definition": "Evidence establishes an inability to withstand a severe plausible stress scenario.\n\nRequire strong economic evidence.\n\nDo not assign from missing information or an isolated extreme assumption.",
      "id": "CRITICAL_STRESS_FAILURE",
      "points": 0
    },
    {
      "definition": "Evidence establishes very weak stressed financial capacity and serious dependence on potentially adverse financial actions.\n\nDo not equate uncertain funding with confirmed distress.",
      "id": "SEVERE_FINANCIAL_FRAGILITY",
      "points": 1
    },
    {
      "definition": "Evidence establishes material financial pressure and vulnerability in a severe plausible stress scenario.\n\nRelevant evidence includes:\n\n- Significant deterioration in stressed cash generation.\n- Material negative stressed FCF.\n- Substantial debt maturity pressure.\n- Material sensitivity to accessible financial buffers.\n- Potential need to use reserves, adjust investment or obtain additional funding.\n\nThe analyst need not establish a specific future capital response or prove that the issuer will fail.\n\nThe vulnerability conclusion must be supported by actual stress calculations and economic evidence.\n\nUncertainty alone is insufficient.",
      "id": "MATERIAL_STRESS_VULNERABILITY",
      "points": 2
    },
    {
      "definition": "Evidence supports a meaningful financial buffer under stress, while material constraints remain.\n\nRequire affirmative evidence that the relevant financial pressures are economically manageable.",
      "id": "ADEQUATE_STRESS_BUFFER_WITH_MATERIAL_CONSTRAINTS",
      "points": 3
    },
    {
      "definition": "Evidence supports strong stressed financial capacity, substantial buffers and manageable funding pressure.\n\nRequire meaningful robustness against plausible sensitivity ranges.",
      "id": "STRONG_STRESS_RESILIENCE",
      "points": 4
    }
  ],
  "canonicalBands": [
    {
      "label": "Fails plausible stress",
      "max": 0,
      "min": 0
    },
    {
      "label": "Likely distressed financing",
      "max": 1,
      "min": 1
    },
    {
      "label": "Severe stress vulnerability",
      "max": 2,
      "min": 2
    },
    {
      "label": "Survives with material constraints",
      "max": 3,
      "min": 3
    },
    {
      "label": "Resilient with manageable constraints",
      "max": 4,
      "min": 4
    },
    {
      "label": "Robust survival without distressed capital actions",
      "max": 5,
      "min": 5
    }
  ],
  "approvedProxy": null,
  "rejApplicability": "GENERAL_RESEARCH_PRINCIPLES_ONLY"
}
```

```json
{
  "METHOD_A": {
    "bands": [
      {
        "label": "CRITICAL_STRESS_FAILURE",
        "max": 0,
        "min": 0
      },
      {
        "label": "SEVERE_FINANCIAL_FRAGILITY",
        "max": 1,
        "min": 1
      },
      {
        "label": "MATERIAL_STRESS_VULNERABILITY",
        "max": 2,
        "min": 2
      },
      {
        "label": "ADEQUATE_STRESS_BUFFER_WITH_MATERIAL_CONSTRAINTS",
        "max": 3,
        "min": 3
      },
      {
        "label": "STRONG_STRESS_RESILIENCE",
        "max": 4,
        "min": 4
      }
    ],
    "method": "WP2_1.2",
    "provisionalAllowed": false,
    "source": {
      "path": "docs/03 SCORING/WP2_FINANCIAL_HEALTH_ANALYST_RISK_v1.2.json",
      "sha256": "e6449f12c24109ec4997b5413b2998a2dd67052df423614a794c266cc093d79a"
    }
  }
}
```

### Frozen dependency locators

```json
{
  "historical-FH-STRESS": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/rubrics/6 and keyed /observations",
    "periodEnd": "2026-10-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_RESEARCH_CLOSURE.json",
      "sha256": "e6162faf1ea87617017bb88df0ea68ce21b956d77cbda720ddb1762e35146b64"
    },
    "qualification": "CONSERVATIVE context only; prior bands and evidence availability must be reassessed",
    "scope": "TCB historical research",
    "ticker": "TCB",
    "unit": "Mixed; use each observation’s declared unit"
  },
  "q3-balance": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/fhBS/q3Financial",
    "periodEnd": "2026-09-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json",
      "sha256": "82750892a4a021f3058c9a04cceaaebb53f785f79335ef93bbe0467fd9537403"
    },
    "qualification": "VERIFIED retained reviewed values; financial PDF pages 7–8",
    "scope": "Consolidated Q3 balance sheet",
    "ticker": "TCB",
    "unit": "million VND"
  },
  "q3-bank-metrics": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/fhBS/issuerMetrics",
    "periodEnd": "2026-09-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json",
      "sha256": "82750892a4a021f3058c9a04cceaaebb53f785f79335ef93bbe0467fd9537403"
    },
    "qualification": "CONSERVATIVE reported measures; funding and capital review required",
    "scope": "Consolidated issuer CAR, Tier 1, NPL, coverage, CASA and regulatory LDR",
    "ticker": "TCB",
    "unit": "percent"
  },
  "h1-bank": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/facts and /documents",
    "periodEnd": "2026-06-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_BANK_SOURCE_CATALOG.json",
      "sha256": "7d66de64ca315f34baf272fb27b0edb1cac8c3cac0f0919f7ef71d5489fb3d12"
    },
    "qualification": "VERIFIED historical mapped facts only",
    "scope": "Consolidated H1 financial and regulatory capital disclosures",
    "ticker": "TCB",
    "unit": "million VND and percent as declared"
  },
  "h1-statement-pdf": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "Physical pages 8–9 and 11 for mapped facts; page 68 for distributions",
    "periodEnd": "2026-06-30",
    "pin": {
      "path": "data/manual-download/TCB/TCB__FINANCIAL__2026H1__CONSOLIDATED__4669008f5b9f.pdf",
      "sha256": "4669008f5b9f3f3504997fd1f7a08a786d250999a8f8de583fa0f08725aece45"
    },
    "qualification": "VERIFIED retained document bytes; use only reviewed locators or qualify new mappings",
    "scope": "CONSOLIDATED",
    "ticker": "TCB",
    "unit": "million VND"
  },
  "h1-capital-pdf": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "H1 consolidated regulatory capital and capital adequacy tables",
    "periodEnd": "2026-06-30",
    "pin": {
      "path": "data/manual-download/TCB/TCB__REGULATORY_CAPITAL__2026H1__CONSOLIDATED__96eb45c3fb1b.pdf",
      "sha256": "96eb45c3fb1b16eda3582aed795e7eaacaf53a41090cec85edfafef533fb6b91"
    },
    "qualification": "VERIFIED retained document bytes; use only reviewed locators or qualify new mappings",
    "scope": "CONSOLIDATED",
    "ticker": "TCB",
    "unit": "percent and declared monetary unit"
  },
  "q3-statement-pdf": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "Physical pages 7–8 and 10 for verified balance and parent profit",
    "periodEnd": "2026-09-30",
    "pin": {
      "path": "data/manual-download/TCB/TCB__FINANCIAL__2026Q3__CONSOLIDATED__fd82d64db310.pdf",
      "sha256": "fd82d64db310dbdbbbf8a60ae092025eeac42717fe9ad9ce26622103237b0199"
    },
    "qualification": "VERIFIED retained document bytes; use only reviewed locators or qualify new mappings",
    "scope": "CONSOLIDATED",
    "ticker": "TCB",
    "unit": "million VND"
  }
}
```

## GQ-FWD

Revised proposal canonical digest `7eef034550de6239155b0843eb6f5999530710ef8699a0ceaac56c6bb26ad652`.

```json
{
  "judgment": {
    "band": null,
    "calculations": [
      {
        "refs": [
          "q3-statement-pdf"
        ],
        "statement": "Reported 9M common-parent profit grew about 18.0% year on year, before normalization."
      }
    ],
    "confidence": [
      1,
      0,
      1,
      0,
      1
    ],
    "counterevidence": [
      {
        "refs": [
          "q3-bank-metrics"
        ],
        "statement": "NPL increased 0.21 percentage points and CASA fell 2.8 points from Q2. Repricing and provision costs may absorb gains."
      }
    ],
    "dependency": "Evidence of persistence or recurrence for a material growth driver, with enough counterevidence to separate cyclical benefit from a durable opportunity.",
    "estimates": [],
    "facts": [
      {
        "refs": [
          "q3-statement-pdf"
        ],
        "statement": "Consolidated Q3 results show 9M parent profit of VND 21.964072tn versus VND 18.614668tn in the comparative period."
      },
      {
        "refs": [
          "q3-bank-metrics"
        ],
        "statement": "Q3 CAR was 15% and reported regulatory LDR 77.7%, while CASA and coverage fell."
      }
    ],
    "judgment": "Method A can use durable demand and franchise expansion with financing uncertainty. Actual reported earnings growth shows opportunity, and capital supports capacity. The eligible forward evidence does not distinguish sustained customer or fee expansion from transient margin, provision or volume effects. A limited or moderate multiyear opportunity band cannot yet be selected on this evidence.",
    "limitations": "Retained evidence only. October conclusions are historical context. November subsequent-event coverage is incomplete.",
    "methodology": "vn30-unified-research-methodology-v1.0",
    "rubric": "GQ-FWD",
    "support": [
      {
        "refs": [
          "q3-statement-pdf"
        ],
        "statement": "Method A can use durable demand and franchise expansion with financing uncertainty. Actual reported earnings growth shows opportunity, and capital supports capacity. The eligible forward evidence does not distinguish sustained customer or fee expansion from transient margin, provision or volume effects. A limited or moderate multiyear opportunity band cannot yet be selected on this evidence."
      }
    ],
    "whyNoBand": "Method A can use durable demand and franchise expansion with financing uncertainty. Actual reported earnings growth shows opportunity, and capital supports capacity. The eligible forward evidence does not distinguish sustained customer or fee expansion from transient margin, provision or volume effects. A limited or moderate multiyear opportunity band cannot yet be selected on this evidence."
  },
  "nrCode": "MATERIAL_ECONOMIC_INSUFFICIENCY",
  "points": null,
  "route": "CANONICAL"
}
```

### Applicable route definitions

```json
{
  "detailedRoute": "Canonical direct assessment where qualified; use exact source amendment.",
  "boundedFallback": "Forward growth profile max 4",
  "researchBands": [
    {
      "band": "STRUCTURAL_DECLINE_OUTLOOK",
      "definition": "Evidence supports persistent structural decline in addressable demand, competitive relevance or operating economics.\n\nDo not assign solely from a cyclical downturn.",
      "points": 0
    },
    {
      "band": "WEAK_OR_STAGNANT_GROWTH_OUTLOOK",
      "definition": "Evidence supports weak demand visibility, likely stagnation or material execution deterioration.",
      "points": 1
    },
    {
      "band": "LIMITED_OR_CYCLICAL_GROWTH_OUTLOOK",
      "definition": "Evidence supports limited growth opportunities or growth substantially dependent on temporary cyclical conditions.\n\nRequire actual evidence of limitations.",
      "points": 2
    },
    {
      "band": "MODERATE_GROWTH_OUTLOOK_WITH_MATERIAL_CONSTRAINTS",
      "definition": "Multiple public evidence families support positive multi-year growth opportunities.\n\nMaterial uncertainty may remain in:\n\n- Contract conversion.\n- Reinvestment efficiency.\n- Execution.\n- Margin durability.\n- Financing capacity.\n\nDo not require verification of the complete future funding plan.\n\nDo not claim self-funded growth or confirmed liquidity adequacy.",
      "points": 3
    },
    {
      "band": "GOOD_PUBLIC_GROWTH_RUNWAY",
      "definition": "Strong public evidence supports attractive growth opportunities, repeated execution and credible economic capacity to expand.\n\nMaterial funding, reinvestment and margin risks must be sufficiently bounded.\n\nDo not award 4 merely because reported growth or new contracts are strong.",
      "points": 4
    }
  ],
  "canonicalBands": [
    {
      "label": "Structural decline",
      "max": 0,
      "min": 0
    },
    {
      "label": "Weak visibility/stagnation",
      "max": 1,
      "min": 1
    },
    {
      "label": "Limited/cyclical",
      "max": 2,
      "min": 2
    },
    {
      "label": "Moderate visibility",
      "max": 3,
      "min": 3
    },
    {
      "label": "Good runway",
      "max": 4,
      "min": 4
    },
    {
      "label": "High-confidence attractive multi-year runway",
      "max": 5,
      "min": 5
    }
  ],
  "approvedProxy": null,
  "rejApplicability": "GENERAL_RESEARCH_PRINCIPLES_ONLY"
}
```

```json
{
  "METHOD_A": {
    "bands": [
      {
        "label": "STRUCTURAL_DECLINE_OUTLOOK",
        "max": 0,
        "min": 0
      },
      {
        "label": "WEAK_OR_STAGNANT_GROWTH_OUTLOOK",
        "max": 1,
        "min": 1
      },
      {
        "label": "LIMITED_OR_CYCLICAL_GROWTH_OUTLOOK",
        "max": 2,
        "min": 2
      },
      {
        "label": "MODERATE_GROWTH_OUTLOOK_WITH_MATERIAL_CONSTRAINTS",
        "max": 3,
        "min": 3
      },
      {
        "label": "GOOD_PUBLIC_GROWTH_RUNWAY",
        "max": 4,
        "min": 4
      }
    ],
    "method": "WP3_1.0",
    "provisionalAllowed": false,
    "source": {
      "path": "docs/03 SCORING/WP3_GROWTH_QUALITY_AMENDMENT_v1.0.json",
      "sha256": "715ee68d51ba9c3183d1c1fa7696f305d3ab8bd4bb730f373f9b4ef1d3029b96"
    }
  }
}
```

### Frozen dependency locators

```json
{
  "historical-GQ-FWD": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/rubrics/8 and keyed /observations",
    "periodEnd": "2026-10-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_RESEARCH_CLOSURE.json",
      "sha256": "e6162faf1ea87617017bb88df0ea68ce21b956d77cbda720ddb1762e35146b64"
    },
    "qualification": "CONSERVATIVE context only; prior bands and evidence availability must be reassessed",
    "scope": "TCB historical research",
    "ticker": "TCB",
    "unit": "Mixed; use each observation’s declared unit"
  },
  "q3-balance": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/fhBS/q3Financial",
    "periodEnd": "2026-09-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json",
      "sha256": "82750892a4a021f3058c9a04cceaaebb53f785f79335ef93bbe0467fd9537403"
    },
    "qualification": "VERIFIED retained reviewed values; financial PDF pages 7–8",
    "scope": "Consolidated Q3 balance sheet",
    "ticker": "TCB",
    "unit": "million VND"
  },
  "q3-bank-metrics": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/fhBS/issuerMetrics",
    "periodEnd": "2026-09-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json",
      "sha256": "82750892a4a021f3058c9a04cceaaebb53f785f79335ef93bbe0467fd9537403"
    },
    "qualification": "CONSERVATIVE reported measures; funding and capital review required",
    "scope": "Consolidated issuer CAR, Tier 1, NPL, coverage, CASA and regulatory LDR",
    "ticker": "TCB",
    "unit": "percent"
  },
  "q3-statement-pdf": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "Physical pages 7–8 and 10 for verified balance and parent profit",
    "periodEnd": "2026-09-30",
    "pin": {
      "path": "data/manual-download/TCB/TCB__FINANCIAL__2026Q3__CONSOLIDATED__fd82d64db310.pdf",
      "sha256": "fd82d64db310dbdbbbf8a60ae092025eeac42717fe9ad9ce26622103237b0199"
    },
    "qualification": "VERIFIED retained document bytes; use only reviewed locators or qualify new mappings",
    "scope": "CONSOLIDATED",
    "ticker": "TCB",
    "unit": "million VND"
  }
}
```

## IC-CYCLE

Revised proposal canonical digest `52f538960c3ae3c934f4ea01f6bb5a49351c1d6de7ecfa7ef65f0587e9169ffe`.

```json
{
  "judgment": {
    "band": null,
    "calculations": [
      {
        "refs": [
          "q3-statement-pdf",
          "q3-bank-metrics"
        ],
        "statement": "Reported nine-month parent profit was approximately 18% higher; Q2 to Q3 NPL rose 0.21 percentage points and CASA fell 2.8 points."
      }
    ],
    "confidence": [
      2,
      1,
      1,
      1,
      1
    ],
    "counterevidence": [
      {
        "refs": [
          "historical-IC-CYCLE",
          "q3-bank-metrics"
        ],
        "statement": "The historical record flags missing migration, margin and funding sensitivity. Capital resilience addresses financial capacity but does not establish cycle upside."
      }
    ],
    "dependency": "Sufficient attribution of earnings momentum or demand to the forward cycle to distinguish a genuine offset from coincident reported profit growth.",
    "estimates": [],
    "facts": [
      {
        "refs": [
          "q3-statement-pdf"
        ],
        "statement": "Nine-month parent profit increased on the comparable reported basis, while Q3 issuer credit and deposit metrics deteriorated."
      },
      {
        "refs": [
          "q3-bank-metrics"
        ],
        "statement": "Q3 NPL was 1.36%, coverage 107%, and CASA 35.5%."
      }
    ],
    "judgment": "Reported profit growth is an upside observation, but its cyclical or recurring source is unresolved. Higher NPL and weaker deposit mix support a downside channel. Method A mixed requires an affirmative economic upside cycle signal, and an adverse band also needs evidence of impaired normalized forward asymmetry. Retain N/R.",
    "limitations": "Retained evidence only. October conclusions are historical context. November subsequent-event coverage is incomplete.",
    "methodology": "vn30-unified-research-methodology-v1.0",
    "rubric": "IC-CYCLE",
    "support": [
      {
        "refs": [
          "q3-statement-pdf"
        ],
        "statement": "Reported profit growth is an upside observation, but its cyclical or recurring source is unresolved. Higher NPL and weaker deposit mix support a downside channel. Method A mixed requires an affirmative economic upside cycle signal, and an adverse band also needs evidence of impaired normalized forward asymmetry. Retain N/R."
      }
    ],
    "whyNoBand": "Reported profit growth is an upside observation, but its cyclical or recurring source is unresolved. Higher NPL and weaker deposit mix support a downside channel. Method A mixed requires an affirmative economic upside cycle signal, and an adverse band also needs evidence of impaired normalized forward asymmetry. Retain N/R."
  },
  "nrCode": "MATERIAL_ECONOMIC_INSUFFICIENCY",
  "points": null,
  "route": "CANONICAL"
}
```

### Applicable route definitions

```json
{
  "detailedRoute": "Canonical direct assessment where qualified; use exact source amendment.",
  "boundedFallback": "Cycle Exposure max 1",
  "researchBands": [
    {
      "band": "ADVERSE_CYCLE_EXPOSURE",
      "definition": "Evidence establishes material adverse economic exposure to the relevant cycle or structural deterioration.\n\nExamples may include:\n\n- Unsustainable peak profitability.\n- Demand contraction.\n- Material excess supply.\n- Deteriorating normalized economics.\n- Meaningful vulnerability to the expected industry downturn.\n\nRequire affirmative cycle-related evidence.\n\nMissing cycle data is insufficient.",
      "points": 0
    },
    {
      "band": "MIXED_OR_BALANCED_CYCLE_EXPOSURE",
      "definition": "Evidence supports meaningful positive and negative cycle-related economic signals.\n\nThe selected profile may retain uncertainty about exact cycle phase or normalized forward asymmetry.\n\nThe analyst must explain:\n\n- What economic cycle or demand pattern is relevant.\n- Which observations demonstrate potential upside.\n- Which observations demonstrate downside exposure.\n- Why the conclusion is mixed rather than clearly adverse.\n- Why favorable normalized forward asymmetry has not been established.\n\nDo not assign 1 automatically to non-cyclical businesses.\n\nDo not assign 1 solely because a definitive cycle classification is unavailable.",
      "points": 1
    }
  ],
  "canonicalBands": [
    {
      "label": "Adverse normalized forward asymmetry",
      "max": 0,
      "min": 0
    },
    {
      "label": "Balanced normalized forward asymmetry",
      "max": 1,
      "min": 1
    },
    {
      "label": "Favorable normalized forward asymmetry",
      "max": 2,
      "min": 2
    }
  ],
  "approvedProxy": null,
  "rejApplicability": "GENERAL_RESEARCH_PRINCIPLES_ONLY"
}
```

```json
{
  "METHOD_A": {
    "bands": [
      {
        "label": "ADVERSE_CYCLE_EXPOSURE",
        "max": 0,
        "min": 0
      },
      {
        "label": "MIXED_OR_BALANCED_CYCLE_EXPOSURE",
        "max": 1,
        "min": 1
      }
    ],
    "method": "WP4_1.0",
    "provisionalAllowed": false,
    "source": {
      "path": "docs/03 SCORING/WP4_INDUSTRY_COMPETITIVE_POSITION_AMENDMENT_v1.0.json",
      "sha256": "ef9a4a3e2af51c1ebe54566cf1167bdc7091474a0ebc0c7e5cb8659200b12cb1"
    }
  }
}
```

### Frozen dependency locators

```json
{
  "historical-IC-CYCLE": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/rubrics/12 and keyed /observations",
    "periodEnd": "2026-10-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_RESEARCH_CLOSURE.json",
      "sha256": "e6162faf1ea87617017bb88df0ea68ce21b956d77cbda720ddb1762e35146b64"
    },
    "qualification": "CONSERVATIVE context only; prior bands and evidence availability must be reassessed",
    "scope": "TCB historical research",
    "ticker": "TCB",
    "unit": "Mixed; use each observation’s declared unit"
  },
  "q3-balance": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/fhBS/q3Financial",
    "periodEnd": "2026-09-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json",
      "sha256": "82750892a4a021f3058c9a04cceaaebb53f785f79335ef93bbe0467fd9537403"
    },
    "qualification": "VERIFIED retained reviewed values; financial PDF pages 7–8",
    "scope": "Consolidated Q3 balance sheet",
    "ticker": "TCB",
    "unit": "million VND"
  },
  "q3-bank-metrics": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/fhBS/issuerMetrics",
    "periodEnd": "2026-09-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json",
      "sha256": "82750892a4a021f3058c9a04cceaaebb53f785f79335ef93bbe0467fd9537403"
    },
    "qualification": "CONSERVATIVE reported measures; funding and capital review required",
    "scope": "Consolidated issuer CAR, Tier 1, NPL, coverage, CASA and regulatory LDR",
    "ticker": "TCB",
    "unit": "percent"
  },
  "q3-statement-pdf": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "Physical pages 7–8 and 10 for verified balance and parent profit",
    "periodEnd": "2026-09-30",
    "pin": {
      "path": "data/manual-download/TCB/TCB__FINANCIAL__2026Q3__CONSOLIDATED__fd82d64db310.pdf",
      "sha256": "fd82d64db310dbdbbbf8a60ae092025eeac42717fe9ad9ce26622103237b0199"
    },
    "qualification": "VERIFIED retained document bytes; use only reviewed locators or qualify new mappings",
    "scope": "CONSOLIDATED",
    "ticker": "TCB",
    "unit": "million VND"
  }
}
```

## CA-REINV

Revised proposal canonical digest `7a9344e4d85af5b7d1b0d721deecd5877f913a1b1e1338aff3896e7e0103060d`.

```json
{
  "judgment": {
    "band": null,
    "calculations": [
      {
        "refs": [
          "incremental-rubric-review"
        ],
        "statement": "Technology spending rose about 31% alongside 6% higher average monthly operating income per employee. TCBS pretax profit grew roughly 50%. These are distinct outcome measures, not attributable returns."
      }
    ],
    "confidence": [
      1,
      0,
      1,
      0,
      1
    ],
    "counterevidence": [
      {
        "refs": [
          "incremental-rubric-review",
          "q3-balance"
        ],
        "statement": "Technology spending mixes expenditure classes and productivity measures are bank-wide. The IPO is a capital-market event, and TCBS earnings growth does not identify resources deployed or the effect of new allocation. Consolidated balances do not isolate either decision group."
      }
    ],
    "dependency": "A bounded economic linkage between management-selected deployment and observed outcomes across material groups, enough to separate reasonable mixed deployment from unsupported attribution.",
    "estimates": [],
    "facts": [
      {
        "refs": [
          "incremental-rubric-review"
        ],
        "statement": "Technology and infrastructure spending increased from about VND 2.9tn to VND 3.8tn. TCBS reported roughly VND 7.1tn pretax profit and completed an IPO. Techcom Life remained early-stage and was raising capital."
      }
    ],
    "judgment": "Technology deployment has an observed operating outcome but attribution is uncertain. TCBS has operating and execution outcomes, with an unresolved link to material new deployed capital. Techcom Life shows early execution and no mature outcome. Grouping improves the evidence inventory under REJ, but still does not support a portfolio-level reasonable mixed band or an adverse zero. Exact project IRRs are unnecessary.",
    "limitations": "Retained evidence only. October conclusions are historical context. November subsequent-event coverage is incomplete.",
    "methodology": "vn30-unified-research-methodology-v1.0",
    "rubric": "CA-REINV",
    "support": [
      {
        "refs": [
          "incremental-rubric-review"
        ],
        "statement": "Technology deployment has an observed operating outcome but attribution is uncertain. TCBS has operating and execution outcomes, with an unresolved link to material new deployed capital. Techcom Life shows early execution and no mature outcome. Grouping improves the evidence inventory under REJ, but still does not support a portfolio-level reasonable mixed band or an adverse zero. Exact project IRRs are unnecessary."
      }
    ],
    "whyNoBand": "Technology deployment has an observed operating outcome but attribution is uncertain. TCBS has operating and execution outcomes, with an unresolved link to material new deployed capital. Techcom Life shows early execution and no mature outcome. Grouping improves the evidence inventory under REJ, but still does not support a portfolio-level reasonable mixed band or an adverse zero. Exact project IRRs are unnecessary."
  },
  "nrCode": "MATERIAL_ECONOMIC_INSUFFICIENCY",
  "points": null,
  "route": "CANONICAL"
}
```

### Applicable route definitions

```json
{
  "detailedRoute": "Canonical direct assessment where qualified; use exact source amendment.",
  "boundedFallback": "REJ portfolio-level band 1; preserve distinct maximum prerequisite",
  "researchBands": [
    "0 repeated weak/destructive",
    "1 economically reasonable mixed portfolio deployment",
    "2 consistently accretive with existing maximum prerequisites"
  ],
  "canonicalBands": [
    {
      "label": "Repeated value destruction",
      "max": 0,
      "min": 0
    },
    {
      "label": "Mixed/acceptable",
      "max": 1,
      "min": 1
    },
    {
      "label": "Consistently accretive",
      "max": 2,
      "min": 2
    }
  ],
  "approvedProxy": "PX04",
  "rejApplicability": "APPROVED_RUBRIC_ROUTE"
}
```

```json
{
  "REJ": {
    "method": "reasoned-economic-judgment-v1.0",
    "provisionalAllowed": true,
    "source": {
      "path": "docs/03 SCORING/REJ_OWNER_APPROVAL.json",
      "sha256": "6a0b9794e67e074c953411cb7c2c74b4c4dd8d2364db62593656ebd8aa466258"
    }
  }
}
```

### Frozen dependency locators

```json
{
  "historical-CA-REINV": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/rubrics/19 and keyed /observations",
    "periodEnd": "2026-10-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_RESEARCH_CLOSURE.json",
      "sha256": "e6162faf1ea87617017bb88df0ea68ce21b956d77cbda720ddb1762e35146b64"
    },
    "qualification": "CONSERVATIVE context only; prior bands and evidence availability must be reassessed",
    "scope": "TCB historical research",
    "ticker": "TCB",
    "unit": "Mixed; use each observation’s declared unit"
  },
  "q3-balance": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/fhBS/q3Financial",
    "periodEnd": "2026-09-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FH_BS_CA_DIL_CUTOFF_REVIEW.json",
      "sha256": "82750892a4a021f3058c9a04cceaaebb53f785f79335ef93bbe0467fd9537403"
    },
    "qualification": "VERIFIED retained reviewed values; financial PDF pages 7–8",
    "scope": "Consolidated Q3 balance sheet",
    "ticker": "TCB",
    "unit": "million VND"
  },
  "incremental-rubric-review": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "/sources, /incrementalReturns, /esopBreakEvenSensitivity and /rubrics",
    "periodEnd": "2026-10-30",
    "pin": {
      "path": "docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_REMAINING_FIVE_RUBRIC_RESEARCH_REVIEW.json",
      "sha256": "641e6a8d1de4f11918c035ffa6b51fbb0524a2de0d2b1b9248401b37de45a814"
    },
    "qualification": "CONSERVATIVE context only; prior bands and evidence availability must be reassessed",
    "scope": "TCB historical research",
    "ticker": "TCB",
    "unit": "Mixed; use each observation’s declared unit"
  },
  "q3-statement-pdf": {
    "availableBy": "2026-11-22",
    "cutoff": "2026-11-30",
    "locator": "Physical pages 7–8 and 10 for verified balance and parent profit",
    "periodEnd": "2026-09-30",
    "pin": {
      "path": "data/manual-download/TCB/TCB__FINANCIAL__2026Q3__CONSOLIDATED__fd82d64db310.pdf",
      "sha256": "fd82d64db310dbdbbbf8a60ae092025eeac42717fe9ad9ce26622103237b0199"
    },
    "qualification": "VERIFIED retained document bytes; use only reviewed locators or qualify new mappings",
    "scope": "CONSOLIDATED",
    "ticker": "TCB",
    "unit": "million VND"
  }
}
```
