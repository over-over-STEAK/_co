# StaticTest — 靜態變數

## 測試目的

測試檔名命名的 static 符號，並驗證加減使用靜態變數的結果為 1110。

## 操作方式

由 week11 根目錄執行：

```bash
python vm_translator.py 07/MemoryAccess/StaticTest --no-bootstrap
python assembler.py 07/MemoryAccess/StaticTest/StaticTest.asm
python run_tests.py
```

## 實際結果

由本專案 VM Translator 及第十週 Assembler 產生 67 條 16 位元機器碼，再由 Python Hack CPU 依原始 .tst 指定週期執行，比對所有輸出數字資料與 .cmp。
結果：PASS。

```text
|RAM[256]|
|   1110 |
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
