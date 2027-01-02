#!/usr/bin/env python3
"""Create reciprocal PRIVATE Tidefall pairing files from public IDs only.
No server, account, paid service, secret key or gameplay code.
"""
import argparse,base64,ipaddress,json,secrets
from pathlib import Path

def public(path):
    text=path.read_text().strip()
    raw=base64.b64decode(text,validate=True)
    assert len(raw)==32 and base64.b64encode(raw).decode()==text,"invalid public ID"
    return text

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--host-public",type=Path,required=True)
    p.add_argument("--guest-public",type=Path,required=True)
    p.add_argument("--address",required=True,help="Host private IPv4 with port, e.g. 192.168.1.50:43191")
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    ip,sep,port=a.address.partition(":")
    parsed=ipaddress.IPv4Address(ip)
    allowed=any(parsed in ipaddress.IPv4Network(n) for n in ["127.0.0.0/8","10.0.0.0/8","172.16.0.0/12","192.168.0.0/16"])
    assert sep and allowed and 1024<=int(port)<=65535,"private IPv4 and unprivileged port required"
    keys=[public(a.host_public),public(a.guest_public)]
    assert keys[0]!=keys[1],"pair requires two distinct player identities"
    a.output.mkdir(parents=True,exist_ok=True);nonce=secrets.token_hex(32)
    for actor,label in enumerate(["host","guest"]):
        with (a.output/f"{label}-pair.json").open("x") as f:
            json.dump(dict(version=1,actor=actor,address=a.address,public_b64=keys[1-actor],nonce=nonce),f,indent=2)
            f.write("\n")
    print("Copy host-pair.json to the host's ~/.tidefall-peer-pair.json.")
    print("Copy guest-pair.json to the guest's ~/.tidefall-peer-pair.json.")
if __name__=="__main__":main()
