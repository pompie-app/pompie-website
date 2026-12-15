# Pompie website

The landing page for Pompie, a calm learning game for children aged 3 to 6.
A plain static site (one `index.html` and `assets/`), served by GitHub Pages
from the `main` branch.

The original design lives on the Claude Design canvas ("Website: landing page").
`tool/build_from_canvas.py` turns that canvas page into this site: it draws
each animated Pompie as inline SVG with the component's own CSS animations
and swaps the canvas screenshots for the files in `assets/`.

Still to fill in before launch: the contact email (`[YOUR EMAIL]`) and the
privacy page link (`[PRIVACY PAGE LINK]`).

On 15 Dec 2026 the page was restructured by hand from Dide's feedback
(five sections, new copy). Those changes are not on the canvas yet, so do not
rerun `tool/build_from_canvas.py` without bringing them over first.
