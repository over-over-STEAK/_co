"""Compile original Project 11 cases and run deterministic headless VM checks."""
from pathlib import Path
from jack_compiler import compile_file
from vm_test_runtime import VM

ROOT=Path(__file__).parent
def check(condition,message):
    if not condition: raise AssertionError(message)
def test_case(name):
    folder=ROOT/"11"/name
    sources=sorted(folder.glob("*.jack"))
    for source in sources: compile_file(source)
    if name=="Seven":
        vm=VM(folder); vm.invoke("Main.main")
        check(vm.output=="7",repr(vm.output)); result=f"Output={vm.output}"
    elif name=="ConvertToBin":
        results=[]; total=0
        for val in (0,7,12345,32767,-1,-32768):
            vm=VM(folder); vm.ram[8000]=val; vm.invoke("Main.main")
            expected=[((val&65535)>>i)&1 for i in range(16)]
            actual=vm.ram[8001:8017]
            check(actual==expected,(val,actual,expected)); total+=vm.steps
            results.append(f"{val}: "+''.join(map(str,actual)))
        return len(sources),total,"RAM[8001..8016] (LSB first): "+ "; ".join(results)
    elif name=="Average":
        vm=VM(folder,inputs=[4,10,20,30,40]); vm.invoke("Main.main")
        check(vm.output.endswith("The average is 25"),vm.output); result=vm.output
    elif name=="ComplexArrays":
        vm=VM(folder); vm.invoke("Main.main")
        expected="".join(f"Test {i}: expected result: {v}; actual result: {v}\n" for i,v in enumerate([5,40,0,77,110],1))
        check(vm.output==expected,vm.output); result=vm.output.strip()
    elif name=="Square":
        vm=VM(folder,keys=[132,0,88,0,90,0,113,0]); vm.invoke("Main.main")
        for f in ["Square.new","Square.moveRight","Square.incSize","Square.decSize","Square.dispose","SquareGame.dispose"]:
            check(vm.calls.get(f,0)>0,f"missing call {f}")
        check(vm.rectangles and vm.rectangles[0]==(-1,0,0,30,30),"initial square rectangle mismatch")
        check(len(vm.freed)==2,"square objects not released"); check(not vm.keys,"not all keys consumed")
        result=f"right/resize/quit; rectangles={len(vm.rectangles)}, freed={len(vm.freed)}; first={vm.rectangles[0]}; last={vm.rectangles[-1]}"
    elif name=="Pong":
        vm=VM(folder,keys=[130,0,132,0,140]); vm.invoke("Main.main")
        for f in ["PongGame.new","Ball.new","Bat.new","Ball.move","Bat.setDirection","Ball.dispose","Bat.dispose","PongGame.dispose"]:
            check(vm.calls.get(f,0)>0,f"missing call {f}")
        check("Score: 0" in vm.output and "Game Over" in vm.output,vm.output)
        check(len(vm.freed)==3,"objects not released"); check(not vm.keys,"not all keys consumed")
        result=f"{vm.output}; rectangles={len(vm.rectangles)}, freed={len(vm.freed)}, directions={vm.calls['Bat.setDirection']}"
    else: raise ValueError(name)
    return len(sources),vm.steps,result
def main():
    names=["Seven","ConvertToBin","Square","Average","Pong","ComplexArrays"]
    report=["Project 11: compile original Jack sources, execute VM using headless interpreter + limited OS shim.","Not the official GUI VMEmulator; screen calls are recorded, not rendered."]
    passed=files=0
    for name in names:
        try:
            n,steps,result=test_case(name)
            passed+=1;files+=n;line=f"PASS {name}: {n} Jack file(s), {steps} executed VM instructions\n{result}"
        except Exception as e: line=f"FAIL {name}: {e!r}"
        report.append(line); (ROOT/"11"/name/"TEST_RESULT.txt").write_text(line+"\n",encoding="utf-8")
    report.append(f"Result: {passed}/{len(names)} project groups; {files} Jack files in successful groups")
    text="\n\n".join(report)+"\n"
    (ROOT/"TEST_RESULTS.txt").write_text(text,encoding="utf-8"); print(text,end="")
    return int(passed!=len(names))
if __name__=="__main__": raise SystemExit(main())
