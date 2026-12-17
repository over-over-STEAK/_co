# Square — 類別與物件

## 測試目的

採用固定鍵盤序列右移、增加尺寸、縮小與 q 退出，檢查方法呼叫、繪圖紀錄與兩個物件釋放。

## 執行

由 week12 根目錄執行：

```bash
python jack_compiler.py 11/Square
python run_tests.py
```

## 實際測試紀錄

```text
PASS Square: 3 Jack file(s), 1234 executed VM instructions
right/resize/quit; rectangles=19, freed=2; first=(-1, 0, 0, 30, 30); last=(-1, 43, 0, 44, 30)
```

原始 .jack 取自官方 Project 11，.vm 由本編譯器生成。測試使用無圖形 VM interpreter 與有限 OS 測試替身，不是官方 GUI；圖形程式僅驗證腳本化操作和繪圖呼叫。
