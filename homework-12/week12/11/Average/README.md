# Average — 陣列與字串

## 測試目的

以 4、10、20、30、40 進行輸入，驗證陣列資料加總及平均值 25。

## 執行

由 week12 根目錄執行：

```bash
python jack_compiler.py 11/Average
python run_tests.py
```

## 實際測試紀錄

```text
PASS Average: 1 Jack file(s), 337 executed VM instructions
How many numbers? Enter a number: Enter a number: Enter a number: Enter a number: The average is 25
```

原始 .jack 取自官方 Project 11，.vm 由本編譯器生成。測試使用無圖形 VM interpreter 與有限 OS 測試替身，不是官方 GUI；圖形程式僅驗證腳本化操作和繪圖呼叫。
