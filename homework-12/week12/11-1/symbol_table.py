"""Class and subroutine scopes; each kind receives a sequential index."""
class SymbolTable:
    def __init__(self):
        self.cls={}; self.sub={}; self.counts=dict(static=0,field=0,argument=0,var=0)
    def start_subroutine(self):
        self.sub.clear(); self.counts["argument"]=self.counts["var"]=0
    def define(self,name,type_,kind):
        table=self.cls if kind in {"static","field"} else self.sub
        if name in table: raise ValueError(f"duplicate variable {name}")
        table[name]=(type_,kind,self.counts[kind]); self.counts[kind]+=1
    def get(self,name):
        return self.sub.get(name,self.cls.get(name))
    def require(self,name):
        item=self.get(name)
        if item is None: raise ValueError(f"undefined variable {name}")
        return item
    def count(self,kind):
        return self.counts[kind]
