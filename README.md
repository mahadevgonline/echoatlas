# EchoAtlas – Singapore Sketchbook edition

Django app themed with the ThreeUI **Meng To Sketchbook** landing page, served unchanged and extended at request time.

## One manual step: copy the theme source
Copy these from your ThreeUI package into `atlas/static/atlas/sketchbook/`:
- `meng-to-sketchbook.html` (SHA-256 `e0330548b1ac905cf1b81698163ffa29f8a3a8c39b8d39f9b71ba5b9255b6dd1`)
- the nine plate images: marina-bay-sands, gardens-by-the-bay, merlion, buddha-tooth, joo-chiat, lau-pa-sat, marina-bay-skyline, singapore-river, botanic-gardens (`.png`)

The page's other images and fonts load from the URLs inside the source file. The HTML file is never edited; the server adds the memories panel and links when it serves it, and refuses to start if the source's anchors have changed.

## Run
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py seed
    python manage.py runserver

## Using it
- **View memories:** under the book, the button lists everything saved on the page you are looking at (yours, plus public ones). Clicking the page title does the same. Tapping the page itself still turns it, as in the original.
- **+ Add memory:** attaches a memory (photos, story, voice) to the current plate.
- **+ Add page:** upload your own image as a new plate at the end of your sketchbook.
