"""Headless VM interpreter with a deliberately limited Jack OS test shim."""
from collections import deque
from pathlib import Path
def word(v):
    v=int(v)&65535
    return v if v<32768 else v-65536

class VM:
    def __init__(self,folder,inputs=(),keys=()):
        self.funcs={}; self.statics={}; self.ram=[0]*32768
        self.hp=2048; self.strings={}; self.output=""; self.calls={}
        self.rectangles=[]; self.color=-1; self.freed=[]; self.steps=0
        self.inputs=deque(inputs); self.keys=deque(keys)
        for path in sorted(Path(folder).glob("*.vm")):
            name=None
            for line in path.read_text().splitlines():
                t=line.split("//",1)[0].split()
                if not t: continue
                if t[0]=="function":
                    name=t[1]
                    if name in self.funcs: raise ValueError("duplicate function "+name)
                    self.funcs[name]=(int(t[2]),[],{},path.stem)
                else:
                    if name is None: raise ValueError("VM command outside function")
                    _,body,labels,_=self.funcs[name]
                    if t[0]=="label": labels[t[1]]=len(body)
                    body.append(t)
    def alloc(self,n):
        if n<0 or self.hp+max(1,n)>=16384: raise ValueError("invalid allocation")
        p=self.hp; self.hp+=max(1,n); return p
    def builtin(self,name,a):
        if name in {"Array.new","Memory.alloc"}: return self.alloc(a[0])
        if name in {"Array.dispose","Memory.deAlloc"}: self.freed.append(a[0]); return 0
        if name=="Memory.peek": return self.ram[a[0]&32767]
        if name=="Memory.poke": self.ram[a[0]&32767]=word(a[1]); return 0
        if name=="Math.multiply": return word(a[0]*a[1])
        if name=="Math.divide":
            if not a[1]: raise ZeroDivisionError()
            return word(int(a[0]/a[1]))
        if name=="Math.abs": return word(abs(a[0]))
        if name=="Math.min": return min(a)
        if name=="Math.max": return max(a)
        if name=="String.new":
            p=self.alloc(a[0]+2); self.strings[p]=[a[0],""]; return p
        if name=="String.appendChar":
            p,c=a; limit,s=self.strings[p]
            if len(s)>=limit: raise ValueError("string overflow")
            self.strings[p][1]=s+chr(c&65535); return p
        if name=="Output.printString": self.output+=self.strings[a[0]][1]; return 0
        if name=="Output.printInt": self.output+=str(a[0]); return 0
        if name=="Output.printChar": self.output+=chr(a[0]&65535); return 0
        if name=="Output.println": self.output+="\n"; return 0
        if name=="Keyboard.readInt":
            self.output+=self.strings[a[0]][1]
            if not self.inputs: raise ValueError("input exhausted")
            return word(self.inputs.popleft())
        if name=="Keyboard.keyPressed": return self.keys.popleft() if self.keys else 0
        if name=="Screen.setColor": self.color=a[0]; return 0
        if name=="Screen.drawRectangle": self.rectangles.append((self.color,*a)); return 0
        if name in {"Screen.clearScreen","Output.moveCursor","Sys.wait"}: return 0
        raise ValueError("unsupported OS call "+name)
    def invoke(self,name,args=(),pointer=(0,0),depth=0):
        self.calls[name]=self.calls.get(name,0)+1
        if depth>200: raise RuntimeError("recursion limit")
        if name not in self.funcs: return word(self.builtin(name,list(args)))
        n,body,labels,file=self.funcs[name]
        local=[0]*n; arg=list(args); ptr=list(pointer); stack=[]; pc=0
        def read(seg,i):
            if seg=="constant": return i
            if seg=="local": return local[i]
            if seg=="argument": return arg[i]
            if seg=="pointer": return ptr[i]
            if seg=="temp": return self.ram[5+i]
            if seg=="static": return self.statics.get((file,i),0)
            if seg in {"this","that"}: return self.ram[(ptr[seg=="that"]+i)&32767]
            raise ValueError("unknown segment "+seg)
        def write(seg,i,value):
            v=word(value)
            if seg=="local": local[i]=v
            elif seg=="argument": arg[i]=v
            elif seg=="pointer": ptr[i]=v
            elif seg=="temp": self.ram[5+i]=v
            elif seg=="static": self.statics[file,i]=v
            elif seg in {"this","that"}: self.ram[(ptr[seg=="that"]+i)&32767]=v
            else: raise ValueError("unknown destination "+seg)
        while pc<len(body):
            self.steps+=1
            if self.steps>2_000_000: raise RuntimeError("VM step limit exceeded")
            t=body[pc]; pc+=1; op=t[0]
            if op=="push": stack.append(read(t[1],int(t[2])))
            elif op=="pop": write(t[1],int(t[2]),stack.pop())
            elif op in {"neg","not"}: stack.append(word(-stack.pop() if op=="neg" else ~stack.pop()))
            elif op in {"add","sub","eq","lt","gt","and","or"}:
                b=stack.pop(); a=stack.pop()
                stack.append(word({"add":a+b,"sub":a-b,"eq":-int(a==b),"lt":-int(a<b),"gt":-int(a>b),"and":a&b,"or":a|b}[op]))
            elif op=="label": pass
            elif op=="goto": pc=labels[t[1]]
            elif op=="if-goto":
                if stack.pop()!=0: pc=labels[t[1]]
            elif op=="call":
                count=int(t[2]); callargs=stack[-count:] if count else []
                if count: del stack[-count:]
                stack.append(self.invoke(t[1],callargs,ptr,depth+1))
            elif op=="return": return stack.pop()
            else: raise ValueError("unknown VM command "+op)
        raise ValueError("function ended without return "+name)
