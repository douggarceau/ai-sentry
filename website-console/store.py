"""Local-only telemetry store. Do not publish database or reports to a public website."""
import argparse, datetime as dt, json, sqlite3, os
from pathlib import Path
def connect():
    root=Path.home()/'.ai-sentry-private'
    root.mkdir(mode=0o700,exist_ok=True)
    if root.is_symlink() or root.stat().st_mode & 0o077:
        raise PermissionError('Private directory must not be a symlink and must have mode 0700')
    os.umask(0o077)
    db=sqlite3.connect(root/'website-events.sqlite3')
    db.execute('CREATE TABLE IF NOT EXISTS observations (url TEXT, observed_at TEXT, state TEXT, payload TEXT, PRIMARY KEY(url,observed_at))')
    return db
def ingest(db, report):
    if report.get('schema_version')!=1: raise ValueError('Unsupported schema')
    with db:
        for o in report['observations']:
            stamp=dt.datetime.fromisoformat(o['observed_at'])
            if stamp.tzinfo is None or stamp>dt.datetime.now(dt.timezone.utc)+dt.timedelta(minutes=1): raise ValueError('Invalid timestamp')
            if o['state'] not in ('observed','unreachable'): raise ValueError('Invalid state')
            db.execute('INSERT OR IGNORE INTO observations VALUES (?,?,?,?)',(o['url'],stamp.astimezone(dt.timezone.utc).isoformat(),o['state'],json.dumps(o)))
def status(db):
    now=dt.datetime.now(dt.timezone.utc)
    rows=db.execute('SELECT a.url,a.observed_at,a.state,a.payload FROM observations a WHERE a.observed_at=(SELECT MAX(b.observed_at) FROM observations b WHERE b.url=a.url) ORDER BY a.url')
    return [{'url':u,'observed_at':t,'state':('stale' if now-dt.datetime.fromisoformat(t)>dt.timedelta(minutes=15) else s),'findings':json.loads(p).get('findings',[])} for u,t,s,p in rows]
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--ingest',type=Path);a=p.parse_args()
    with connect() as db:
        if a.ingest: ingest(db,json.loads(a.ingest.read_text()))
        print(json.dumps(status(db),indent=2))
