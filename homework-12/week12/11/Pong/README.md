# Pong — 多類別應用程式

## 測試目的

以左鍵、右鍵及 ESC 的固定序列執行，驗證物件與方法呼叫、繪圖紀錄、Score: 0 及 Game Over、三個物件釋放。

## 執行

由 week12 根目錄執行：

```bash
python jack_compiler.py 11/Pong
python run_tests.py
```

## 實際測試紀錄

```text
PASS Pong: 4 Jack file(s), 1522 executed VM instructions
Score: 0Game Over; rectangles=23, freed=3, directions=2
```

原始 .jack 取自官方 Project 11，.vm 由本編譯器生成。測試使用無圖形 VM interpreter 與有限 OS 測試替身，不是官方 GUI；圖形程式僅驗證腳本化操作和繪圖呼叫。
