// File: BasicTest.vm
// line 8: push constant 10
@10
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 9: pop local 0
@0
D=A
@LCL
D=D+M
@R13
M=D
@SP
AM=M-1
D=M
@R13
A=M
M=D
// line 10: push constant 21
@21
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 11: push constant 22
@22
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 12: pop argument 2
@2
D=A
@ARG
D=D+M
@R13
M=D
@SP
AM=M-1
D=M
@R13
A=M
M=D
// line 13: pop argument 1
@1
D=A
@ARG
D=D+M
@R13
M=D
@SP
AM=M-1
D=M
@R13
A=M
M=D
// line 14: push constant 36
@36
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 15: pop this 6
@6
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
// line 16: push constant 42
@42
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 17: push constant 45
@45
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 18: pop that 5
@5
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
// line 19: pop that 2
@2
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
// line 20: push constant 510
@510
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 21: pop temp 6
@SP
AM=M-1
D=M
@11
M=D
// line 22: push local 0
@0
D=A
@LCL
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 23: push that 5
@5
D=A
@THAT
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 24: add
@SP
AM=M-1
D=M
A=A-1
M=D+M
// line 25: push argument 1
@1
D=A
@ARG
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 26: sub
@SP
AM=M-1
D=M
A=A-1
M=M-D
// line 27: push this 6
@6
D=A
@THIS
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 28: push this 6
@6
D=A
@THIS
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 29: add
@SP
AM=M-1
D=M
A=A-1
M=D+M
// line 30: sub
@SP
AM=M-1
D=M
A=A-1
M=M-D
// line 31: push temp 6
@11
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 32: add
@SP
AM=M-1
D=M
A=A-1
M=D+M
