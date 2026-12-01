# Scene generators

These scripts draw the public site's pixel art. Their output is committed, so the site
never runs them; run one only when you want to change a scene.

| Script | Writes |
|---|---|
| `make_countryside.py` | `public_site/templates/_countryside.html` (home page countryside, sun, moon and stars) |
| `make_page_scenes.py` | `public_site/templates/_art_<page>.html` (the moving scene behind each inner page title) |

`scenery.py` (sprites, town, props) and `pixel_people.py` (the small pixel people and
their outfits) are shared helpers.

Run from the project root, then check the pages and commit the regenerated files:

```
pip install pillow
python tools/scenes/make_countryside.py
python tools/scenes/make_page_scenes.py
```

The scene animations (sway, drift, idle, hop, waving, and so on) are CSS classes in
`public_site/static/css/public.css`. DESIGN.md records the rules the scenes follow.
