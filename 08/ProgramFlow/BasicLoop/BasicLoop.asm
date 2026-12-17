// File: BasicLoop.vm
// line 10: push constant 0
@0
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 11: pop local 0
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
// line 12: label LOOP
(BasicLoop$LOOP)
// line 13: push argument 0
@0
D=A
@ARG
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 14: push local 0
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
// line 15: add
@SP
AM=M-1
D=M
A=A-1
M=D+M
// line 16: pop local 0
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
// line 17: push argument 0
@0
D=A
@ARG
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 18: push constant 1
@1
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 19: sub
@SP
AM=M-1
D=M
A=A-1
M=M-D
// line 20: pop argument 0
@0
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
// line 21: push argument 0
@0
D=A
@ARG
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 22: if-goto LOOP
@SP
AM=M-1
D=M
@BasicLoop$LOOP
D;JNE
// line 23: push local 0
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
