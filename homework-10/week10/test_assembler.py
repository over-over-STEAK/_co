import unittest
from pathlib import Path

from assembler import assemble, encode_c

ROOT = Path(__file__).parent


class AssemblerTests(unittest.TestCase):
    def test_add(self):
        expected = [
            "0000000000000010", "1110110000010000",
            "0000000000000011", "1110000010010000",
            "0000000000000000", "1110001100001000",
        ]
        self.assertEqual(assemble((ROOT / "Add.asm").read_text()), expected)

    def test_a_boundaries(self):
        self.assertEqual(assemble("@0\n@32767"), ["0"*16, "0"+"1"*15])

    def test_all_predefined(self):
        names = [f"R{i}" for i in range(16)] + [
            "SP", "LCL", "ARG", "THIS", "THAT", "SCREEN", "KBD"]
        expected = list(range(16)) + [0, 1, 2, 3, 4, 16384, 24576]
        self.assertEqual([int(x, 2) for x in assemble("\n".join("@"+n for n in names))], expected)

    def test_variables(self):
        self.assertEqual([int(x, 2) for x in assemble("@x\n@y\n@x")], [16,17,16])

    def test_forward_backward_labels(self):
        source = "@END\n0;JMP\n(LOOP)\n@LOOP\n(END)\n@END"
        output = assemble(source)
        self.assertEqual([int(output[i], 2) for i in (0,2,3)], [3,2,3])

    def test_whitespace_comments(self):
        self.assertEqual(assemble("// comment\n @ 2 // load\n\n D = A"),
                         ["0000000000000010", "1110110000010000"])

    def test_c_fields(self):
        self.assertEqual(encode_c("AMD=D+M;JNE"), "1111000010111101")
        self.assertEqual(encode_c("0;JMP"), "1110101010000111")
        self.assertEqual(encode_c("D=M"), "1111110000010000")

    def test_all_computations(self):
        # Independent expected ALU code table in specification order.
        expressions = "0 1 -1 D A !D !A -D -A D+1 A+1 D-1 A-1 D+A D-A A-D D&A D|A M !M -M M+1 M-1 D+M D-M M-D D&M D|M".split()
        expected = [42,63,58,12,48,13,49,15,51,31,55,14,50,2,19,7,0,21,112,113,115,119,114,66,83,71,64,85]
        self.assertEqual([int(encode_c(comp)[3:10],2) for comp in expressions], expected)

    def test_dest_and_jump(self):
        for expected, dest in enumerate(["","M","D","DM","A","AM","AD","ADM"]):
            command = (dest+"=" if dest else "")+"0"
            self.assertEqual(int(encode_c(command)[10:13],2), expected)
        for expected, jump in enumerate(["","JGT","JEQ","JGE","JLT","JNE","JLE","JMP"]):
            self.assertEqual(int(encode_c("0"+(";" + jump if jump else ""))[13:],2),expected)

    def test_invalid_commands(self):
        for source in ("@32768", "@-1", "@", "@2abc", "(X", "(R0)", "(X)\n(X)",
                       "D=Q", "D=0;NO", "DD=A", "D=", "D;"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                assemble(source)

    def test_symbol_table_resets(self):
        assemble("@x\n@y")
        self.assertEqual(assemble("@y"), ["0000000000010000"])

    def test_loop_binary(self):
        output = assemble((ROOT / "examples/SumLoop.asm").read_text())
        self.assertEqual(len(output), 24)
        self.assertEqual(int(output[8], 2), 18)  # END ROM address
        self.assertEqual(int(output[16], 2), 4)  # LOOP ROM address
        self.assertEqual(int(output[22], 2), 22)  # HALT ROM address
        self.assertTrue(all(len(word)==16 and set(word)<=set("01") for word in output))


if __name__ == "__main__":
    unittest.main()
