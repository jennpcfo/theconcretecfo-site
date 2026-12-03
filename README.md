# theconcretecfo.com

The public website for The Concrete CFO, by Pour Profit CFO Group (a DBA of Freedom Bookkeeping
Plus). A landing page and the free Get Out of Bed Cost check for concrete contractors.

- `handoff/`: the approved prototypes and the build spec, kept as the record of what the owner
  approved. `handoff/reference/` is a phase-2 tool: it is not deployed.
- `site/`: the website itself, plain HTML and its files. `/` is the landing page, `/check` the
  free check, `/privacy` the privacy policy (a draft until the owner and counsel approve it).
- `Dockerfile`, `nginx.conf`: serves `site/` with unprivileged nginx on port 8080.
- `.github/workflows/pipeline.yml`: calls Jenn's shared pipeline (`jennpcfo/ci`): tests every pull
  request; on merge, publishes the image and pins it in `deploy/kustomization.yaml`.
- `deploy/`: what runs on Jenn's cluster. Argo CD deploys it from here. To ship a change: merge the
  pull request. The pipeline does the rest.
