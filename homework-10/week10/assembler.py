"""Two-pass assembler for the Nand2Tetris Hack instruction set."""
import argparse
import re
from pathlib import Path

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101",
    "!A": "0110001", "-D": "0001111", "-A": "0110011",
    "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011",
    "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
    "D-M": "1010011", "M-D": "1000111", "D&M": "1000000",
    "D|M": "1010101",
}
JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}
SYMBOL = re.compile(r"[A-Za-z_.$:][A-Za-z0-9_.$:]*\Z")


def predefined_symbols():
    """Return a new symbol table for each assembly operation."""
    table = {f"R{i}": i for i in range(16)}
    table.update(SP=0, LCL=1, ARG=2, THIS=3, THAT=4,
                 SCREEN=16384, KBD=24576)
    return table


def parse(source):
    """Remove comments and whitespace, preserving source line numbers."""
    commands = []
    for number, raw in enumerate(source.splitlines(), 1):
        command = "".join(raw.split("//", 1)[0].split())
        if command:
            commands.append((number, command))
    return commands


def first_pass(commands, symbols):
    """Resolve labels to ROM addresses; labels consume no instruction."""
    instructions = []
    rom = 0
    for line, command in commands:
        if command.startswith("("):
            label = command[1:-1]
            if not command.endswith(")") or not SYMBOL.fullmatch(label):
                raise ValueError(f"line {line}: invalid label {command}")
            if label in symbols:
                raise ValueError(f"line {line}: duplicate/reserved label {label}")
            if rom > 32767:
                raise ValueError(f"line {line}: label outside ROM")
            symbols[label] = rom
        else:
            if rom >= 32768:
                raise ValueError(f"line {line}: program exceeds ROM capacity")
            instructions.append((line, command))
            rom += 1
    return instructions


def encode_c(command):
    """Translate dest=comp;jump into 111 + comp(7) + dest(3) + jump(3)."""
    if command.count("=") > 1 or command.count(";") > 1:
        raise ValueError(f"invalid C-instruction {command}")
    left, sep, jump = command.partition(";")
    if sep and not jump:
        raise ValueError("empty jump field")
    if "=" in left:
        dest, comp = left.split("=")
        if not dest:
            raise ValueError("empty destination")
    else:
        dest, comp = "", left
    if any(d not in "ADM" for d in dest) or len(set(dest)) != len(dest):
        raise ValueError(f"invalid destination {dest}")
    if comp not in COMP:
        raise ValueError(f"invalid computation {comp}")
    if jump not in JUMP:
        raise ValueError(f"invalid jump {jump}")
    dest_bits = "".join("1" if d in dest else "0" for d in "ADM")
    return "111" + COMP[comp] + dest_bits + JUMP[jump]


def assemble(source):
    """Return binary instruction strings, assigning variables from RAM[16]."""
    symbols = predefined_symbols()
    instructions = first_pass(parse(source), symbols)
    output = []
    next_ram = 16
    for line, command in instructions:
        try:
            if command.startswith("@"):
                operand = command[1:]
                if re.fullmatch(r"[0-9]+", operand):
                    address = int(operand)
                elif SYMBOL.fullmatch(operand):
                    if operand not in symbols:
                        if next_ram >= 16384:
                            raise ValueError("variable RAM exhausted")
                        symbols[operand] = next_ram
                        next_ram += 1
                    address = symbols[operand]
                else:
                    raise ValueError(f"invalid A-instruction {command}")
                if not 0 <= address <= 32767:
                    raise ValueError("A-instruction address must be 0..32767")
                output.append(f"{address:016b}")
            else:
                output.append(encode_c(command))
        except ValueError as error:
            raise ValueError(f"line {line}: {error}") from error
    return output


def main():
    parser = argparse.ArgumentParser(description="Hack assembly to binary")
    parser.add_argument("source", type=Path, help="input .asm file")
    parser.add_argument("-o", "--output", type=Path, help="output .hack file")
    args = parser.parse_args()
    output = args.output or args.source.with_suffix(".hack")
    if args.source.resolve() == output.resolve():
        parser.exit(1, "Error: input and output must be different files\n")
    try:
        binary = assemble(args.source.read_text(encoding="utf-8-sig"))
        output.write_text("".join(word + "\n" for word in binary), encoding="ascii")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(f"Assembled {len(binary)} instructions -> {output}")


if __name__ == "__main__":
    main()
