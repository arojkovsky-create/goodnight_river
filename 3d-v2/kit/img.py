import sys,json,base64,urllib.request,os
# usage: img.py out.png aspect size prompt [ref...]
out,asp,size,prompt,*refs=sys.argv[1:]
parts=[{"text":prompt}]
for r in refs: parts.append({"inlineData":{"mimeType":"image/png" if r.endswith('png') else "image/jpeg","data":base64.b64encode(open(r,'rb').read()).decode()}})
body={"contents":[{"parts":parts}],"generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":asp,"imageSize":size}}}
for a in range(3):
  try:
    rq=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3-pro-image:generateContent",json.dumps(body).encode(),{"content-type":"application/json","x-goog-api-key":open('/root/.gkey').read().strip()})
    j=json.load(urllib.request.urlopen(rq,timeout=170))
    for p in j["candidates"][0]["content"]["parts"]:
      if "inlineData" in p and not p.get("thought"): open(out,'wb').write(base64.b64decode(p["inlineData"]["data"])); print(out,p["inlineData"]["mimeType"]); sys.exit()
    print("noimg",str(j)[:300])
  except urllib.error.HTTPError as e: print(e.code,e.read()[:300])
  except Exception as e: print(repr(e)[:200])
