# theconcretecfo.com

The public website for The Concrete CFO, by Pour Profit CFO Group (a DBA of Freedom Bookkeeping
Plus). A landing page and the free Get Out of Bed Cost check for concrete contractors.

- `handoff/`: the approved prototypes and the build spec, kept as the record of what the owner
  approved. `handoff/reference/` is a phase-2 tool: it is not deployed.
- `site/`: the website itself, plain HTML and its files. `/` is the landing page, `/check` the
  free check, `/privacy` the privacy policy (approved 2026-12-04, rewritten from the 2026-12-10 legal research; the Meta Pixel is on, and every page that runs it links to `/privacy` in its footer), `/tools` the list of
  free calculators (linked from the home page header), `/late-truck` the Late Truck Cost calculator.
- `site/config.js`: the one setting to turn on the Meta (Facebook) Pixel. Empty today, so nothing
  loads from Facebook. Turn it on only after the privacy page is approved.
- `site/t.js`: anonymous usage counts (page views, check steps, booking clicks) sent to this site's
  own `/api/event`. No cookies, no outside analytics company, never a name or answer.
- Leads: when someone asks for their number, the check shows it at once, then sends their answers
  and contact details to `/api/lead`. `/api/` is answered by a separate app (Cloudflare's tunnel
  sends it there), not by this site.
- `tools/og.py`: draws the share image (`site/og.png`) and the icons. Run `python3 -I tools/og.py`
  again only if the headline or colours change (needs Pillow and fontTools).
- `tests/`: `python3 tests/test_site.py` checks the pages; `node tests/calc.test.js` checks the
  check's math against the test cases in `handoff/SPEC.md` §7. The pipeline runs both.
- `Dockerfile`, `nginx.conf`: serves `site/` with unprivileged nginx on port 8080.
- `.github/workflows/pipeline.yml`: calls Jenn's shared pipeline (`jennpcfo/ci`): tests every pull
  request; on merge, publishes the image and pins it in `deploy/kustomization.yaml`.
- `deploy/`: what runs on Jenn's cluster. Argo CD deploys it from here. To ship a change: merge the
  pull request. The pipeline does the rest.
