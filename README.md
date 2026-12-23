# The site

This branch holds only the site that GitHub Pages serves at https://lucazzola.github.io/skills/pulsar/.
The plugins are on the branch `main`.

- `pulsar/index.html` is the whole page of pulsar: one static file with its styles and script inside, no build step.
- `pulsar/assets/` holds the logo, the fonts with their licence, and four pictures of the control page.
- `pulsar/assets/icons/` holds the lion, the elephant, the goldfish and the pencil (a method of your own). Each file stands alone, for a dark or a light ground.
- `index.html` at the root only sends visitors to `pulsar/`. A page for another plugin gets its own folder.

The page has the look of the control page: colors, fonts and star maps come from
`skills/engineering/pulsar/web/` on `main`. Like the control page, it looks the same by day and by night.

All motion hangs on the class `move` of the root element. Without script, with `prefers-reduced-motion`, or after
"Pause the motion", the class is gone, and the page must be complete and still.

Every animation loops while it is in view: `data-loop` holds the seconds of one round, with a rest in the complete
state, and `0` means that the CSS repeats by itself. Not looped: what follows the scroll, and the entrance of text.

The page asks one thing of another server: the stars and forks of the repository, from `api.github.com`, once in a
browser session. Without an answer, the link in the top bar shows no numbers.

The pictures show the example project, never real data: serve `web/`, open `?demo` 390 pixels wide (scale 2), and
take the whole height of `#now`, `#stars`, `#report` and `#work`. The last three start at the tabs.

A push to this branch publishes it. Look at the page at phone, tablet and desktop width first, also halfway a scroll.
