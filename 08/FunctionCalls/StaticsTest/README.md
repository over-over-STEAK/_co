# StaticsTest — 多檔靜態變數

## 測試目的

合併 Class1.vm、Class2.vm、Sys.vm，分別存取各檔案 static 變數，需啟用 bootstrap。

## 操作方式

由 week11 根目錄執行：

```bash
python vm_translator.py 08/FunctionCalls/StaticsTest --bootstrap
python assembler.py 08/FunctionCalls/StaticsTest/StaticsTest.asm
python run_tests.py
```

## 實際結果

由本專案 VM Translator 及第十週 Assembler 產生 571 條 16 位元機器碼，再由 Python Hack CPU 依原始 .tst 指定週期執行，比對所有輸出數字資料與 .cmp。
結果：PASS。

```text
| RAM[0] |RAM[261]|RAM[262]|
|    263 |     -2 |      8 |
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
