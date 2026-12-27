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
   def walk(x):
    if isinstance(x,list):
     for i in x:walk(i)
    elif isinstance(x,dict):
     for k,o in x.items():
      if k in ['musicCarouselShelfRenderer','musicShelfRenderer','musicTwoRowItemRenderer','musicResponsiveListItemRenderer']:
       if k not in seen or k in ['musicCarouselShelfRenderer','musicTwoRowItemRenderer']:
        seen.add(k)
        print(k, str(o.get('header',o.get('flexColumns',o.get('title'))))[:900],str(o.get('navigationEndpoint',{}))[:420],re.findall(r'"(?:videoId|playlistId|browseId)":\s*"([^"]+)"',json.dumps(o))[:9])
      walk(o)
   seen=set()
   walk(json.loads(s));break
  except Exception as e: print(q,str(e)[:100])
meta('charts')
for site in ('https://www.youtube.com/','https://music.youtube.com/','https://www.youtube.com/sw.js_data'):
 try:
  r=urllib.request.urlopen(urllib.request.Request(site,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36'}),timeout=10)
  s=r.read().decode()
  print('REGION',site,len(s),re.findall(r'"(?:GL|gl|countryCode)"\s*:\s*"([A-Z]{2})"',s)[:3])
 except Exception as e:print(e)
