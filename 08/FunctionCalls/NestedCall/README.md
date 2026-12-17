# NestedCall — 巢狀函式呼叫

## 測試目的

測試 Sys.init 呼叫其他函式，並驗證框架恢復與 RAM[5]、RAM[6] 的結果。此測試腳本先建立初始框架，不能重複開啟 bootstrap。

## 操作方式

由 week11 根目錄執行：

```bash
python vm_translator.py 08/FunctionCalls/NestedCall --no-bootstrap
python assembler.py 08/FunctionCalls/NestedCall/NestedCall.asm
python run_tests.py
```

## 實際結果

由本專案 VM Translator 及第十週 Assembler 產生 447 條 16 位元機器碼，再由 Python Hack CPU 依原始 .tst 指定週期執行，比對所有輸出數字資料與 .cmp。
結果：PASS。

```text
| RAM[0] | RAM[1] | RAM[2] | RAM[3] | RAM[4] | RAM[5] | RAM[6] |
|    261 |    261 |    256 |   4000 |   5000 |    135 |    246 |
```

## 檔案

- .vm：原始 VM 程式（教材測試，來源見根目錄 SOURCES.md）。
- .asm：VM 翻譯後的組合語言。
- .hack：組譯後的機器碼。
- .tst：原始 CPU Emulator 測試腳本。
- *VME.tst：原始 VM Emulator 測試腳本。
- .cmp：教材預期結果。
- .out：本專案實際機器碼執行結果。

本次使用 Python 模擬器，不宣稱已通過官方 Java 模擬器。
