# The site

This branch holds only the site that GitHub Pages serves at https://lucazzola.github.io/skills/pulsar/.
The plugins are on the branch `main`.

- `pulsar/index.html` is the whole page of pulsar: one static file with inline styles, no build step.
- `pulsar/assets/` holds the logo and the screenshots of the phone page, three in each theme, rendered from
  `skills/engineering/pulsar/templates/artifact/index.html` on `main` with sample data.

A push to this branch publishes it. Look at the page at phone, tablet and desktop width first.
- `index.html` at the root only sends visitors to `pulsar/`. A page for another plugin gets its own folder.
- The page has a dark and a light form. It follows the device, and the button in the top bar switches it. A change must look right in both.
