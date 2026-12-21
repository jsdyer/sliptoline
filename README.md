# Slip to Line

[Look up a slip](https://coolcode.ca/sliptoline/) · [Browse the 2025 directory](https://coolcode.ca/sliptoline/slips/) · [Line 43700](https://coolcode.ca/sliptoline/line-43700/)

<!-- coolcode:guide -->
Search for box 22. On a T4 it shows tax deducted, while a T4FHSA uses that number for a taxable withdrawal. Look up line 43700 to find the withholding boxes across slips. Add boxes to a printable checklist without entering any personal figures.
<!-- /coolcode:guide -->

## Scope

The reference covers selected boxes from 2025 Canadian federal slips for individuals. It does not prepare a return or determine amounts. The blank grids rearrange fields for legibility. They are original illustrations, not copies of CRA forms. Check the CRA directions for your circumstances, including year-end residence, exemptions and pension splitting.

Source links and CRA page dates appear on each slip guide. The reference was checked on 2026-12-21 against the [2025 T1](https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5000-r/5000-r-25e.pdf), the [2025 federal guide](https://www.canada.ca/en/revenue-agency/services/forms-publications/tax-packages-years/general-income-tax-benefit-package/5000-g.html), individual slip instructions and selected line pages. A current CRA page may change after review. A build does not advance a review date.

Searches and checklist selections stay in memory in the current tab. No uploads or amounts are requested. The shared layout uses CoolCode’s general site counter. Opening a linked page requests its public URL. The copy control generates a fragment for a public slip box. The CPP and OAS directions link to the corresponding public calendar feeds in Benefit Calendar. Other links provide context only. No visitor data is passed between tools.

## Expand or customize

Edit web/guide.json. Preserve the 2025 edition. Every form needs its identifier, title, introductory note, tip, default box and a list of boxes. Every box needs a unique string code within that form, a label, a kind, applicable line codes, a plain language explanation and CRA source keys. Verify every code against official instructions and the T1 for that year, including footnotes and exceptions. Add source URLs and page dates under sources. Add any newly referenced T1 lines and PDF pages under lines. Review reference-only amounts and calculations separately. To change the first example edit first on the first form. Step through all condition branches before changing reviewed. Review any corresponding worked examples and tests.

Keep earlier editions separate when adding a year. Review the year guard, year selector, page paths, copy links, PDF references, sample cards, notes and tests before enabling another edition. This curated reference has no automated collector. The build reads only local inputs and rejects missing citations, duplicate boxes and mismatched directions.

## Test and publish

Run node --test tests/*.test.mjs, python3 -m unittest discover -s tests -v and python3 scripts/build.py. The Python standard library is sufficient for building. For browser tests install the requirements in tests/browser-requirements.txt, run python3 -m playwright install chromium, then run python3 tests/browser_smoke.py. Optionally preview with python3 -m http.server 8000 --directory dist.

Push tested changes to main. The existing GitHub Pages workflow repeats the tests, builds and deploys dist. Verify the lookup, directory, sample and sitemap.xml at the published URL. Reconcile the hub manifest, guide, search examples, topic and gallery, Worker registration and fixed-edition declaration. Run hub integration checks before and after its build.

By Jeffrey Dyer
