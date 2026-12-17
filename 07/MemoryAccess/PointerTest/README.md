# PointerTest — 指標操作

## 測試目的

設定 THIS=3030、THAT=3040，檢查 pointer 與 this/that 區段是否正確映射。

## 操作方式

由 week11 根目錄執行：

```bash
python vm_translator.py 07/MemoryAccess/PointerTest --no-bootstrap
python assembler.py 07/MemoryAccess/PointerTest/PointerTest.asm
python run_tests.py
```

## 實際結果

由本專案 VM Translator 及第十週 Assembler 產生 111 條 16 位元機器碼，再由 Python Hack CPU 依原始 .tst 指定週期執行，比對所有輸出數字資料與 .cmp。
結果：PASS。

```text
|RAM[256]| RAM[3] | RAM[4] |RAM[3032|RAM[3046|
|   6084 |   3030 |   3040 |     32 |     46 |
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
