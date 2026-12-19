"""Generate a bounded gameplay patch in a disposable checkout, never push."""
import ast,json,pathlib,urllib.request,re
root=pathlib.Path(__file__).resolve().parent.parent
path=root/"index.html"
source=path.read_text()
anchor="cacheFound=true;$('msg').textContent='Hidden supply cache recovered';"
assert source.count(anchor)==1
feedback=""
for attempt in range(3):
    prompt="Existing JavaScript: "+anchor+" . Generate ONLY a Python function def cache_reward(taken, reserve): returning the new reserve ammunition count. If taken is true, return reserve unchanged; otherwise add exactly 6. Single return expression, no imports. "+feedback
    req=urllib.request.Request("http://127.0.0.1:11434/api/generate",data=json.dumps({"model":"qwen2.5-coder:1.5b","prompt":prompt,"stream":False,"options":{"temperature":0,"num_predict":160}}).encode(),headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=180) as r: code=json.load(r)["response"].strip()
    code=re.sub(r"^\x60\x60\x60(?:python)?\s*|\s*\x60\x60\x60$","",code)
    try:
        tree=ast.parse(code)
        assert len(tree.body)==1
        f=tree.body[0]
        assert isinstance(f,ast.FunctionDef) and f.name=="cache_reward"
        assert [a.arg for a in f.args.args]==["taken","reserve"] and len(f.body)==1 and isinstance(f.body[0],ast.Return)
        def translate(n):
            if isinstance(n,ast.Name) and n.id in ("taken","reserve"): return n.id
            if isinstance(n,ast.Constant) and type(n.value)==int and n.value in (0,6): return str(n.value)
            if isinstance(n,ast.IfExp): return "("+translate(n.test)+"?"+translate(n.body)+":"+translate(n.orelse)+")"
            if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Add): return "("+translate(n.left)+"+"+translate(n.right)+")"
            if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.Not): return "!"+translate(n.operand)
            raise ValueError("Unsupported expression")
        expr=translate(f.body[0].value)
        patch="reserve=(function(taken,reserve){return "+expr+"})(cacheFound,reserve);"+anchor
        path.write_text(source.replace(anchor,patch))
        pathlib.Path("gameplay-candidate.json").write_text(json.dumps({"attempt":attempt+1,"generated":code,"expression":expr},indent=2))
        print("Generated candidate:",expr)
        break
    except Exception as e:
        feedback="Previous output rejected: "+repr(e)
else: raise SystemExit("No valid candidate")
