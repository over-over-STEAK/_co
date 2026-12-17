# Week 10 — Nand2Tetris Hack Assembler

**第十週：請寫出 nand2tetris 的組譯器（Issue #15）**

## 1. 專案介紹

本專案以 Python 實作 Nand2Tetris 的 Hack Assembler，將人類可讀的 Hack 組合語言（.asm）轉換為 Hack CPU 能讀取的 16 位元機器碼（.hack）。此作業對應官方 Project 06。

在先前的硬體設計中，CPU 能執行 A-instruction 與 C-instruction，但無法直接讀取文字指令。組譯器負責完成文字至機器碼的轉換。

## 2. 檔案結構

| 檔案 | 用途 |
|---|---|
| assembler.py | 兩遍式組譯器主程式 |
| Add.asm | 基本加法範例 |
| Add.hack | 實際執行組譯器產生的機器碼 |
| examples/SumLoop.asm | 變數、標籤及跳躍指令範例 |
| examples/SumLoop.hack | 迴圈範例組譯輸出 |
| test_assembler.py | Python unittest 自動化測試 |
| TEST_RESULTS.txt | 實際測試結果 |
| README.md | 專案說明 |

## 3. 使用方法

需要 Python 3.8 以上，不必安裝任何第三方套件。解壓縮後，使用 VS Code 開啟 week10 資料夾，在該資料夾開啟終端機。

```bash
python assembler.py Add.asm
python assembler.py examples/SumLoop.asm
python -m unittest -v
```

若系統指令為 python3 或 Windows 的 py，可以取代 python。

指定輸出路徑的方式：

```bash
python assembler.py Add.asm -o result.hack
```

未指定時，輸出位於輸入檔案同一資料夾，副檔名自動改為 .hack。

## 4. Hack 指令編碼

### 4.1 A-instruction

以 @ 開頭，最高位元為 0，接著是 15 位元的無號數值或符號地址。範圍為 0～32767。

例如 @2 轉換為 0000000000000010。執行時，A 暫存器取得數值 2。

### 4.2 C-instruction

語法為 dest=comp;jump，dest、jump 可以省略。

```text
111 | a c1 c2 c3 c4 c5 c6 | d1 d2 d3 | j1 j2 j3
 3  |         7          |    3     |    3
```

- comp：ALU 計算方式，例如 D+A、D-M。
- dest：儲存結果至 A、D、M（M 代表 RAM[A]）；可以同時指定多個目的地。
- jump：跳躍條件，例如 JGT 表示結果大於零才跳躍。
- a 位元：決定計算欄位中使用 A 或 M。

例如 D=D+A：

```text
111 | 0000010 | 010 | 000
=> 1110000010010000
```

### 4.3 Label 與符號

(LOOP) 只宣告標籤，不產生機器碼；@LOOP 會讀取標籤對應的 ROM 位址。若 @variable 不是預先定義符號也不是標籤，分配 RAM 位址，從 16 開始。

預先定義符號包括 R0～R15、SP、LCL、ARG、THIS、THAT、SCREEN、KBD。

## 5. 兩遍式組譯流程（Two-pass Assembly）

```mermaid
flowchart TD
    A[讀取 ASM 原始碼] --> B[移除註解與空白]
    B --> C[第一遍 建立標籤符號表]
    C --> D[第二遍 解析每條指令]
    D --> E{指令類型}
    E -->|A-instruction| F[解析數值或符號]
    E -->|C-instruction| G[查找 comp dest jump 編碼]
    F --> H[產生 16 位元機器碼]
    G --> H
    H --> I[輸出 HACK 檔]
```

第一遍：用 ROM 計數器記錄每個標籤所在的位置，遇到標籤不增加計數器。這樣即使程式先使用 @END，之後才宣告 (END)，也能正確解析。

第二遍：處理 A、C 指令；遇到新的變數，就分配下一個 RAM 位址。每一條有效指令輸出一行二進位機器碼。

各函式分工：

- predefined_symbols()：初始化預先定義的符號。
- parse()：清除註解、空白並保留行號。
- first_pass()：建立標籤表，得到實際執行指令。
- encode_c()：使用編碼表轉換 C-instruction。
- assemble()：進行完整組譯並回傳二進位指令清單。
- main()：處理命令列參數、讀寫檔案及錯誤訊息。

## 6. Add.asm 執行範例

```asm
@2
D=A
@3
D=D+A
@0
M=D
```

| 組語 | 機器碼 | 意義 |
|---|---|---|
| @2 | 0000000000000010 | A=2 |
| D=A | 1110110000010000 | D=2 |
| @3 | 0000000000000011 | A=3 |
| D=D+A | 1110000010010000 | D=5 |
| @0 | 0000000000000000 | A=0 |
| M=D | 1110001100001000 | RAM[0]=5 |

Add.asm 共六條指令。若載入 Hack CPU 並執行這六條，預期 RAM[0] 為 5。

## 7. 延伸範例：SumLoop

examples/SumLoop.asm 以迴圈計算 1+2+3+4+5，預期結果為 15 並存入 R0。

- sum 分配 RAM[16]；i 分配 RAM[17]。
- LOOP 的 ROM 位址為 4，END 為 18，HALT 為 22。
- D;JGT：當 i - 5 > 0 時跳至 END。
- 0;JMP：無條件跳回 LOOP；最後進入 HALT 無限迴圈。
- 三個標籤不占 ROM 指令空間，因此輸出 24 條指令。

## 8. 自動化測試

執行 python -m unittest -v。測試項目涵蓋：

- 官方常見 Add 加法範例的六行機器碼。
- A 指令邊界值與所有預先定義符號。
- 變數自動分配、前向和後向標籤解析。
- 全部 28 種 comp、8 種 dest、8 種 jump 編碼。
- 註解、空白、無效指令與符號表重置。
- 迴圈範例的指令數量、標籤位址及 16 位元格式。

實際執行結果：12 個測試皆通過。詳細輸出請見 TEST_RESULTS.txt。

此測試驗證組譯結果，尚未使用官方 CPU Emulator 或官方完整 Project 06 測試集合比對。

## 9. 原理與學習重點

組譯器與一般文字替換不同，必須區分 ROM 中的程式標籤與 RAM 中的變數。兩遍掃描讓未宣告在前面的標籤也能在組譯時取得正確位址。C 指令則使用固定編碼表，對應到 CPU 的 ALU、暫存器寫入及跳躍控制訊號。

由此可以理解軟體與硬體之間的關係：程式設計者輸入組語，組譯器依據 ISA 產生機器碼，CPU 再根據二進位欄位控制運算及記憶體。

時間複雜度：兩遍順序掃描，若以 n 表示輸入總字元數，平均時間為 O(n)（字典平均操作效率）；程式保存指令、符號與輸出，因此空間需求 O(n)。

## 10. 參考資料

- Nand2Tetris Project 06: https://www.nand2tetris.org/project06
- Nand2Tetris Project 04: https://www.nand2tetris.org/project04

