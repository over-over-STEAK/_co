# Seven — 算術運算

## 測試目的

檢查 1+(2*3) 的輸出為 7。

## 執行

由 week12 根目錄執行：

```bash
python jack_compiler.py 11/Seven
python run_tests.py
```

## 實際測試紀錄

```text
PASS Seven: 1 Jack file(s), 9 executed VM instructions
Output=7
```

原始 .jack 取自官方 Project 11，.vm 由本編譯器生成。測試使用無圖形 VM interpreter 與有限 OS 測試替身，不是官方 GUI；圖形程式僅驗證腳本化操作和繪圖呼叫。
