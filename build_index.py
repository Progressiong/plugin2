import ast, hashlib, json
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FIELDS=("id","name","description","author","version","icon","app_version","sdk_version","requirements","category")
def main():
    index=ROOT/"extera-plugins.json"
    previous={}
    if index.exists():
        previous={p["id"]:p for p in json.loads(index.read_text(encoding="utf-8")).get("plugins",[])}
    plugins=[]
    for path in sorted((ROOT/"plugins").rglob("*.plugin")):
        meta={}
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
                key=node.targets[0].id
                if key.startswith("__") and key.endswith("__") and key[2:-2] in FIELDS:
                    meta[key[2:-2]]=ast.literal_eval(node.value)
        data=path.read_bytes()
        digest=hashlib.sha256(data).hexdigest()
        old=previous.get(meta.get("id"),{})
        updated=old.get("updated_at") if old.get("sha256")==digest else datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        plugins.append({**meta,"file":path.relative_to(ROOT).as_posix(),"sha256":digest,"size":len(data),"updated_at":updated})
    ids=[p["id"] for p in plugins]
    if len(ids)!=len(set(ids)): raise SystemExit("Duplicate plugin id")
    data={"schema":1,"name":"Dohvi Plugins","description":"Visual customization plugins for exteraGram.","author":"Progressiong","homepage":"https://github.com/Progressiong/plugin2","plugins":plugins}
    index.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__": main()
