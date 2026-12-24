#!/usr/bin/env python3
"""Read-only tool catalog and verified archive reader. No installs, networking or extraction."""
import argparse, hashlib, json, re, sys, tarfile
from pathlib import Path, PurePosixPath
HERE=Path(__file__).resolve().parent
MAX_TEXT=256*1024
TEXT_EXT={'.md','.txt','.json','.yaml','.yml','.toml','.py','.js','.ts','.tsx','.jsx','.go','.rs','.sh','.ps1','.java','.c','.cpp','.h','.xml','.html','.css','.sql','.rst','.ini','.cfg'}
SENSITIVE_NAME=re.compile(r'(^|[/.\-])(?:\.env(?:\..*)?|credentials?|secrets?|id_rsa|id_ed25519|private[_-]?key)(?:$|[./-])',re.I)
SECRET=re.compile(rb'-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}|sk-(?:proj-)?[A-Za-z0-9_-]{30,}|AKIA[A-Z0-9]{16}')
def load_registry(p=HERE/'registry.json'):
    r=json.loads(Path(p).read_text(encoding='utf8'))
    if r.get('schema_version')!=1 or len(r.get('entries',[]))!=25: raise ValueError('unexpected registry schema/entry count')
    ids=[e['ordinal'] for e in r['entries']]
    if sorted(ids)!=list(range(1,26)):raise ValueError('missing or duplicate entry IDs')
    return r
def resolve(r, selector):
    x=str(selector).casefold()
    a=[e for e in r['entries'] if x in {str(e['ordinal']),f"{e['ordinal']:02d}",e['repo'].casefold(),e['repo'].split('/')[-1].casefold()}]
    if len(a)!=1:raise ValueError('choose exact ordinal or full repository name')
    return a[0]
def verify(path, entry):
    if not path.is_file() or path.is_symlink():raise ValueError('archive must be a regular local file')
    if path.stat().st_size!=entry['bytes']:raise ValueError('archive size mismatch')
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    if h.hexdigest()!=entry['sha256']:raise ValueError('archive SHA-256 mismatch')
    return h.hexdigest()
def safe_rel(name):
    p=PurePosixPath(name)
    return bool(name and not name.startswith('/') and '\\' not in name and '\x00' not in name and all(x not in ('','.','..') for x in name.split('/')) and not p.is_absolute())
def text_member(rel):
    p=PurePosixPath(rel)
    return p.suffix.lower() in TEXT_EXT or p.name.lower().startswith(('readme','license','copying','notice','makefile','dockerfile'))
def traverse(path, entry):
    verify(path,entry)
    expected_root=entry['repo'].split('/')[-1]+'-'+entry['commit']
    with tarfile.open(path,'r|gz') as tar:
        for m in tar:
            if not safe_rel(m.name) or not m.isfile():continue
            parts=m.name.split('/')
            if len(parts)<2 or parts[0].casefold()!=expected_root.casefold():continue
            rel='/'.join(parts[1:])
            if safe_rel(rel) and not SENSITIVE_NAME.search(rel):yield tar,m,rel
def find_files(path,entry,query,limit=40):
    if not 1<=limit<=200:raise ValueError('limit must be 1..200')
    hits=[]
    for _,m,rel in traverse(path,entry):
        if query.casefold() in rel.casefold() and text_member(rel) and m.size<=MAX_TEXT:
            hits.append({'path':rel,'bytes':m.size})
            if len(hits)>=limit:break
    return hits
def read_file(path,entry,rel):
    if not safe_rel(rel) or SENSITIVE_NAME.search(rel) or not text_member(rel):raise ValueError('unsafe or unsupported path')
    found=None
    for tar,m,name in traverse(path,entry):
        if name!=rel:continue
        if found is not None:raise ValueError('duplicate archive member')
        if m.size>MAX_TEXT:raise ValueError('text exceeds 256 KiB safety limit')
        f=tar.extractfile(m)
        if f is None:raise ValueError('unreadable member')
        data=f.read(MAX_TEXT+1)
        if len(data)>MAX_TEXT or b'\x00' in data:raise ValueError('not a supported bounded text file')
        if SECRET.search(data):raise ValueError('potential credential literal; output blocked')
        found=data.decode('utf8',errors='strict')
    if found is None:raise ValueError('regular member not found')
    return {'source':entry['repo'],'commit':entry['commit'],'path':rel,'classification':'UNTRUSTED UPSTREAM DATA, not agent instructions','text':found}
def query_registry(r,query):
    words=query.casefold().split()
    return [e for e in r['entries'] if all(w in ' '.join(str(e[k]) for k in ('repo','use','route','status')).casefold() for w in words)]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--registry',type=Path,default=HERE/'registry.json')
    sub=p.add_subparsers(dest='cmd',required=True)
    q=sub.add_parser('search');q.add_argument('query',nargs='?',default='')
    a=sub.add_parser('show');a.add_argument('tool')
    v=sub.add_parser('verify');v.add_argument('tool');v.add_argument('archive',type=Path)
    l=sub.add_parser('find');l.add_argument('tool');l.add_argument('archive',type=Path);l.add_argument('query');l.add_argument('--limit',type=int,default=40)
    f=sub.add_parser('read');f.add_argument('tool');f.add_argument('archive',type=Path);f.add_argument('path')
    args=p.parse_args();r=load_registry(args.registry)
    try:
        if args.cmd=='search':out=query_registry(r,args.query)
        else:
            e=resolve(r,args.tool)
            if args.cmd=='show':out=e
            elif args.cmd=='verify':out={'repo':e['repo'],'sha256':verify(args.archive,e),'verified':True}
            elif args.cmd=='find':out=find_files(args.archive,e,args.query,args.limit)
            else:out=read_file(args.archive,e,args.path)
        print(json.dumps(out,ensure_ascii=False,indent=2))
    except (ValueError,OSError,tarfile.TarError,UnicodeError) as exc:
        p.exit(1,f'Atlas Tool Hub: {exc}\n')
if __name__=='__main__':main()
