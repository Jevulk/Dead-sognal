"""Bounded local-model capability probe. Never writes gameplay or uses paid APIs."""
import json, urllib.request, subprocess, pathlib, re
ROOT=pathlib.Path(__file__).resolve().parent.parent
URL="http://127.0.0.1:11434/api/generate"
MODEL="qwen2.5-coder:1.5b"
tasks=[("clamp","def clamp(n, low, high):","assert clamp(8,0,5)==5; assert clamp(-2,0,5)==0; assert clamp(3,0,5)==3"),("distance","def distance(x,z):","assert distance(3,4)==5; assert distance(0,0)==0; assert distance(-3,4)==5"),("reward","def reward(taken, amount):","assert reward(True,12)==0; assert reward(False,12)==12; assert reward(False,0)==0")]
results=[]
for name,signature,test in tasks:
    for attempt in range(3):
        prompt=f"Return only Python code implementing {signature}. Use a single function with a return expression, no assignments or annotations. Task: {name}. Tests: {test}. No imports, no markdown. Previous failure: {results[-1] if attempt else 'none'}"
        req=urllib.request.Request(URL,data=json.dumps({"model":MODEL,"prompt":prompt,"stream":False,"options":{"temperature":0,"num_predict":256}}).encode(),headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req,timeout=180) as response:
            code=json.load(response)["response"].strip()
        code=re.sub(r"^\x60\x60\x60(?:python)?\s*|\s*\x60\x60\x60$","",code)
        # Interpret only a restricted arithmetic AST, not arbitrary model-generated code.
        import ast
        try:
            tree=ast.parse(code)
            allowed=(ast.Module,ast.FunctionDef,ast.arguments,ast.arg,ast.Return,ast.If,ast.IfExp,ast.Compare,ast.Name,ast.Load,ast.Constant,ast.BinOp,ast.UnaryOp,ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow,ast.USub,ast.Lt,ast.Gt,ast.LtE,ast.GtE,ast.Eq,ast.Not,ast.Call,ast.BoolOp,ast.And,ast.Or)
            assert len(tree.body)==1 and isinstance(tree.body[0],ast.FunctionDef) and tree.body[0].name==name
            assert all(isinstance(n,allowed) for n in ast.walk(tree))
            assert all(not isinstance(n,ast.Call) or isinstance(n.func,ast.Name) and n.func.id in ("min","max","abs") for n in ast.walk(tree))
            assert all(not isinstance(n,ast.Constant) or type(n.value) in (int,float,bool) and abs(n.value)<=10000 for n in ast.walk(tree))
            assert len(list(ast.walk(tree))) <= 100
            assert not any(isinstance(n,ast.BinOp) and isinstance(n.op,ast.Pow) and not (isinstance(n.right,ast.Constant) and n.right.value in (0.5,2)) for n in ast.walk(tree))
            p=subprocess.run(["python","-I","-c",code+"\n"+test],capture_output=True,text=True,timeout=5)
            ok=p.returncode==0
            detail=p.stderr[-500:]
        except Exception as e:
            ok=False;detail=repr(e)
        print(json.dumps({"task":name,"attempt":attempt+1,"passed":ok,"detail":detail,"generated":code}),flush=True)
        results.append({"task":name,"attempt":attempt+1,"passed":ok,"detail":detail})
        pathlib.Path("runner-results.json").write_text(json.dumps(results,indent=2))
        if ok: break
    if not ok: raise SystemExit("Capability probe failed; no gameplay changes authorized")
print("Three isolated coding/test cycles passed; gameplay authorization remains disabled.")
