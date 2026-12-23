# The site

This branch holds only the site that GitHub Pages serves at https://lucazzola.github.io/skills/pulsar/.
The plugins are on the branch `main`.

- `pulsar/index.html` is the whole page of pulsar: one static file with its styles inside, no build step.
- `pulsar/assets/` holds the logo, the fonts with their licence, and four pictures of the control page.
- `index.html` at the root only sends visitors to `pulsar/`. A page for another plugin gets its own folder.

The page has the look of the control page: colors, fonts and star maps come from
`skills/engineering/pulsar/web/` on `main`. Like the control page, it looks the same by day and by night.

The pictures show the example project, never real data: serve `web/`, open `?demo` at 390 by 780 pixels
(scale 2), and take `#now`, `#stars`, `#report` and `#work`.

A push to this branch publishes it. Look at the page at phone, tablet and desktop width first.
