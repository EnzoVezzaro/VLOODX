#!/usr/bin/env python3
"""Verify opt-in, loopback-only Pages pairing on a disposable native lab."""
import json,pathlib,socket,subprocess,urllib.request,urllib.error
ROOT=pathlib.Path(__file__).resolve().parents[1]
SITE="https://enzovezzaro.github.io"
with socket.socket() as s:
    s.bind(("127.0.0.1",0));port=s.getsockname()[1]
server=subprocess.Popen(["python3",str(ROOT/"studio/serve.py"),"--port",str(port),"--allow-pages"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
def request(method,path,headers=None,data=None):
    req=urllib.request.Request(f"http://127.0.0.1:{port}{path}",data=data,headers=headers or {},method=method)
    try:
        with urllib.request.urlopen(req,timeout=20) as r:return r.status,r.headers,r.read()
    except urllib.error.HTTPError as e:return e.code,e.headers,e.read()
try:
    banner=server.stdout.readline()
    hosted=server.stdout.readline()
    pair=server.stdout.readline()
    assert "native studio:" in banner and "connects automatically" in hosted and "PAIRING TOKEN" in pair
    token=pair.rstrip().split(": ")[-1]
    assert len(token)>=24
    # Automatic pairing: only the official Pages origin may read the token.
    status,headers,data=request("GET","/api/pair",{"Origin":SITE})
    info=json.loads(data)
    assert status==200 and headers["Access-Control-Allow-Origin"]==SITE and info["token"]==token and info["port"]==port and info["version"]
    assert request("GET","/api/pair",{"Origin":"https://not-vloodx.example"})[0]==403
    assert request("GET","/api/pair")[0]==403
    h={"Origin":SITE,"Access-Control-Request-Method":"GET","Access-Control-Request-Private-Network":"true"}
    status,headers,_=request("OPTIONS","/api/pair",h)
    assert status==204 and headers["Access-Control-Allow-Origin"]==SITE and headers["Access-Control-Allow-Methods"]=="GET"
    assert request("OPTIONS","/api/pair",{**h,"Origin":"https://not-vloodx.example"})[0]==403
    h={"Origin":SITE,"Access-Control-Request-Method":"POST","Access-Control-Request-Headers":"content-type,x-vloodx-token","Access-Control-Request-Private-Network":"true"}
    status,headers,_=request("OPTIONS","/api/lab",h)
    assert status==204 and headers["Access-Control-Allow-Origin"]==SITE and headers["Access-Control-Allow-Private-Network"]=="true"
    assert request("OPTIONS","/api/lab",{**h,"Origin":"https://not-vloodx.example"})[0]==403
    body=json.dumps({"op":"snapshot"}).encode()
    h={"Origin":SITE,"Content-Type":"application/json","X-Vloodx-Token":token}
    assert request("POST","/api/lab",{**h,"X-Vloodx-Token":"wrong"},body)[0]==403
    assert request("POST","/api/lab",{**h,"Origin":"https://not-vloodx.example"},body)[0]==403
    code,headers,data=request("POST","/api/lab",h,body)
    assert code==200 and headers["Access-Control-Allow-Origin"]==SITE and json.loads(data)["state"]["occupied"]>0
    code,headers,_=request("GET","/",{"Origin":SITE})
    assert code==200 and not headers.get("Access-Control-Allow-Origin")
    code,headers,data=request("GET","/lab-labels.mjs")
    assert code==200 and "javascript" in headers["Content-Type"] and data==(ROOT/"studio/lab-labels.mjs").read_bytes()
    for index in (20,21):
        name=f"thumbnails/{index:02}.webp"
        code,headers,data=request("GET","/"+name)
        assert code==200 and headers["Content-Type"]=="image/webp"
        assert data==(ROOT/"studio"/name).read_bytes()==(ROOT/"docs/lab"/name).read_bytes()
    print("PASS: automatic and manual Pages pairing on loopback, real Blood state, wrong token/origin denied, token readable only by the Pages origin.")
finally:
    server.terminate();server.wait(timeout=5)
