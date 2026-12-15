"""Run against explicitly authorized HTTPS websites. No credentials or response bodies collected."""
import argparse, datetime, json, ssl, urllib.request, urllib.error, urllib.parse
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None
def check(url):
    p = urllib.parse.urlsplit(url)
    if p.scheme != 'https' or not p.hostname or p.username or p.password or p.query or p.fragment:
        raise ValueError('Use an authorized HTTPS URL without credentials or query')
    result = {'url':url,'observed_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'state':'unreachable','findings':[]}
    opener = urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    try:
        try:
            response = opener.open(urllib.request.Request(url,method='HEAD',headers={'User-Agent':'AI-Sentry-Authorized-Monitor/0.1'}),timeout=10)
        except urllib.error.HTTPError as exc:
            response = exc
        with response as r:
            result.update(state='observed',http_status=r.code)
            for name in ('Strict-Transport-Security','Content-Security-Policy','X-Content-Type-Options','Referrer-Policy'):
                if not r.headers.get(name):
                    result['findings'].append({'type':'header_absent','header':name,'severity':'review'})
            if r.code >= 500:
                result['findings'].append({'type':'server_error','severity':'warning'})
    except (OSError,urllib.error.URLError):
        result['findings'].append({'type':'connection_failed','severity':'review'})
    return result
if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('urls',nargs='+')
    args=parser.parse_args()
    print(json.dumps({'schema_version':1,'observations':[check(url) for url in args.urls]},indent=2))
