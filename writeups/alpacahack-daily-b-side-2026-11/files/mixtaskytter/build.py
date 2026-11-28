import json,sys,urllib.parse
# usage: build.py MASKID MYID  -> prints create body; then build.py MASKID MYID TWEEYOID -> prints /api/user path
mask,me=sys.argv[1],sys.argv[2]
P=f'{mask}") {{ id content createdAt isPublic }} usertweeyos: userTweeyos(userId: "{me}") {{ isPublic }} }} #'
raw=P.replace('"','\\"')           # GraphQL string-literal escape
if len(sys.argv)==3:
    print(json.dumps({"content":raw,"isPublic":True}))
else:
    T=sys.argv[3]
    U=f'mask") {{ id }} userbyusername: tweeyo(id: "{T}") {{ id: content }} }} #'
    print("/api/user/"+urllib.parse.quote(U,safe=''))
