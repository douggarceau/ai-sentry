import unittest,sqlite3,datetime as dt
from store import ingest,status
class StoreTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.execute('CREATE TABLE observations (url TEXT, observed_at TEXT, state TEXT, payload TEXT, PRIMARY KEY(url,observed_at))')
    def tearDown(self): self.db.close()
    def report(self,minutes=0):
        return {'schema_version':1,'observations':[{'url':'https://example.com','observed_at':(dt.datetime.now(dt.timezone.utc)-dt.timedelta(minutes=minutes)).isoformat(),'state':'observed','findings':[]}]}
    def test_fresh(self):
        ingest(self.db,self.report());self.assertEqual(status(self.db)[0]['state'],'observed')
    def test_stale(self):
        ingest(self.db,self.report(20));self.assertEqual(status(self.db)[0]['state'],'stale')
    def test_duplicate(self):
        r=self.report();ingest(self.db,r);ingest(self.db,r);self.assertEqual(self.db.execute('SELECT COUNT(*) FROM observations').fetchone()[0],1)
    def test_bad_schema(self):
        with self.assertRaises(ValueError): ingest(self.db,{'schema_version':2})
if __name__=='__main__': unittest.main()
