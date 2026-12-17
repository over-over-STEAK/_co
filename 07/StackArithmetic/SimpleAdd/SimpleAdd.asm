// File: SimpleAdd.vm
// line 8: push constant 7
@7
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 9: push constant 8
@8
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 10: add
@SP
AM=M-1
D=M
A=A-1
M=D+M
