"""Copy the static site files intended for GitHub Pages."""
import shutil
from radar import ROOT

out = ROOT / "_site"
out.mkdir(exist_ok=True)
files = ("index.html","people.html","institutions.html","topics.html","trends.html",
         "assets/css/styles.css","assets/js/app.js","assets/js/data.js")
for name in files:
    target = out / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / name, target)

