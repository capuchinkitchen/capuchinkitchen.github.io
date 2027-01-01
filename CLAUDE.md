# Capuchin Family Kitchen site

Static site. `build.py` generates the HTML; styles live in `assets/site.css`.
See `README.md` for the page list.

## Generated HTML

- Never hand-edit generated HTML. Change `build.py`, then run `python3 build.py`.
- `build.py` generates every HTML page except `r/index.html` (the `/r`
  shortcut), which is edited directly.
- The San Francisco and Oakland resource pages are set aside, not deleted. Their
  code stays in `build.py` behind `PUBLISH_RESOURCES`.
- After a build, use `git diff` to confirm that only the intended HTML changed.

## Explaining changes

I'm a backend engineer with very limited front-end experience. Explain visual
choices in plain language: what changes on screen and why, with any CSS or
design terms defined.

## Checking changes

Check every change at both phone and desktop widths. The layout switches at
760px (see the `@media` rule in `assets/site.css`), so check one width on each
side, such as 375px and 1280px.

Preview with `python3 -m http.server 8000`, then open
http://localhost:8000/.

## Git

- Never make any changes with git: no commits, branch creation or switching,
  staging, stashing, restoring, merging, pulling or pushing. I handle all
  version control manually.
- Read-only commands such as `git status`, `git diff` and `git log` are fine.
- While we're prototyping, most work happens directly on `main`. Pushing `main`
  makes the changes live on the public site, so finish the phone and desktop
  checks before telling me a change is ready.
