import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from tokenizer import tokenize
from symbol_table import SymbolTable
from compilation_engine import CompilationEngine
from vm_test_runtime import VM

def compile_text(s):
    return CompilationEngine(s).compile()
def execute(s):
    with TemporaryDirectory() as d:
        Path(d,"Main.vm").write_text(compile_text(s))
        vm=VM(d)
        return vm.invoke("Main.main"),vm.output

class CompilerTests(unittest.TestCase):
    def test_lexer_comments_and_strings(self):
        tokens=tokenize('/* header */ class Main { // comment\n "a//b/*c*/<&" }')
        self.assertEqual([t.value for t in tokens if t.kind=="stringConstant"],["a//b/*c*/<&"])
    def test_invalid_integer(self):
        with self.assertRaises(ValueError): tokenize("32768")
    def test_unterminated_comment(self):
        with self.assertRaises(ValueError): tokenize("/* oops")
    def test_unterminated_string(self):
        with self.assertRaises(ValueError): tokenize('"oops')
    def test_scope_shadowing(self):
        t=SymbolTable();t.define("x","int","field");t.define("x","char","var")
        self.assertEqual(t.get("x"),("char","var",0))
        t.start_subroutine()
        self.assertEqual(t.get("x"),("int","field",0))
    def test_duplicate_variable(self):
        with self.assertRaises(ValueError): compile_text("class Main {function void main(){var int x,x;return;}}")
    def test_undefined_variable(self):
        with self.assertRaises(ValueError): compile_text("class Main {function void main(){let x=1;return;}}")
    def test_integer_expression(self):
        self.assertEqual(execute("class Main {function int main(){return 1+(2*3);}}")[0],7)
    def test_left_to_right(self):
        self.assertEqual(execute("class Main {function int main(){return 1+2*3;}}")[0],9)
    def test_boolean(self):
        self.assertEqual(execute("class Main {function boolean main(){return (3>2)&(~false);}}")[0],-1)
    def test_if_else(self):
        self.assertEqual(execute("class Main {function int main(){var int x; if (false) {let x=2;} else {let x=5;} return x;}}")[0],5)
    def test_while(self):
        self.assertEqual(execute("class Main {function int main(){var int x; while(x<5){let x=x+1;} return x;}}")[0],5)
    def test_static(self):
        self.assertEqual(execute("class Main {static int x; function int main(){let x=42;return x;}}")[0],42)
    def test_constructor_and_method(self):
        s="class Main {field int x; constructor Main new(int v){let x=v;return this;} method int get(){return x;} function int main(){var Main m;let m=Main.new(17);return m.get();}}"
        self.assertEqual(execute(s)[0],17)
    def test_implicit_method(self):
        s="class Main {field int x; constructor Main new(){let x=12;return this;} method int get(){return twice();} method int twice(){return x+x;} function int main(){var Main m;let m=Main.new();return m.get();}}"
        self.assertEqual(execute(s)[0],24)
    def test_forward_call(self):
        s="class Main {function int main(){return triple(3);} function int triple(int n){return n*3;}}"
        self.assertEqual(execute(s)[0],9)
    def test_recursion(self):
        s="class Main {function int main(){return Main.f(5);} function int f(int n){if(n<2){return 1;}return n*Main.f(n-1);}}"
        self.assertEqual(execute(s)[0],120)
    def test_array_nested(self):
        s="class Main {function int main(){var Array a;let a=Array.new(4);let a[0]=1;let a[a[0]]=42;return a[1];}}"
        self.assertEqual(execute(s)[0],42)
    def test_strings(self):
        s='class Main {function void main(){do Output.printString("hi // <&");return;}}'
        self.assertEqual(execute(s)[1],"hi // <&")
    def test_trailing_input(self):
        with self.assertRaises(ValueError): compile_text("class Main {} class Other {}")
if __name__=="__main__": unittest.main()
