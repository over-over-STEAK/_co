// File: FibonacciSeries.vm
// line 10: push argument 1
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
// line 11: pop pointer 1
@SP
AM=M-1
D=M
@4
M=D
// line 12: push constant 0
@0
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 13: pop that 0
@0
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
// line 14: push constant 1
@1
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 15: pop that 1
@1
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
// line 16: push argument 0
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
// line 17: push constant 2
@2
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 18: sub
@SP
AM=M-1
D=M
A=A-1
M=M-D
// line 19: pop argument 0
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
// line 21: label LOOP
(FibonacciSeries$LOOP)
// line 22: push argument 0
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
// line 23: if-goto COMPUTE_ELEMENT
@SP
AM=M-1
D=M
@FibonacciSeries$COMPUTE_ELEMENT
D;JNE
// line 24: goto END
@FibonacciSeries$END
0;JMP
// line 26: label COMPUTE_ELEMENT
(FibonacciSeries$COMPUTE_ELEMENT)
// line 28: push that 0
@0
D=A
@THAT
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 29: push that 1
@1
D=A
@THAT
A=D+M
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 30: add
@SP
AM=M-1
D=M
A=A-1
M=D+M
// line 31: pop that 2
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
// line 33: push pointer 1
@4
D=M
@SP
A=M
M=D
@SP
M=M+1
// line 34: push constant 1
@1
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 35: add
@SP
AM=M-1
D=M
A=A-1
M=D+M
// line 36: pop pointer 1
@SP
AM=M-1
D=M
@4
M=D
// line 38: push argument 0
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
// line 39: push constant 1
@1
D=A
@SP
A=M
M=D
@SP
M=M+1
// line 40: sub
@SP
AM=M-1
D=M
A=A-1
M=M-D
// line 41: pop argument 0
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
// line 42: goto LOOP
@FibonacciSeries$LOOP
0;JMP
// line 44: label END
(FibonacciSeries$END)
