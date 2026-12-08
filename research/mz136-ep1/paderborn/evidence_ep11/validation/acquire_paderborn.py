#!/usr/bin/env python3
"""Acquire prespecified original MAT members by verified HTTP byte ranges.

RAR4 archives are non-solid. Original file headers and packed bytes are copied
unchanged into temporary one-member RAR containers, decoded with libarchive,
and checked against each original RAR member's declared CRC32 and length.
This does not claim a hash of an entire original RAR that was not downloaded.
"""
from pathlib import Path
import concurrent.futures, hashlib, json, struct, time, urllib.request, zlib
import libarchive

ROOT=Path(__file__).resolve().parent
LOCK=ROOT/'ANALYSIS_LOCK.json'
EXPECTED_LOCK='34a62766b01778bd2c95858d3867930d684892fa85eaebec48235ca8adadb33c'
assert hashlib.sha256(LOCK.read_bytes()).hexdigest()==EXPECTED_LOCK
CFG=json.loads(LOCK.read_text());CONTEXT=CFG['selection']['operating_context']
BEARINGS=['K001','K002','K003','KA04','KI04']
OUT=ROOT/'raw';OUT.mkdir(exist_ok=True)
META=ROOT/'source_metadata';META.mkdir(exist_ok=True)

def sha(b):return hashlib.sha256(b).hexdigest()

class RemoteArchive:
 def __init__(self,bearing):
  self.bearing=bearing;self.url=CFG['source']['official_archive_root']+bearing+'.rar'
  with urllib.request.urlopen(urllib.request.Request(self.url,method='HEAD'),timeout=40) as r:
   self.size=int(r.headers['Content-Length']);self.etag=r.headers.get('ETag');self.modified=r.headers.get('Last-Modified')
  self.bytes_requested=0;self.requests=0;self.cache={}
 def range(self,start,length):
  end=start+length-1;assert start>=0 and end<self.size
  key=(start,length)
  if key in self.cache:return self.cache[key]
  for attempt in range(4):
   try:
    headers={'Range':f'bytes={start}-{end}'}
    if self.etag:headers['If-Match']=self.etag
    with urllib.request.urlopen(urllib.request.Request(self.url,headers=headers),timeout=60) as r:
     assert r.status==206,(r.status,self.url,start,end)
     assert r.headers.get('Content-Range')==f'bytes {start}-{end}/{self.size}'
     if self.etag and r.headers.get('ETag'):assert r.headers['ETag']==self.etag
     b=r.read();assert len(b)==length
    self.bytes_requested+=len(b);self.requests+=1
    if length<=256:self.cache[key]=b
    return b
   except Exception:
    if attempt==3:raise
    time.sleep(1+attempt)
 def members(self):
  signature=self.range(0,7);assert signature==b'Rar!\x1a\x07\x00'
  p=7;members=[];main=None
  while p<self.size:
   prefix=self.range(p,7);crc,typ,flags,hs=struct.unpack('<HBHH',prefix)
   assert hs>=7
   header=self.range(p,hs)
   assert zlib.crc32(header[2:])&0xffff==crc,'RAR header CRC mismatch'
   data_size=struct.unpack_from('<I',header,7)[0] if flags&0x8000 else 0
   if typ==0x73:
    assert flags&0x0008==0,'Solid RAR archive: range extraction prohibited'
    main=header
   if typ==0x74:
    pack,unpack,host,fcrc,ftime,ver,method,ns,attr=struct.unpack_from('<IIBIIBBHI',header,7)
    npos=32
    if flags&0x0100:
     hp,hu=struct.unpack_from('<II',header,32);pack+=hp<<32;unpack+=hu<<32;npos+=8
    name=header[npos:npos+ns].split(b'\x00')[0].decode('utf-8').replace('\\','/')
    assert flags&0x10==0,'Solid file member unsupported'
    members.append(dict(name=name,header_offset=p,header_size=hs,data_offset=p+hs,packed_size=pack,unpacked_size=unpack,crc32=f'{fcrc:08x}',method=method,header_sha256=sha(header),header=header))
    data_size=pack
   p+=hs+data_size
   if typ==0x7b:break
  assert main is not None
  return signature,main,members

def one(bearing):
 r=RemoteArchive(bearing);signature,main,members=r.members()
 selected=[m for m in members if Path(m['name']).name.startswith(CONTEXT+'_'+bearing+'_') and m['name'].endswith('.mat')]
 expected={f'{CONTEXT}_{bearing}_{i}.mat' for i in range(1,21)}
 assert {Path(m['name']).name for m in selected}==expected,(bearing,len(selected))
 result=[]
 for m in sorted(selected,key=lambda v:int(Path(v['name']).stem.rsplit('_',1)[1])):
  dst=OUT/bearing/Path(m['name']).name;dst.parent.mkdir(exist_ok=True)
  packed=r.range(m['data_offset'],m['packed_size'])
  endbody=struct.pack('<BHH',0x7b,0x4000,7);ending=struct.pack('<H',zlib.crc32(endbody)&0xffff)+endbody
  subset=signature+main+m['header']+packed+ending
  with libarchive.memory_reader(subset) as archive:
   decoded=[]
   for entry in archive:
    if not entry.isdir:decoded.append((entry.pathname,b''.join(entry.get_blocks())))
  assert len(decoded)==1
  name,data=decoded[0]
  assert Path(name.replace('\\','/')).name==dst.name
  assert len(data)==m['unpacked_size'] and f'{zlib.crc32(data):08x}'==m['crc32']
  dst.write_bytes(data)
  item={k:v for k,v in m.items() if k!='header'}
  item.update(source_url=r.url,source_archive_bytes=r.size,source_etag=r.etag,source_last_modified=r.modified,packed_sha256=sha(packed),original_mat_sha256=sha(data),saved_path=str(dst.relative_to(ROOT)))
  result.append(item)
  print(bearing,dst.name,'CRC PASS',flush=True)
 meta=dict(bearing=bearing,source_url=r.url,source_archive_bytes=r.size,source_etag=r.etag,source_last_modified=r.modified,entire_archive_downloaded=False,entire_archive_sha256=None,extraction_method='Non-solid RAR4 HTTP ranges; original member CRC32 and length verified after decompression',archive_members=[{k:v for k,v in m.items() if k!='header'} for m in members],selected_members=result,range_requests=r.requests,range_bytes=r.bytes_requested)
 (META/f'{bearing}_ACQUISITION.json').write_text(json.dumps(meta,indent=2)+'\n')
 return meta

if __name__=='__main__':
 records=[];errors=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
  future={pool.submit(one,b):b for b in BEARINGS}
  for f in concurrent.futures.as_completed(future):
   try:records.append(f.result())
   except Exception as e:errors.append({'bearing':future[f],'error':f'{type(e).__name__}: {e}'});print('ERROR',errors[-1],flush=True)
 records.sort(key=lambda v:BEARINGS.index(v['bearing']))
 result={'lock_sha256':EXPECTED_LOCK,'source_recording_count':sum(len(v['selected_members']) for v in records),'physical_bearing_count':len(records),'entire_archives_downloaded':False,'errors':errors,'status':'PASS' if len(records)==5 and not errors else 'HOLD','members':[m for v in records for m in v['selected_members']]}
 (ROOT/'RAW_ACQUISITION_MANIFEST.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k!='members'},indent=2),flush=True)
 if result['status']!='PASS':raise SystemExit(1)
