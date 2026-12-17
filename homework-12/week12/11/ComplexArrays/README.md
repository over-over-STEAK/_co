# ComplexArrays — 巢狀陣列

## 測試目的

執行原始教材五組複合陣列操作，預期結果 5、40、0、77、110。

## 執行

由 week12 根目錄執行：

```bash
python jack_compiler.py 11/ComplexArrays
python run_tests.py
```

## 實際測試紀錄

```text
PASS ComplexArrays: 1 Jack file(s), 884 executed VM instructions
Test 1: expected result: 5; actual result: 5
Test 2: expected result: 40; actual result: 40
Test 3: expected result: 0; actual result: 0
Test 4: expected result: 77; actual result: 77
Test 5: expected result: 110; actual result: 110
```

原始 .jack 取自官方 Project 11，.vm 由本編譯器生成。測試使用無圖形 VM interpreter 與有限 OS 測試替身，不是官方 GUI；圖形程式僅驗證腳本化操作和繪圖呼叫。
