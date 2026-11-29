# Signal Room — instructions for the daily edition

**Language: everything is written in English.** The site and every edition in `data/` are in English; never write a new edition in French, even if the task prompt or the sources are in French.

When writing `data/YYYY-MM-DD.json`:
- `headline`, `summary`, section `title`/`intro`, item `title`/`body`/`country`/`stage`/`investors`/`amount` and French source titles are all in natural, concise US English (VC newsletter tone).
- Amounts in English format: `$2.2M (≈ €1.9M)`, `€57M`, `£2.3M`, `€50B`, `€800K`; "Not disclosed" when unknown.
- Countries in English with the city in parentheses: `UK (London)`, `Germany (Berlin)`, `Spain (Barcelona)`, `US`.
- Stages: `Pre-seed`, `Seed`, `Series A`…; investors use "and" / "including"; dates in prose like "November 25" or "Nov 25"; quotes “ ”.
- Keep the existing JSON schema and section keys (`signals`, `eu`, `us`, `vc`, `ai`, `read`, `hiring`) unchanged; only set `fit` on items that are real top picks.
- `hiring` ("They raised, they'll hire") items may also carry `roles` (open roles relevant to business school graduates, checked on the careers page, in English) and `careers` (HTTPS link to the company's careers page).
- Commit message: `Edition YYYY-MM-DD`.

Other data files (English, same conventions):
- `data/board.json` (startup job board): `{"updated":"YYYY-MM-DD","companies":[{name, website, what, amount, stage, date, sector, country, careers, verified, roles}]}`. Add newly funded European startups that are hiring, found with BOTH the press and Specter (search `funding_rounds` for recent Seed to Series B rounds in Europe, then `get_company_profile` for description, LinkedIn and headcount; prefer companies with a "Headcount Surge" highlight). When no careers page is verified, use the company's LinkedIn jobs page (`https://www.linkedin.com/company/<slug>/jobs/`) from Specter; `verified: true` only when roles were checked on the real careers page (then `careers` is that page and `roles` lists business roles); otherwise `careers` is a Welcome to the Jungle search link. Drop companies whose round is older than about 6 months. Update `updated`.
- `data/stats.json` (data room charts) and `data/escp.json` (ESCP alumni founders): refresh only when a new source period is available; never invent numbers.
