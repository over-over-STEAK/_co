"""Emit VM commands."""
class VMWriter:
    def __init__(self): self.lines=[]
    def emit(self,*words): self.lines.append(" ".join(map(str,words)))
    def push(self,seg,index): self.emit("push",seg,index)
    def pop(self,seg,index): self.emit("pop",seg,index)
    def arithmetic(self,op): self.emit(op)
    def label(self,name): self.emit("label",name)
    def goto(self,name): self.emit("goto",name)
    def if_goto(self,name): self.emit("if-goto",name)
    def call(self,name,n): self.emit("call",name,n)
    def function(self,name,n): self.emit("function",name,n)
    def return_(self): self.emit("return")
    def text(self): return "\n".join(self.lines)+"\n"
