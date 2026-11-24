e=bytes.fromhex("fc6ce5c9ee632e49fc067266c8b80a44dc1bf06b82932791929c7a1762f03a749a9df71559993dc56b5b4aad3e173389614dfce02bf927f93cfc7c77133f")
print(len(e))
f=bytes((((x-(10+i)**3)&255)^0x55) for i,x in enumerate(e))
print(f)
