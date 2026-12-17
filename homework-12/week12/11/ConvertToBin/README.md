# ConvertToBin — 二進位轉換

## 測試目的

設定 RAM[8000] 為 0、7、12345、32767、-1、-32768，檢查 16 個 bit 從 RAM[8001] 開始以 LSB 在前排列。

## 執行

由 week12 根目錄執行：

```bash
python jack_compiler.py 11/ConvertToBin
python run_tests.py
```

## 實際測試紀錄

```text
PASS ConvertToBin: 1 Jack file(s), 6612 executed VM instructions
RAM[8001..8016] (LSB first): 0: 0000000000000000; 7: 1110000000000000; 12345: 1001110000001100; 32767: 1111111111111110; -1: 1111111111111111; -32768: 0000000000000001
```

原始 .jack 取自官方 Project 11，.vm 由本編譯器生成。測試使用無圖形 VM interpreter 與有限 OS 測試替身，不是官方 GUI；圖形程式僅驗證腳本化操作和繪圖呼叫。
