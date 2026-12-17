"""Compile the small subset of Python used by engine.py to a portable ES module."""
import ast
import json
from pathlib import Path

OPS={ast.Add:"+",ast.Sub:"-",ast.Mod:"%",ast.Mult:"*",ast.LShift:"<<",ast.BitAnd:"&",
     ast.BitOr:"|",ast.BitXor:"^",ast.Invert:"~",ast.Not:"!",ast.USub:"-",ast.Or:"||",
     ast.And:"&&",ast.Eq:"===",ast.NotEq:"!==",ast.Gt:">",ast.Lt:"<",ast.GtE:">=",ast.LtE:"<="}


def e(n):
    if isinstance(n,ast.Name): return n.id
    if isinstance(n,ast.Constant): return json.dumps(n.value)
    if isinstance(n,ast.Subscript): return e(n.value)+"["+e(n.slice)+"]"
    if isinstance(n,ast.List): return "["+", ".join(map(e,n.elts))+"]"
    if isinstance(n,ast.Dict): return "{"+", ".join(e(k)+": "+e(v) for k,v in zip(n.keys,n.values))+"}"
    if isinstance(n,ast.BoolOp): return "("+(" "+OPS[type(n.op)]+" ").join(map(e,n.values))+")"
    if isinstance(n,ast.UnaryOp): return "("+OPS[type(n.op)]+e(n.operand)+")"
    if isinstance(n,ast.Compare) and len(n.ops)==1:
        return f"({e(n.left)} {OPS[type(n.ops[0])]} {e(n.comparators[0])})"
    if isinstance(n,ast.BinOp):
        a,b=e(n.left),e(n.right)
        if isinstance(n.op,ast.FloorDiv): return f"Math.floor({a} / {b})"
        if isinstance(n.op,ast.Mult) and a=="[0]": return f"Array({b}).fill(0)"
        return f"({a} {OPS[type(n.op)]} {b})"
    if isinstance(n,ast.Call):
        args=", ".join(map(e,n.args))
        if isinstance(n.func,ast.Name):
            if n.func.id=="len": return args+".length"
            return n.func.id+"("+args+")"
        obj=e(n.func.value)
        if n.func.attr=="pop" and args=="0": return obj+".shift()"
        method={"pop":"pop","copy":"slice","append":"push"}[n.func.attr]
        return f"{obj}.{method}({args})"
    raise ValueError(ast.dump(n))


def body(nodes,p=""):
    out=[]
    for n in nodes:
        if isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant): continue
        if isinstance(n,(ast.If,ast.While,ast.For,ast.FunctionDef)):
            if isinstance(n,ast.FunctionDef):
                args=", ".join(a.arg for a in n.args.args)
                head=f"export function {n.name}({args})"
            elif isinstance(n,ast.For):
                i=e(n.target)
                head=f"for ({i} of {e(n.iter)})"
                if e(n.iter.func)=="range":
                    head=f"for ({i}=0; {i}<{e(n.iter.args[0])}; {i}++)"
            else:
                head=("while" if isinstance(n,ast.While) else "if")+" ("+e(n.test)+")"
            out.append(p+head+" {")
            if isinstance(n,ast.FunctionDef):
                names=sorted({v.id for v in ast.walk(n) if isinstance(v,ast.Name) and isinstance(v.ctx,ast.Store)})
                if names: out.append("  let "+", ".join(names)+";")
            out.append(body(n.body,p+"  "))
            if getattr(n,"orelse",[]):
                out.extend([p+"} else {",body(n.orelse,p+"  ")])
            out.append(p+"}")
            continue
        if isinstance(n,ast.Assign): line=e(n.targets[0])+" = "+e(n.value)
        elif isinstance(n,ast.AugAssign): line=e(n.target)+" "+OPS[type(n.op)]+"= "+e(n.value)
        elif isinstance(n,ast.Break): line="break"
        elif isinstance(n,ast.Expr): line=e(n.value)
        elif isinstance(n,ast.Return): line="return "+e(n.value)
        else: raise ValueError(ast.dump(n))
        out.append(p+line+";")
    return "\n".join(out)

if __name__=="__main__":
    source=ast.parse(Path("engine.py").read_text())
    Path("dist/engine.mjs").write_text("// Compiled from engine.py by build.py\n"+body(source.body)+"\n")
