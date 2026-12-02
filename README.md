# Website Rebuilder (UK demo and pitch workflow)

A Claude Code skill and a few small scripts for a website design agency: find genuine UK businesses with a weak or missing website, verify the lead with evidence, build a high-quality website demo, and produce a pitch package.

Fork of [pantheonmarketing/claude-website-rebuilder](https://github.com/pantheonmarketing/claude-website-rebuilder), adapted for UK prospecting with stricter evidence and no-invention rules.

## Two workflows

- **A. Outdated website:** a genuine redesign, with a pitch card showing the current site next to the proposed one.
- **B. No independent website:** a new concept, with a pitch card showing the verified current online presence next to the proposed site. No "before" screenshot is faked.

## Setup

```bash
bash scripts/setup.sh
```

Installs the pinned Python package (`requirements.txt`) and reuses an existing Chromium (the one pre-installed in Claude Code on the web, or `CHROME_PATH`). Run it at the start of each new cloud session.

Check everything works with the fictional example:

```bash
bash scripts/test_example.sh
```

## Use it

Open Claude Code in this repository. The skill in `.claude/skills/website-rebuilder/` loads automatically. Then, for example:

> Find one strong prospect: a roofer in Leeds with an outdated website. Show me the evidence before building.

> Check whether <business name>, Leeds really has no website.

Claude stops for your approval before building, before sharing anything, and never contacts a business.

## What's in here

| Path | What |
|---|---|
| `.claude/skills/website-rebuilder/SKILL.md` | The workflow: find, verify, collect facts, build, check, pitch |
| `templates/prospect.template.json` | The evidence record for one prospect |
| `scripts/score_sites.py` | Score URLs for how outdated they look |
| `scripts/alive_check.py` | Domain, certificate and social signals for a site |
| `scripts/scrape_site.py` | Read the text, links and image list of an existing site |
| `scripts/validate.py` | Gate: every claim sourced and dated, nothing invented in the demo |
| `scripts/shoot.py` | Screenshots at any widths (`--widths 375,390,768,1440`) plus page checks, scroll video |
| `scripts/pitch_card.py` | Before/after pitch card (workflow A or B); `--full` adds the list of improvements |
| `scripts/netlify_zip.sh` | Package a checked demo as a Netlify-ready zip |
| `scripts/companies_house.py` | Optional company lookup (needs a free API key) |
| `branding.json` | Agency name, card colour and labels. Override in `branding.local.json` |
| `examples/brackenfold-roofing/` | A fictional roofer used as the end-to-end test |

## Privacy and conduct

- Real prospect data lives in `prospects/`, which is git-ignored. Do not commit it.
- No invented testimonials, prices, ratings, qualifications or results. Unconfirmed items are visibly marked placeholders.
- Do not reuse a business's photos or logo without permission. Stock photos must be licensed for commercial use, labelled as stock and recorded in an asset manifest.
- A `noindex` tag is not privacy. Share demos only with the owner, behind a password where you host them, and only after you decide to.

## Optional: Companies House

Set `COMPANIES_HOUSE_API_KEY` (free from the Companies House developer hub) to enable `scripts/companies_house.py`. Nothing else depends on it.

## Credits

Original skill by [Jonny West](https://www.instagram.com/officialjonnywest/) / The AI CEOs. MIT licence, see `LICENSE`.
