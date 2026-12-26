# Portfolio, English / Ukrainian

Run **python build.py** to regenerate both pages, print HTML, Markdown CVs and sitemap with the Python standard library. The existing PDF command is **python build.py --pdf** (Playwright and installed Microsoft Edge; alternatively set PORTFOLIO_BROWSER to a local Chromium executable). The latter also refreshes the 1200×630 social card from og.html.

- content.py: shared professional facts, project test checklists and links, contacts and CV content.
- templates/portfolio.html: shared semantic markup with named localised slots; no build-time JavaScript.
- portfolio-copy.json: paired EN/UK narrative and UI text; portfolio_view.py escapes it and resolves source fields.
- assets/site.css, assets/site.js: responsive design; native disclosure navigation and project checklists, optional saved colour preference. Both language pages, navigation and CV links work without JavaScript.
- assets/images: Sculta 0.5.1 original phone geometry staged and rendered using Blender 4.3.2 CPU; lightweight 720/1400-wide WebP variants. The device screen and two gallery plates use the owner's public Offer AI Google Play gallery. The checklist is illustrative, not a user record. No third-party renderer or external font requests on the live page.
- assets/fonts: locally served subsets of DM Sans and Bodoni Moda; SIL OFL licenses are included.

The public site is hosted on GitHub Pages. Preserve canonical / and /uk/ routes, historical section and project fragment IDs, and both PDF filenames when editing.
