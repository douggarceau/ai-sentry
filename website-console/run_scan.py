import argparse,json
from check import check
from store import connect,ingest,status
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('urls',nargs='+',help='Explicitly authorized HTTPS sites')
    a=p.parse_args()
    report={'schema_version':1,'observations':[check(u) for u in a.urls]}
    with connect() as db:
        ingest(db,report)
        print(json.dumps(status(db),indent=2))
