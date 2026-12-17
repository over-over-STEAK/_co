# BasicTest — 記憶體存取

## 測試目的

測試 local、argument、this、that、temp 等區段，驗證堆疊運算及各記憶體地址的寫回結果。

## 操作方式

由 week11 根目錄執行：

```bash
python vm_translator.py 07/MemoryAccess/BasicTest --no-bootstrap
python assembler.py 07/MemoryAccess/BasicTest/BasicTest.asm
python run_tests.py
```

## 實際結果

由本專案 VM Translator 及第十週 Assembler 產生 208 條 16 位元機器碼，再由 Python Hack CPU 依原始 .tst 指定週期執行，比對所有輸出數字資料與 .cmp。
結果：PASS。

```text
|RAM[256]|RAM[300]|RAM[401]|RAM[402]|RAM[3006|RAM[3012|RAM[3015|RAM[11] |
|    472 |     10 |     21 |     22 |     36 |     42 |     45 |    510 |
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
