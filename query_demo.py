#!/usr/bin/env python3
"""Query a local pinned pack over stdio and capture an actual receipt."""
import json, os, queue, subprocess, sys, threading
from pathlib import Path

def query(mcp, config, home):
    env={"PATH":os.environ["PATH"],"HOME":str(home),"LANG":"C.UTF-8"}
    proc=subprocess.Popen([str(mcp),"--config",str(config)],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=None,
                          text=True,encoding="utf-8",env=env)
    lines=queue.Queue()
    thread=threading.Thread(target=lambda:[lines.put(line) for line in proc.stdout],daemon=True)
    thread.start()
    def send(msg):
        proc.stdin.write(json.dumps({"jsonrpc":"2.0",**msg})+"\n")
        proc.stdin.flush()
    def call(id,method,params=None):
        send({"id":id,"method":method,**({"params":params} if params is not None else {})})
        while True:
            response=json.loads(lines.get(timeout=30))
            if response.get("id")==id:
                if "error" in response: raise RuntimeError(response["error"])
                result=response["result"]
                if result.get("isError"): raise RuntimeError(result)
                return result
    try:
        init=call(1,"initialize",{"protocolVersion":"2025-11-25","capabilities":{},
                                 "clientInfo":{"name":"cidr-review-demo","version":"1.0.0"}})
        assert init["serverInfo"]["name"]=="knolo", init
        send({"method":"notifications/initialized"})
        tools=call(2,"tools/list")
        assert "knolo_search" in [t["name"] for t in tools["tools"]]
        searched=call(3,"tools/call",{"name":"knolo_search","arguments":{
            "query":"CIDR overlap review","imageIds":["skills"]}})["structuredContent"]
        hit=next(h for h in searched["hits"] if h["imageId"]=="skills" and "C01" in h["excerpt"])
        result=call(4,"tools/call",{"name":"knolo_get","arguments":{
            "imageId":hit["imageId"],"objectId":hit["objectId"],"stateRoot":hit["stateRoot"]}})["structuredContent"]
        assert "C01" in result["content"] or "CIDR overlap review" in result["content"]
        verify=call(5,"tools/call",{"name":"knolo_verify","arguments":{"imageId":"skills"}})["structuredContent"]
        assert verify["results"][0]["valid"] and verify["results"][0]["stateRoot"]==hit["stateRoot"]
        receipt=searched["receipts"][0]["receiptId"]
        assert receipt.startswith("qr_")
        print(json.dumps({"receiptId":receipt,"hit":hit,"verified":True},indent=2))
        return receipt
    finally:
        proc.terminate()
        try: proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
if __name__ == "__main__":
    if len(sys.argv)!=4: raise SystemExit("usage: query_demo.py MCP_PATH CONFIG_PATH ISOLATED_HOME")
    query(*(Path(x).resolve() for x in sys.argv[1:]))
