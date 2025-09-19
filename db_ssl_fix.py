
import os, sys
def ensure(u:str)->str:
    if u and u.startswith("postgres://"): u=u.replace("postgres://","postgresql://",1)
    if u and "postgresql://" in u and "sslmode=" not in u: u += ("&" if "?" in u else "?")+"sslmode=require"
    return u
raw=os.getenv("DATABASE_URL",""); fixed=ensure(raw)
if fixed and fixed!=raw: os.environ["DATABASE_URL"]=fixed; sys.stderr.write("[db_ssl_fix] patched DATABASE_URL\n")
