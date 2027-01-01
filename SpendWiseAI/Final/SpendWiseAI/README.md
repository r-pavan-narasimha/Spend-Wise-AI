# SpendWise AI

EnCode 2027 · Spend It Right · Local prototype

## Run the application

Use Python 3.13. On the original Windows machine, double-click Start.cmd and open http://127.0.0.1:8187 after the server starts. Press Ctrl+C to stop it. The launcher tries the local MiniLM cache first.

On a fresh machine run these commands from the project folder.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

The first normal launch needs access to Hugging Face for sentence-transformers/all-MiniLM-L6-v2 unless already cached. No manager text goes to a remote inference service. Set RULES_ONLY=1 to run with deterministic parsing and no model download. That mode lacks semantic intent matching. The trained numerical model always runs.

## Try a complete decision

1. Click Sunscreen launch. Expect four posts, ₹969,000 simulated spend and 85,537 projected day 2 views.
2. Ask “Why C049?” to compare the best allocation without that creator. Try Include or Remove and Undo.
3. Enter “Cut to ₹6 lakh and avoid risk”. Expect C065 and C125, ₹561,000 allocated and 65,215 projected views.
4. Approve the plan, reload, select Saved plan and print to PDF. Approval replaces one local browser record, including the brief. Clear browser site data to delete it. Approval never contacts creators or buys ads.

## System design

The standalone browser client in index.html posts a list of up to 30 messages to FastAPI at POST /plan. No database or cloud account is required. app.py replays the conversation on each request. MiniLM scores campaign themes, policy and creator actions against example sentences. Explicit language takes priority for common commands. Numerical outputs and explanations use verified calculations and templates. This is a bounded planning assistant, not a general chat system. Review the inferred theme and policy after each revision. It assumes awareness measured by views, cannot verify audience demographics and does not model sales, sponsorship effects or audience overlap.

Influencer Intel uses model.json to score each creator from three completed posts. Trend Scout compares median day 2 counts by category in the seven days ending Dec 2 and the previous week. The percentage adjustment is capped at ±10. Campaign Auditor restricts the pool by topic and flags a high-to-low ratio over five (denominator floor one). Flags request review and imply no misconduct.

planner.py uses exact zero-one knapsack over reachable spending totals. The budget is a ceiling. Each channel offers one post. Balanced multiplies each forecast by its category weight and applies a 35% penalty for flagged channels. Safe excludes those channels and averages the central and lower forecasts before weighting. Aggressive retains trend weighting but ignores volatility. Pinned creators consume budget first. The interface reports original predictions, never adjusted preference scores.

## Data provenance

Gustav Sloth (2025), [YouTube Videos With View Count Time Series](https://zenodo.org/records/14602718), DOI 10.5281/zenodo.14602718, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The adapted data retain this attribution and license. posts.csv contains 40,543 anonymized records from the 62,389-row videos.pkl archive. We removed names, links, titles and video IDs, dropped flagged, duplicate and incomplete records, grouped by channel display name and retained day 2 counts. Display names can collide. No creators were contacted. Source data are a historical sample of public videos. Account visibility today was not checked.

To rebuild posts.csv, obtain videos.pkl from the linked record outside this directory and run python prepare.py ../videos.pkl. The importer checks the published file checksum and maps dataframe objects to inert stubs. Do not substitute untrusted archives. Raw files must stay outside the submission.

## Reproduce results

Use the activated Python environment from the project directory.

```text
python train.py
python benchmark.py
python -m unittest -v
```

Training uses only NumPy and the included CSV. The optional benchmark downloads HuggingFaceTB/SmolLM2-135M-Instruct or accepts a local model directory as its first argument. Saved sample.json and guesses.json permit offline inspection. The separate report and video are fixed records of the submitted run.

- Train on labels available before Nov 29, 2024. Calibrate on posts starting Nov 29 or later and ending before Dec 3. Test on posts starting Dec 3 or later. Exclude overlapping windows. Dates are UTC calendar observations. The archive lacks exact publication timestamps. Day 2 means two calendar days after first observation. The lagged features strictly precede the next observed date, which cannot guarantee pre-publication availability.
- Fit least squares to log1p counts using chronological and sorted lags plus intercept. Predict by reversing the transform. Calibrate a symmetric absolute log-residual radius on 78 rows. Per-post ranges target 80% marginal coverage, with no portfolio guarantee.
- metrics.json records 1,384 test rows. Model MAE was 16,928 views versus 22,701 for the three-post average. Coverage was 82.73%. The initial three-day experiment had only 47 training rows. We revised the horizon and split after exploratory analysis. These are exploratory results, without external validation.
- On 100 test rows sampled with seed 27, SmolLM2 selected one of five shuffled estimates from 0.25 to 2 times the mean. It received the same three counts. Its MAE was 26,359.05 versus 13,580.52 for our model and 22,094.68 for the recent mean. The comparison only applies to this constrained small language model.
- Replay uses 214 channels with a later observed post and sufficient history. catalog.json contains inputs and scores. outcomes.json contains actual next observations isolated from the web app. Prices in thousands of rupees equal round(55 + min(245, sqrt(subscribers)/7)). Subscriber counts may be later snapshots. Both methods share prices, budget and pool. The follower baseline takes the largest subscriber count that still fits. The planner recorded 2,535,413 views versus 119,544 in one open-pool replay. One creator delivered 62% of the planner total. Availability selection, limited calibration and outliers constrain interpretation.

## Local submission status

The ZIP contains this runnable source, anonymized data, model, evidence, five-page PDF and two-minute captioned silent demo. No GitHub repository or public deployment was created. The contest requires accessible links before submission. Do not present localhost as a public URL.

## Sensitivity analysis

Run python stress.py from this folder to regenerate sensitivity.csv. We varied the budget (₹3, ₹6 and ₹10 lakh) for all seven pools and repeated the exercise without the largest realized contributor. Both methods rerun from scratch each time. Balanced won 15, tied 4 and lost 2 comparisons in the original pool. Without C065 the counts were 17, 2 and 2. These are overlapping variations of one historical date, not independent trials. The Beauty plan at ₹10 lakh recorded 1,663,214 views against 1,649,362 for the follower strategy. At ₹6 lakh the two methods picked identical channels. The much larger open-pool gap does not describe the sunscreen case.

The strategies panel compares all feasible policies under the same constraints. Ask Why C049? to see the exact substitute basket and use a request like Cut by 40% to revise the current budget.

