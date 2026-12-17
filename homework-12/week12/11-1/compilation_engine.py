"""Recursive-descent Jack parser and VM code generator."""
from tokenizer import tokenize
from symbol_table import SymbolTable
from vm_writer import VMWriter

OPS={"+":"add","-":"sub","&":"and","|":"or","<":"lt",">":"gt","=":"eq","*":"Math.multiply","/":"Math.divide"}
SEG={"field":"this","static":"static","argument":"argument","var":"local"}

def signatures(tokens):
    """Pre-scan class-level declarations so forward calls know their kind."""
    depth=0; result={}
    for i,t in enumerate(tokens):
        if t.kind=="symbol" and t.value=="{": depth+=1
        elif t.kind=="symbol" and t.value=="}": depth-=1
        elif depth==1 and t.kind=="keyword" and t.value in {"constructor","function","method"}:
            result[tokens[i+2].value]=t.value
    return result

class CompilationEngine:
    def __init__(self,source):
        self.tokens=tokenize(source); self.i=0
        self.table=SymbolTable(); self.vm=VMWriter()
        self.class_name=""; self.serial=0; self.kind=""
        self.signatures=signatures(self.tokens)
    @property
    def token(self): return self.tokens[self.i]
    def peek(self): return self.token.value
    def is_(self,*v): return self.token.kind in {"symbol","keyword"} and self.peek() in v
    def fail(self,msg): raise ValueError(f"line {self.token.line}: {msg}, got {self.peek()!r}")
    def take(self):
        t=self.token
        if t.kind=="eof": self.fail("unexpected EOF")
        self.i+=1; return t.value
    def expect(self,v):
        if not self.is_(v): self.fail(f"expected {v}")
        return self.take()
    def ident(self):
        if self.token.kind!="identifier": self.fail("expected identifier")
        return self.take()
    def type_(self,void=False):
        if self.is_("int","char","boolean") or (void and self.is_("void")): return self.take()
        return self.ident()
    def label(self,prefix):
        self.serial+=1; return f"{prefix}{self.serial}"
    def push_var(self,name):
        _,kind,i=self.table.require(name); self.vm.push(SEG[kind],i)
    def pop_var(self,name):
        _,kind,i=self.table.require(name); self.vm.pop(SEG[kind],i)
    def declarations(self,kind):
        type_=self.type_()
        self.table.define(self.ident(),type_,kind)
        while self.is_(","):
            self.take(); self.table.define(self.ident(),type_,kind)
        self.expect(";")
    def compile(self):
        self.expect("class"); self.class_name=self.ident(); self.expect("{")
        while self.is_("static","field"): self.declarations(self.take())
        while self.is_("constructor","function","method"): self.subroutine()
        self.expect("}")
        if self.token.kind!="eof": self.fail("trailing input")
        return self.vm.text()
    def subroutine(self):
        self.table.start_subroutine()
        self.kind=self.take(); self.type_(True); name=self.ident()
        if self.kind=="method": self.table.define("this",self.class_name,"argument")
        self.expect("(")
        if not self.is_(")"):
            while True:
                t=self.type_(); self.table.define(self.ident(),t,"argument")
                if not self.is_(","): break
                self.take()
        self.expect(")"); self.expect("{")
        while self.is_("var"):
            self.take(); self.declarations("var")
        self.vm.function(self.class_name+"."+name,self.table.count("var"))
        if self.kind=="constructor":
            self.vm.push("constant",self.table.count("field")); self.vm.call("Memory.alloc",1); self.vm.pop("pointer",0)
        elif self.kind=="method":
            self.vm.push("argument",0); self.vm.pop("pointer",0)
        self.statements(); self.expect("}")
    def statements(self):
        while self.is_("let","if","while","do","return"):
            op=self.take(); getattr(self,"stmt_"+op)()
    def stmt_let(self):
        name=self.ident()
        array=self.is_("[")
        if array:
            self.take(); self.push_var(name); self.expression(); self.expect("]"); self.vm.arithmetic("add")
        self.expect("="); self.expression(); self.expect(";")
        if array:
            self.vm.pop("temp",0); self.vm.pop("pointer",1); self.vm.push("temp",0); self.vm.pop("that",0)
        else: self.pop_var(name)
    def stmt_if(self):
        yes=self.label("IF_TRUE"); no=self.label("IF_FALSE"); end=self.label("IF_END")
        self.expect("("); self.expression(); self.expect(")")
        self.vm.if_goto(yes); self.vm.goto(no); self.vm.label(yes)
        self.expect("{"); self.statements(); self.expect("}")
        if self.is_("else"):
            self.take(); self.vm.goto(end); self.vm.label(no)
            self.expect("{"); self.statements(); self.expect("}"); self.vm.label(end)
        else: self.vm.label(no)
    def stmt_while(self):
        start=self.label("WHILE_START"); body=self.label("WHILE_BODY"); end=self.label("WHILE_END")
        self.vm.label(start); self.expect("("); self.expression(); self.expect(")")
        self.vm.if_goto(body); self.vm.goto(end); self.vm.label(body)
        self.expect("{"); self.statements(); self.expect("}"); self.vm.goto(start); self.vm.label(end)
    def stmt_do(self):
        self.call(self.ident()); self.expect(";"); self.vm.pop("temp",0)
    def stmt_return(self):
        if self.is_(";"): self.vm.push("constant",0)
        else: self.expression()
        self.expect(";"); self.vm.return_()
    def expression(self):
        self.term()
        while self.token.kind=="symbol" and self.peek() in OPS:
            op=self.take(); self.term()
            if op in "*/": self.vm.call(OPS[op],2)
            else: self.vm.arithmetic(OPS[op])
    def term(self):
        t=self.token
        if t.kind=="integerConstant": self.vm.push("constant",int(self.take()))
        elif t.kind=="stringConstant":
            s=self.take(); self.vm.push("constant",len(s)); self.vm.call("String.new",1)
            for ch in s:
                self.vm.push("constant",ord(ch)); self.vm.call("String.appendChar",2)
        elif self.is_("true","false","null","this"):
            v=self.take()
            if v=="this": self.vm.push("pointer",0)
            else:
                self.vm.push("constant",0)
                if v=="true": self.vm.arithmetic("not")
        elif self.is_("(","-","~"):
            v=self.take()
            if v=="(": self.expression(); self.expect(")")
            else: self.term(); self.vm.arithmetic("neg" if v=="-" else "not")
        elif t.kind=="identifier":
            name=self.ident()
            if self.is_("["):
                self.take(); self.push_var(name); self.expression(); self.expect("]")
                self.vm.arithmetic("add"); self.vm.pop("pointer",1); self.vm.push("that",0)
            elif self.is_("(","."): self.call(name)
            else: self.push_var(name)
        else: self.fail("expected term")
    def call(self,name):
        n=0
        if self.is_("."):
            self.take(); sub=self.ident(); item=self.table.get(name)
            if item:
                self.push_var(name); n=1; name=item[0]+"."+sub
            else: name=name+"."+sub
        else:
            kind=self.signatures.get(name)
            if kind is None: self.fail("unknown subroutine "+name)
            if kind=="method":
                if self.kind=="function": self.fail("method call without receiver")
                self.vm.push("pointer",0); n=1
            name=self.class_name+"."+name
        self.expect("(")
        if not self.is_(")"):
            while True:
                self.expression(); n+=1
                if not self.is_(","): break
                self.take()
        self.expect(")"); self.vm.call(name,n)
