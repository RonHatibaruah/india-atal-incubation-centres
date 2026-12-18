# India Atal incubation centres

A searchable directory of India's Atal Innovation Mission incubators: 118 Atal Incubation Centres (AICs), Established Incubation Centres (EICs) and Atal Community Innovation Centres (ACICs) across 25 states. For each centre it lists the programs it runs, notable incubated startups, and the national schemes founders can combine with incubation.

**View it:** https://labs.flugelsoft.com/india-atal-incubation-centres/

## What's in it
- A clickable map of centres by state, and filters by type, sector and stage
- A detail page for each centre: programs (eligibility, benefits, duration, equity or fees, status, apply link), notable startups, contact details and sources
- A program finder that ranks schemes and centres against a founder's state, sector, stage and needs
- 31 national schemes: AIM programs, plus related DPIIT, BIRAC, DST and MeitY grants

## Files
- `index.html`: the interactive directory (plain HTML, CSS and JavaScript)
- `data.json`: the dataset (`centres[]`, `schemes[]`)
- `build.py`: generates the static, search-friendly pages from `data.json`. Run `python3 build.py` after any data change.
- `centre/<id>/` and `state/<state>/`: generated pages, one per centre and state, with clean URLs such as `/centre/aic-t-hub/` and `/state/karnataka/`
- `sitemap.xml` and `robots.txt`: generated for search engines
- `flugelsoft-labs/`: the Flugelsoft Labs page with the contact form
- `contact-relay/`: the Cloudflare Pages Function that emails form messages through Resend. See its README for the one-time setup.
- `assets/`: logo, favicons, social preview image, and the CSS for the static pages

To run it locally, serve the folder with any static server, for example `python3 -m http.server`. Opening `index.html` directly from disk won't work, because the page loads `data.json` with `fetch`.

## Data
Compiled in December 2026 from aim.gov.in, centre websites and public reports. Each centre lists its sources. Program calls and deadlines change often, so confirm details on the official source before applying.

## Disclaimer
This is an independent compilation for general information only. It is not an official website of the Atal Innovation Mission, NITI Aayog or any listed centre, and none of them endorse it. Nothing here is legal, financial or investment advice.

Author: [Kalyanjit Hatibaruah](https://linkedin.com/in/kalyanjit) / [Ron Hatibaruah](https://linkedin.com/in/ronhatibaruah)

© 2026 Flugelsoft Labs. All rights reserved.
