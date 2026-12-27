import urllib.request,json,re,base64,concurrent.futures
def extract(x,path=""):
 if isinstance(x,list):
  for i in x:yield from extract(i,path)
 if isinstance(x,dict):
  for k,o in x.items():
   if k in ['musicResponsiveListItemRenderer','musicTwoRowItemRenderer','musicMultiRowListItemRenderer']:
    try:
     if 'flexColumns' in o:
      col=[y['musicResponsiveListItemFlexColumnRenderer']['text']['runs'][0] for y in o['flexColumns'] if 'runs' in y['musicResponsiveListItemFlexColumnRenderer'].get('text',{})]
      title=col[0]['text'];artist=col[1]['text'];v=o.get('playlistItemData',{}).get('videoId') or col[0]['navigationEndpoint']['watchEndpoint']['videoId']
     else:
      title=o['title']['runs'][0]['text'];artist=o['subtitle']['runs'][0]['text'];v=o['navigationEndpoint']['watchEndpoint']['videoId']
     yield [v,title,artist]
    except (IndexError,KeyError):pass
   else:yield from extract(o,path)
def meta(q):
 c=dict(clientName="WEB_REMIX",clientVersion="1.20220606.03.00",hl="it",platform="DESKTOP",gl="IT")
 if q=='charts':route='browse';data={'browseId':'FEmusic_charts','formData':{'selectedValues':['IT']}}
 else:route='search';data={'query':q,'params':'EgWKAQIIAWoOEAMQBBAJEAoQBRAQEBU='}
 for domain in ('music.youtube.com','youtubei.googleapis.com'):
  try:
   url=urllib.request.Request('https://'+domain+'/youtubei/v1/'+route,headers={'Origin':'https://music.youtube.com','X-Origin':'https://music.youtube.com','X-YouTube-Client-Name':'67','X-YouTube-Client-Version':c['clientVersion'],'Content-Type':'application/json','User-Agent':'Mozilla/5.0'},data=json.dumps({'context':{'client':c},**data}).encode())
   r=urllib.request.urlopen(url,timeout=12);s=r.read().decode()
   rows=list(extract(json.loads(s)))
   print(q,domain,len(rows),s.count('musicResponsiveListItemRenderer'),s.count('musicTwoRowItemRenderer'),s.count('musicMultiRowListItemRenderer'))
   if len(rows)>0:
    print('META='+base64.b64encode(json.dumps([q,rows[:32]]).encode()).decode())
    break
  except Exception as e: print(q,str(e)[:100])
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(meta,['Christmas hits','charts','chill acoustic','workout energy','lofi focus','canzoni di Natale','Christmas songs','relax music','canzoni allenamento','focus studying music']))
try:
 s=urllib.request.urlopen(urllib.request.Request('https://music.youtube.com/',headers={'User-Agent':'Mozilla/5.0'}),timeout=10).read().decode()
 print('REGION',re.findall(r'"(?:GL|gl)"\s*:\s*"([A-Z]{2})"',s)[:3])
except Exception as e:print(e)
