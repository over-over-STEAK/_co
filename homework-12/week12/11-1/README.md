# Week 12 — Nand2Tetris Jack Compiler
## 第十二週：請寫出 nand2tetris 的 Jack 語言編譯器

本專案以 Python 完成 Jack → VM 編譯器，對應 Nand2Tetris Project 11（Compiler II: Code Generation），支援 Jack 的詞法分析、遞迴下降語法分析、類別及子程序符號表，以及 VM 程式碼產生。依作業要求使用官方 Project 11 六組原始 Jack 測試，不是自行以其他範例替代。

## 1. 專案結構

```text
week12/
├── README.md
├── SOURCES.md
├── jack_compiler.py       # 命令列編譯入口
├── tokenizer.py           # 詞法分析
├── symbol_table.py        # 類別、子程序作用域
├── compilation_engine.py  # 遞迴下降解析與 VM 產生
├── vm_writer.py           # VM 指令輸出
├── vm_test_runtime.py     # 無圖形的 VM 測試執行器及 OS 測試替身
├── run_tests.py           # Project 11 六組整合測試
├── test_compiler.py       # 20 項單元測試
├── TEST_RESULTS.txt
├── UNIT_TEST_RESULTS.txt
└── 11/
    ├── Seven/
    ├── ConvertToBin/
    ├── Square/
    ├── Average/
    ├── Pong/
    └── ComplexArrays/
```

測試資料夾包含官方原始 .jack、由本編譯器實際產生的 .vm、TEST_RESULT.txt 以及中文說明。官方來源與原始檔註記保留。測試用 VM runtime 不等同完整 Jack OS 或官方 VM Emulator。

## 2. 使用方式

需要 Python 3.8+；無須安裝額外套件。本次使用 Python 3.12 執行驗證。

在 VS Code 開啟解壓縮後 week12 資料夾，在終端機執行（Windows 也可使用 py，macOS/Linux 可使用 python3）：

```bash
python jack_compiler.py 11/Seven/Main.jack
python jack_compiler.py 11/Square
python jack_compiler.py 11/Pong
```

傳入單檔則編譯一個 Jack 檔案，傳入資料夾則編譯該層的所有 .jack，輸出各自的 .vm。多類別產生多個 VM 檔，不應合併成同一檔案，因為 static 變數得靠檔名區隔。

重新執行六組 Project 11 測試，以及額外單元測試：

```bash
python run_tests.py
python -m unittest -v
```

前者將重新編譯 11 個原始 Jack 檔、執行 VM、檢查結果並更新 TXT。後者執行 20 項自建測試。若需重新保存單元測試紀錄：

```bash
python -m unittest -v > UNIT_TEST_RESULTS.txt 2>&1
```

## 3. 與第十、十一週的關係

```mermaid
flowchart TD
    A[Jack 高階原始碼 .jack] --> B[Tokenizer]
    B --> C[Compilation Engine]
    D[Symbol Table] <--> C
    C --> E[VM Writer]
    E --> F[VM 指令 .vm]
    F --> G[第十一週 VM Translator]
    G --> H[Hack Assembly .asm]
    H --> I[第十週 Assembler]
    I --> J[Hack machine code .hack]
    F --> K[本週測試 VM interpreter + OS shim]
```

本週作業的交付重點是 Jack → VM。第十一週翻譯器及第十週組譯器可處理後續指令；要真正將完整 Jack 程式執行於 Hack CPU，還須加入相應的 Jack OS VM 實作，例如 Math、Memory、Output、Keyboard 等。本包未重複附上前兩週專案，也未宣稱已把含 OS 的六組應用程式轉成 HACK。

## 4. 編譯器架構

### 4.1 Tokenizer：詞法分析

將程式字串轉為 Token 序列。種類有 keyword、symbol、identifier、integerConstant、stringConstant。忽略 //、/* */ 註解，但不破壞字串內的註解符號；保留原始行號便於除錯。整數常數限制 0..32767。

例如 let x = 7; 解析為 keyword let、identifier x、symbol =、integerConstant 7、symbol ;。

### 4.2 Symbol Table：符號表

| Jack 變數類型 | 作用域 | VM 區段 |
|---|---|---|
| static | class | static |
| field | class | this |
| argument | subroutine | argument |
| var | subroutine | local |

每種 kind 各自從 index 0 開始。進入新子程序時，清除 argument 和 var，但保留 class 的 static、field。查找時優先使用子程序作用域，並拒絕同一作用域重複宣告；這讓子程序的同名區域變數可以遮蔽類別變數。

### 4.3 Compilation Engine：遞迴下降解析器

依 Jack 的上下文無關文法解析 class、classVarDec、subroutineDec、parameterList、varDec、statements、expression、term、expressionList。每個函式消耗符合其語法部分的 Token，並呼叫 VM Writer 產生相應指令。

