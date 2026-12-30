# Privacy Release Utility Workbench

**AI-assisted independent synthetic technical demonstration** for data governance and privacy engineering. A release can meet a minimum class size while still concentrating a category; stronger screening can also disproportionately remove small districts. This lab compares those trade-offs on generated fictional records only. It does not identify people, accept external datasets or release record-level microdata.

## Run locally
Python 3.12, no API keys or external calls.
```sh
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# Unix: source .venv/bin/activate
python -m pip install -r requirements.txt
python release.py
python -m unittest -v
uvicorn app:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000. Choose scenario, seed, minimum class size and maximum category dominance. Compare six policies, drill into original district retention and export an aggregate policy summary.

## Method
6,000 fictional service records per seed. Region probabilities deliberately differ; age and tenure are simulated, and category probabilities depend on age. In stress, districts F–H have 97% probability of the routine category, demonstrating concentration. No actual people, client or employer records.

An equivalence class is the group of rows with identical generalized synthetic district, age and tenure:
- Fine: original district, integer age and tenure.
- Balanced: original district, fixed five-year bins.
- Coarse: adjacent district pairs, fixed ten-year bins.

Two policies: k-only retains whole classes with at least k rows; joint also requires the largest category fraction to be no greater than the chosen maximum. Report the proportion of retained records in classes exceeding that threshold. It is an observed concentration diagnostic, not a probability a person is identified. The joint condition has zero such violations **by construction**, not evidence of anonymity.

Utility: retained population, total variation (half L1 distance) between original and retained overall category proportions, largest minus smallest original-district retention; normalized resolution loss (mean of (bin width−1)/(original domain width−1) for three fields). Resolution is an explicitly chosen proxy, not general information loss; tail bins can be narrower than nominal width. If nothing remains, no distribution or resolution metric is reported. Region-level output is aggregate synthetic QA only. A release requiring real population coverage or privacy assurance needs a separate process.

## Measured benchmark
16 paired seeds (52000–52015), 6,000 synthetic rows per seed, k=5, maximum category share 80%. Averages across experiments; full values in benchmark.json.

| Stress policy | Retention | Retained records in high-concentration classes | District retention gap | Category TV |
|---|---:|---:|---:|---:|
| Fine k-only | 19.31% | 8.79% | 33.69 pp | 2.67% |
| Balanced k-only | 94.27% | 10.50% | 71.89 pp | 0.73% |
| Balanced joint | 84.36% | 0% | 97.70 pp | 5.38% |
| Coarse k-only | 99.72% | 7.13% | 3.55 pp | 0.06% |
| Coarse joint | 92.61% | 0% | 99.76 pp | 2.85% |

Resolution-loss proxy is 0 for fine, 4.37% balanced and 14.60% coarse. Under heterogeneous categories, balanced joint retention is 92.83% and coarse joint 99.53%. The high stress gap is a deliberate consequence of concentration in small fictional districts. Do not treat greater suppression as greater overall privacy or automatic suitability.

## Architecture and API
```
Seeded synthetic generator → deterministic binning → class diagnostics
  → whole-class retention → aggregate utility and district representation
  → FastAPI JSON/CSV → responsive review dashboard
```
```sh
curl 'http://127.0.0.1:8000/api/review?scenario=homogeneous&seed=44&k=5&max_share=0.8'
curl 'http://127.0.0.1:8000/api/benchmark'
curl 'http://127.0.0.1:8000/api/evidence.csv'
```
Inputs are bounded. CSV only contains aggregate policy summaries, not records or individually identifying information. Tests verify deterministic generation, class policy boundaries, distribution differences, retention conservation, benchmark regeneration, API and static serving. No authentication, release endpoint or persistence. Interactive browser QA has not been verified.

## Governance limits
Class size and category concentration are narrow diagnostics. They do not prevent inference using auxiliary data, repeated releases, linkage, membership disclosure or unmodeled quasi-identifiers, and are not differential privacy. They do not establish compliance or legal anonymization. Real release review should consider necessity, authorization, privacy impact, data minimization, attack models reviewed by privacy specialists, purpose-specific utility, fairness, independent review and controlled environments. No actual personal or confidential data should be entered here.

Public visibility is not a license grant. No root license supplied; third-party dependencies retain their own licenses.
