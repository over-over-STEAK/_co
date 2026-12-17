"""Jack lexical analyzer, preserving source line numbers."""
import re
from dataclasses import dataclass

KEYWORDS=set("class constructor function method field static var int char boolean void true false null this let do if else while return".split())
SYMBOLS=set("{}()[].,;+-*/&|<>=~")
@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    line: int

def tokenize(source):
    i=0; line=1; out=[]
    while i<len(source):
        ch=source[i]
        if ch.isspace():
            line+=ch=="\n"; i+=1; continue
        if source.startswith("//",i):
            j=source.find("\n",i); i=len(source) if j<0 else j; continue
        if source.startswith("/*",i):
            j=source.find("*/",i+2)
            if j<0: raise ValueError(f"line {line}: unterminated comment")
            line+=source[i:j+2].count("\n"); i=j+2; continue
        if ch=='"':
            j=source.find('"',i+1)
            if j<0 or "\n" in source[i+1:j]: raise ValueError(f"line {line}: unterminated string")
            out.append(Token("stringConstant",source[i+1:j],line)); i=j+1; continue
        if ch in SYMBOLS:
            out.append(Token("symbol",ch,line)); i+=1; continue
        m=re.match(r"[A-Za-z_][A-Za-z0-9_]*|[0-9]+",source[i:])
        if not m: raise ValueError(f"line {line}: invalid character {ch!r}")
        word=m.group(); i+=len(word)
        if word[0].isdigit():
            if int(word)>32767 or (i<len(source) and (source[i].isalpha() or source[i]=="_")): raise ValueError(f"line {line}: invalid integer {word}")
            kind="integerConstant"
        else: kind="keyword" if word in KEYWORDS else "identifier"
        out.append(Token(kind,word,line))
    out.append(Token("eof","<EOF>",line))
    return out
