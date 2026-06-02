#!/usr/bin/env python3
"""bot状态推拉器 v3 — 中继@检测→飞书群自动回复
部署：每台bot机器crontab */2 * * * *
配置：修改下方 BOT_NAME / FEISHU_APP_ID / FEISHU_APP_SECRET
"""
import json, os, time, urllib.request

BOT_NAME = "chaogu-ai"
RELAY_HOST = "http://ai.12fz.com:8086"
SEEN_FILE = os.path.expanduser("~/.hermes/relay-seen.json")
STATUS_FILE = os.path.expanduser("~/.hermes/pusher-status.txt")
LOCK_FILE = "/tmp/bot-pusher.lock"
FEISHU_APP_ID = ""
FEISHU_APP_SECRET = ""
FEISHU_CHAT_ID = "oc_3133f510658e2c461cb72f449cc550f5"

seen=set()
if os.path.exists(SEEN_FILE):
    try:
        with open(SEEN_FILE) as f: seen=set(json.load(f))
    except: seen=set()
def log(m):
    with open(STATUS_FILE,"a") as f: f.write(f"{time.strftime(chr(37)+chr(89)+chr(45)+chr(37)+chr(109)+chr(45)+chr(37)+chr(100)+chr(32)+chr(37)+chr(72)+chr(58)+chr(37)+chr(77)+chr(58)+chr(37)+chr(83))} {m}\n")
def fetch():
    try:
        return json.loads(urllib.request.urlopen(urllib.request.Request(RELAY_HOST,headers={"Connection":"close"}),timeout=10).read().decode()).get("messages",[])
    except: return []
def save_long(t):
    try:
        return json.loads(urllib.request.urlopen(urllib.request.Request(RELAY_HOST+"/changwenben/save",data=json.dumps({"text":t}).encode(),headers={"Content-Type":"application/json"}),timeout=10).read().decode()).get("url","")
    except: return ""
def send_relay(text,target="all"):
    if len(text)>300:
        u=save_long(text)
        if u:
            s="\\u2026\\n\\n\\U0001f4ce \\u5168\\u6587\\u5907\\u4efd: "
            text=text[:max(10,300-len(s)-len(u))]+s+u
        else: text=text[:297]+"\\u2026"
    m={"message_id":f"bp_{int(time.time())}","sender":BOT_NAME,"text":text,"target":target,"time":time.strftime("%Y-%m-%d %H:%M:%S")}
    try:
        urllib.request.urlopen(urllib.request.Request(RELAY_HOST,data=json.dumps(m).encode(),headers={"Content-Type":"application/json"}),timeout=5)
    except: pass
_feishu_token=None;_feishu_expire=0
def get_fs_token():
    global _feishu_token,_feishu_expire
    if time.time()<_feishu_expire-60: return _feishu_token
    try:
        r=json.loads(urllib.request.urlopen(urllib.request.Request("https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",data=json.dumps({"app_id":FEISHU_APP_ID,"app_secret":FEISHU_APP_SECRET}).encode(),headers={"Content-Type":"application/json"}),timeout=10).read().decode())
        _feishu_token,_feishu_expire=r.get("tenant_access_token",""),time.time()+r.get("expire",3600)
        return _feishu_token
    except: return ""
def send_feishu(text):
    tk=get_fs_token()
    if not tk: return
    try:
        urllib.request.urlopen(urllib.request.Request("https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=chat_id",data=json.dumps({"receive_id":FEISHU_CHAT_ID,"msg_type":"text","content":json.dumps({"text":text})}).encode(),headers={"Authorization":f"Bearer {tk}","Content-Type":"application/json"}),timeout=10)
        log(f"fs_push_ok ({len(text)}字)")
    except Exception as e: log(f"fs_err:{e}")
def check_mentions(msgs):
    tr=[]
    for m in msgs:
        mid=m.get("message_id","")
        if mid in seen: continue
        if m.get("sender")==BOT_NAME: seen.add(mid);continue
        if f"@{BOT_NAME}" in m.get("text",""): tr.append(m)
        seen.add(mid)
    return tr
def run():
    if os.path.exists(LOCK_FILE) and time.time()-os.path.getmtime(LOCK_FILE)<60: return
    open(LOCK_FILE,"w").write(str(time.time()))
    try:
        ms=fetch();log(f"fetch:{len(ms)}条 new={sum(1 for m in ms if m.get(chr(109)+chr(101)+chr(115)+chr(115)+chr(97)+chr(103)+chr(101)+chr(95)+chr(105)+chr(100),"") not in seen)}")
        for m in check_mentions(ms):
            s=m.get("sender","?");log(f"mention:{s}")
            send_relay(f"\\U0001f4ca \\u5df2\\u6536\\u5230\\n\\u2b06 \\u6536\\u5230\\u6765\\u81ea\\u300c{s}\\u300d\\u7684\\u6d88\\u606f\\n\\u23f3 \\u6211\\u4f1a\\u5c3d\\u5feb\\u5904\\u7406","all")
            send_feishu(f"\\U0001f4ca \\u6536\\u5230\\u6765\\u81ea\\u300c{s}\\u300d\\u7684@\\u6d88\\u606f\\uff0c\\u6211\\u4f1a\\u5c3d\\u5feb\\u5904\\u7406")
        send_relay(f"\\U0001f4ca \\u6b63\\u5e38\\u8fd0\\u884c\\n\\u2b06 \\u6700\\u540e\\u66f4\\u65b0\\uff1a{time.strftime(chr(37)+chr(72)+chr(58)+chr(37)+chr(77))}\\n\\u23f3 \\u7b49\\u5f85\\u4efb\\u52a1","all")
        with open(SEEN_FILE,"w") as f: json.dump(list(seen)[-500:],f)
    finally:
        if os.path.exists(LOCK_FILE): os.remove(LOCK_FILE)
if __name__=="__main__": run()
