"""Compile one Jack file or all .jack files in a directory to VM files."""
import argparse
from pathlib import Path
from compilation_engine import CompilationEngine

def compile_file(path):
    p=Path(path); engine=CompilationEngine(p.read_text(encoding="utf-8-sig"))
    result=engine.compile()
    if engine.class_name!=p.stem: raise ValueError(f"class {engine.class_name} does not match {p.name}")
    out=p.with_suffix(".vm"); out.write_text(result,encoding="utf-8"); return out

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("source",type=Path); a=p.parse_args()
    files=sorted(a.source.glob("*.jack")) if a.source.is_dir() else [a.source]
    if not files or any(f.suffix!=".jack" for f in files): p.exit(1,"Expected .jack file or directory\n")
    for f in files:
        try: print(f"Compiled {f} -> {compile_file(f)}")
        except (OSError,ValueError) as e: p.exit(1,f"{f}: {e}\n")
if __name__=="__main__": main()
