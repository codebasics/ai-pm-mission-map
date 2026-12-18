"""Build the single-file AI Product Manager Mission Map page.

  cd page && npm install && cd .. && python page/build.py

Reads page/template.html and inlines the logo, fonts, icons, the Excel engine, the tracker code,
the content (content/mission-map.json) and the job pulse (data/job-pulse.json).
Writes download/AI Product Manager Mission Map.html. Nothing is loaded from the internet when the page opens,
except the optional Sync with GitHub button and YouTube thumbnails.
"""
import base64, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NM = os.path.join(HERE, "node_modules")
p = lambda *a: os.path.join(*a)
read = lambda f: open(f, encoding="utf-8").read()
b64 = lambda f: base64.b64encode(open(f, "rb").read()).decode()
safe = lambda s: s.replace("</script", "<\\/script").replace("<!--", "<\\!--")

if not os.path.isdir(NM):
    sys.exit("Run 'npm install' inside the page folder first.")
t = read(p(HERE, "template.html"))
t = t.replace("__LOGO__", b64(p(HERE, "logo.png")))
F = p(NM, "@fontsource")
for k, f in [("__F_SAIRA700__", "saira-condensed/files/saira-condensed-latin-700-normal.woff2"),
             ("__F_SAIRA800__", "saira-condensed/files/saira-condensed-latin-800-normal.woff2"),
             ("__F_MAN400__", "manrope/files/manrope-latin-400-normal.woff2"),
             ("__F_MAN600__", "manrope/files/manrope-latin-600-normal.woff2"),
             ("__F_MAN800__", "manrope/files/manrope-latin-800-normal.woff2")]:
    t = t.replace(k, b64(p(F, f)))
t = t.replace("/*__ICONS__*/", read(p(HERE, "icons.js")))
t = t.replace("/*__TRACKERJS__*/", read(p(HERE, "tracker_glue.js")))
t = t.replace("/*__EXCELJS__*/", safe(read(p(NM, "exceljs/dist/exceljs.min.js"))))
t = t.replace("/*__TRACKER__*/", safe(read(p(HERE, "tracker.js"))))
t = t.replace("/*__CONTENT__*/", safe(read(p(HERE, "aipm_content.js"))))
t = t.replace("/*__PDFJS__*/", "").replace("/*__PDFWORKER__*/", "")
t = t.replace("/*__BUILTIN__*/null", safe(read(p(ROOT, "content/mission-map.json"))))
t = t.replace("/*__PULSE__*/null", safe(read(p(ROOT, "data/job-pulse.json"))))
out = p(ROOT, "download", "AI Product Manager Mission Map.html")
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, "w", encoding="utf-8").write(t)
print(len(t) // 1024, "KB ->", out)
