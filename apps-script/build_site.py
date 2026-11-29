"""Builds apps-script/Site.html (the public website served by the Apps Script app at ?p=home|privacy|terms|refund|contact|about) from site/*.html."""
import re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
site = root / "site"
PAGES = {"home": "index.html", "privacy": "privacy.html", "terms": "terms.html", "refund": "refund.html", "contact": "contact.html", "about": "about.html"}
PAGES_IMG = "https://shehransufyani.github.io/StoreFlow/"
APP = "https://script.google.com/macros/s/AKfycbyggD9-n_D9yD7-msPnJF6eiTt6yjSF05hKBMylCLF5jVy1j1dgh0ZCexGY6Ajd2MGK/exec"
idx = (site / "index.html").read_text(encoding="utf-8")
header = re.search(r'<header class="top">.*?</header>', idx, re.S).group(0)
footer = re.search(r"<footer>.*?</footer>", idx, re.S).group(0)
css = (site / "style.css").read_text(encoding="utf-8")
css = css.replace("html:not([data-lang]) .t-bn{display:none}", "html:not([data-lang]) .t-bn{display:none}\n.pg{display:none}.pg.on{display:block}")

def fix(html, me):
    html = html.replace('href="' + APP + '"', 'href="__BASE__" target="_top"')
    for name, fn in PAGES.items():
        html = html.replace('href="' + fn + '"', 'href="__BASE__?p=' + name + '" target="_top"')
    html = html.replace('href="./"', 'href="__BASE__?p=home" target="_top"')
    def anchor(m):
        return 'href="#' + m.group(1) + '"' if me == "home" else 'href="__BASE__?p=home#' + m.group(1) + '" target="_top"'
    html = re.sub(r'href="(?:\./)?#(features|pricing|faq|main)"', anchor, html)
    html = html.replace('src="img/', 'src="' + PAGES_IMG + 'site/img/').replace('src="../icons/', 'src="' + PAGES_IMG + 'icons/')
    html = re.sub(r'href="(https:[^"]+)" rel="noopener"', r'href="\1" target="_top" rel="noopener"', html)
    html = re.sub(r'href="((?:mailto|tel):[^"]+)"', r'href="\1" target="_top"', html)
    return html

sections = []
for name, fn in PAGES.items():
    s = (site / fn).read_text(encoding="utf-8")
    main = re.search(r"<main[^>]*>.*?</main>", s, re.S).group(0)
    sections.append('<div class="pg" id="pg-' + name + '">' + fix(header + main + footer, name) + "</div>")

script = """<script>
(function(){
  var P='__PAGE__', h=document.documentElement;
  var el=document.getElementById('pg-'+P)||document.getElementById('pg-home'); el.className+=' on';
  var bs=document.querySelectorAll('.lang');
  function set(l){h.setAttribute('data-lang',l);h.lang=l;for(var i=0;i<bs.length;i++)bs[i].textContent=l==='en'?'বাংলা':'English';try{localStorage.setItem('sf-site-lang',l)}catch(e){}}
  var s=null;try{s=localStorage.getItem('sf-site-lang')}catch(e){}
  set(s==='bn'?'bn':'en');
  for(var i=0;i<bs.length;i++)bs[i].addEventListener('click',function(){set(h.getAttribute('data-lang')==='en'?'bn':'en')});
})();
</script>"""
out = ('<!doctype html>\n<html lang="en" data-lang="en">\n<head>\n<meta charset="utf-8">\n'
       '<link href="https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;600;700&family=Poppins:wght@400;500;600;700&display=swap" rel="stylesheet">\n'
       "<style>\n" + css + "</style>\n</head>\n<body>\n" + "\n".join(sections) + "\n" + script + "\n</body>\n</html>\n")
out = out.replace(' id="main"', "").replace('<a class="skip" href="#main">Skip to content</a>', "")
out = out.replace('id="lang"', "")
assert "/*" not in script and "//" not in script.replace("https://", "")
(root / "apps-script" / "Site.html").write_text(out, encoding="utf-8")
print("wrote apps-script/Site.html", len(out), "bytes")
