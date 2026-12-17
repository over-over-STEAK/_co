// File: PointerTest.vm
// line 9: push constant 3030
@3030
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 10: pop pointer 0
@SP
AM=M-1
D=M
@3
M=D
// line 11: push constant 3040
@3040
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 12: pop pointer 1
@SP
AM=M-1
D=M
@4
M=D
// line 13: push constant 32
@32
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 14: pop this 2
@2
D=A
@THIS
D=D+M
@R13
M=D
@SP
AM=M-1
D=M
@R13
A=M
M=D
// line 15: push constant 46
@46
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 16: pop that 6
@6
D=A
@THAT
D=D+M
@R13
M=D
@SP
AM=M-1
D=M
@R13
A=M
M=D
// line 17: push pointer 0
@3
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 18: push pointer 1
@4
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 19: add
@SP
AM=M-1
D=M
A=A-1
M=D+M
// line 20: push this 2
@2
D=A
@THIS
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 21: sub
@SP
AM=M-1
D=M
A=A-1
M=M-D
// line 22: push that 6
@6
D=A
@THAT
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 23: add
@SP
AM=M-1
D=M
A=A-1
M=D+M