Jack 表達式遵循 grammar 的 term (op term)*，同一層級由左至右處理，先後順序由括號明確決定；不可套用 Python 等語言的運算優先級規則。

例：Seven 的 1 + (2 * 3)：

```vm
push constant 1
push constant 2
push constant 3
call Math.multiply 2
add
call Output.printInt 1
pop temp 0
push constant 0
return
```

乘、除透過 Jack OS Math.multiply/Math.divide；do 會丟棄單一 VM 返回值；void return 也需推入 0，以符合 VM 呼叫協定。

### 4.4 物件與函式

constructor：利用 field 數量呼叫 Memory.alloc，將物件地址設為 pointer 0。method 在 argument 0 接收物件地址，設定 pointer 0，顯式參數自 argument 1 起。function 不需要隱含 this。

呼叫形式：

- ClassName.func(args)：類別函式或 constructor，直接呼叫。
- object.method(args)：查詢符號表取得物件型別，先推入物件地址。
- method(args)：同類別 method，推入目前 this。預掃描同類別宣告辨認 method/function/constructor。

### 4.5 陣列、字串與控制流程

- Array 讀取：先將 base + index 加總，設定 pointer 1，再 push that 0。
- Array 寫入：先保留已計算的地址於堆疊，計算右側表達式後使用 temp 0 暫存值，設定 pointer 1，pop that 0。如此才能避免右側巢狀陣列改變 THAT 導致地址遺失。
- String：呼叫 String.new，再逐字呼叫 String.appendChar。
- true 使用 -1（push constant 0 / not），false、null 使用 0。
- if/else 與 while 利用唯一標籤、goto、if-goto 實作。

## 5. Project 11 實際測試

| 測試 | 官方測試目的 | 本次檢查 | 結果 |
|---|---|---|---|
| Seven | 基本運算及 do/return | 印出 7 | PASS |
| ConvertToBin | 程序、位元運算、控制流程 | 六個 16-bit 值，RAM[8001..8016] 正確 | PASS |
| Square | 物件、constructor、method、控制流程 | 固定鍵盤序列移動、增減尺寸、退出，檢查繪圖紀錄和物件釋放 | PASS |
| Average | 陣列、字串、OS 呼叫 | 10、20、30、40 的平均 25 | PASS |
| Pong | 完整多類別應用、static、method | 固定左右控制與退出序列，檢查呼叫、繪圖紀錄、Score 及 Game Over | PASS |
| ComplexArrays | 多層陣列及複合表達式 | 5、40、0、77、110 | PASS |

六組、11 個原始 Jack 檔案全部完成編譯，六組驗證均通過。此外，20 項 unittest 全部通過，含詞法錯誤、作用域、陣列、字串、if/while、class function、method、constructor、同類別前向呼叫及遞迴。

### 測試方式及限制（重要）

本次 run_tests.py 以官方教材原始 Jack 檔案為輸入，實際執行編譯器生成的 VM。執行器模擬 VM 的 stack、frame、local/argument/static/this/that/temp/pointer 和 16 位元運算；OS 僅提供本次測試所需的 API 替身（如 Math、Memory、String、Output、Keyboard、Screen 等）。Square、Pong 不重新製作遊戲介面，僅以教材程式的 VM 產物執行腳本化鍵盤輸入和檢查呼叫紀錄，不代表完整遊戲互動、碰撞與畫面均已驗證。Screen 沒有實際繪製像素；Sys.wait 不等待真實時間。

本次未使用官方 GUI VM Emulator、官方完整 Jack OS，也未執行 Hack CPU 上的完整 OS。因此結果為「自建無圖形執行器上的 Project 11 六組測試通過」，不能冒稱官方 GUI 驗證已通過。編譯器是語法及程式碼產生器，未實作完整跨類別型別檢查、所有呼叫 arity 檢查或完整語意分析；以合法 Jack 程式為使用對象。

## 6. 使用官方工具額外驗證

下載官方 Nand2Tetris 開發工具：https://www.nand2tetris.org/software 。

1. 使用本專案 jack_compiler.py 編譯測試資料夾。
2. 開啟官方 VMEmulator，Load Program 選擇包含 .vm 的測試資料夾。
3. 依 Project 11 官方說明執行：Seven 觀察 7；ConvertToBin 初始設定 RAM[8000]，觀察後續 16 個 bit；Average 輸入數字；ComplexArrays 觀察五組預期與實際結果；Square/Pong 使用鍵盤操作。
4. 視工具版本使用內建 OS 或對應 OS VM 檔案。官方完整工具與 OS 不包含在本包中。

## 7. 學習重點

在 VM Translator 中，指令本身已經是 push、pop、call 等操作；在 Jack Compiler 中，還需要理解文法、型別名稱、作用域、運算式、語句及物件地址，才能產生等價 VM 程式。這是由低階硬體逐步提升到高階語言的過程。

參考資料與來源見 SOURCES.md。原始教材測試檔不宣稱為本專案原創。
