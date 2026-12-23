# 第13週：Nand2Tetris Jack OS 閱讀與設計原理（#20）

## 一、作業目的

本次作業主要閱讀 Nand2Tetris 第 12 章的 Jack Operating System，了解作業系統如何在 Hack 電腦上提供基本的系統服務，以及如何透過軟體實現硬體沒有直接提供的功能。

前面幾週已經接觸過 Hack 硬體、組譯器、虛擬機（VM Translator）以及 Jack 編譯器。本週的重點是最後一層軟體：作業系統。它將底層的記憶體、螢幕、鍵盤及基本運算封裝成容易呼叫的 API，讓應用程式不需要自行處理每一個硬體細節。

## 二、整體系統架構

```mermaid
flowchart TD
    A[Jack 應用程式 Main.jack] -->|呼叫 OS API| B[Jack OS 八個類別]
    A --> C[Jack Compiler]
    B --> C
    C -->|VM code| D[VM Translator]
    D -->|Hack assembly| E[Assembler]
    E -->|Hack machine code| F[Hack CPU]
    F --> G[RAM 與記憶體映射 I/O]
    G --> H[螢幕]
    G --> I[鍵盤]
```

Jack OS 本身也是用 Jack 語言撰寫的。應用程式與 OS 經過相同的編譯流程，最後由 Hack CPU 執行機器指令。在教學環境中，也可以直接在 VM Emulator 執行 VM 程式。

這裡的 OS 比較接近一組執行期函式庫（runtime library），主要目標是提供共用功能與硬體抽象，而不是像 Windows、Linux 那樣管理許多同時執行的程序。

### 2.1 作業系統的三種程式形式

同一套 Jack OS 的介面，可以由不同形式的程式提供。以官方桌面版工具包的目錄為例：

```text
nand2tetris/
├── projects/
│   └── 12/              # OS 作業骨架及各模組測試
│       ├── Memory.jack
│       ├── Math.jack
│       ├── ArrayTest/
│       └── ...
└── tools/
    ├── OS/              # 已編譯的八個 OS .vm 檔
    ├── JackCompiler.bat # Jack 編譯器
    ├── VMEmulator.bat   # VM 模擬器
    └── bin/             # 模擬器 Java 類別（包含 builtInVMCode）
```

| 程式形式 | 意義 | 如何使用 |
|---|---|---|
| `.jack` | Jack 原始碼，官方 Project 12 初始檔為待完成骨架 | 閱讀 API 或自行實作 |
| `.vm` | Jack OS 編譯後的 VM 指令 | 與應用程式一起載入模擬器，或再翻譯成 Hack 組語 |
| 模擬器內建 OS | 模擬器自身提供的 Java 版本，在桌面工具的 builtInVMCode 中 | 未提供對應 VM 函式時，可在模擬器直接呼叫 |

老師的 `ccc115a/co/nand2tetris/12` 則已放有具體的 Jack 程式內容，不等同於官方下載包中尚未完成的骨架。因此本報告主要以老師的八個 Jack 檔案為分析依據，並參考同學對官方工具包的閱讀方式。

### 2.2 從 Jack 指令看 OS 如何被呼叫

例如第 12 週的 Jack 編譯器遇到下列語句：

```jack
let result = 7 * 5;
```

會產生概念上如下的 VM 指令（假設 result 為第一個區域變數）：

```vm
push constant 7
push constant 5
call Math.multiply 2
pop local 0
```

兩個運算元被放入堆疊，`call` 保存呼叫端的執行環境並交給 Math.multiply 處理。函式返回後，結果位於堆疊頂端，再由 pop 儲存。對 Jack 應用程式而言，它只需要寫乘法符號，不需要自己實作二進位乘法。

實際 Hack 平台並沒有由硬體強制隔離的核心模式；這種 OS 呼叫更接近函式呼叫，而不是現代作業系統的特權系統呼叫。

## 三、八個作業系統模組

| 模組 | 主要功能 | 重要 API |
|---|---|---|
| [Sys.jack](https://github.com/ccc115a/co/blob/main/nand2tetris/12/Sys.jack) | 系統啟動、停止、等待、錯誤處理 | init、halt、wait、error |
| [Memory.jack](https://github.com/ccc115a/co/blob/main/nand2tetris/12/Memory.jack) | RAM 讀寫、動態記憶體管理 | peek、poke、alloc、deAlloc |
| [Array.jack](https://github.com/ccc115a/co/blob/main/nand2tetris/12/Array.jack) | 陣列建立與釋放 | new、dispose |
| [Math.jack](https://github.com/ccc115a/co/blob/main/nand2tetris/12/Math.jack) | 整數數學運算 | multiply、divide、sqrt、abs、min、max |
| [String.jack](https://github.com/ccc115a/co/blob/main/nand2tetris/12/String.jack) | 字串儲存、修改與數字轉換 | new、appendChar、charAt、intValue、setInt |
| [Screen.jack](https://github.com/ccc115a/co/blob/main/nand2tetris/12/Screen.jack) | 像素與圖形繪製 | drawPixel、drawLine、drawRectangle、drawCircle |
| [Output.jack](https://github.com/ccc115a/co/blob/main/nand2tetris/12/Output.jack) | 文字及整數顯示、游標控制 | printChar、printString、printInt、println |
| [Keyboard.jack](https://github.com/ccc115a/co/blob/main/nand2tetris/12/Keyboard.jack) | 鍵盤輸入 | keyPressed、readChar、readLine、readInt |

## 四、各模組的設計與運作原理

### 4.1 Sys：系統啟動與控制

Sys 負責整個程式的執行生命週期。Hack CPU 在重置後從 ROM[0] 開始執行，VM Translator 產生的 bootstrap code 將堆疊指標 SP 設為 256，並呼叫 Sys.init。

教材投影片 141–142 的初始化順序如下：

```text
CPU Reset → ROM[0] → SP = 256 → Sys.init
  → Memory.init → Math.init → Screen.init
  → Output.init → Keyboard.init
  → Main.main → Sys.halt
```

必須先初始化 Memory，因為 Math 建立二次方查表陣列、Output 建立字型資料時，都需要透過 Array.new 取得記憶體。

其他功能：

- halt()：使用無限迴圈停止後續程式流程，而不是關閉電源。
- wait(duration)：透過巢狀空轉迴圈產生近似延遲，時間會受執行速度影響。
- error(errorCode)：顯示錯誤碼後呼叫 halt 終止執行。

**原始碼觀察：** 老師 GitHub 的 Sys.init 先呼叫 Math.init、Output.init，之後才呼叫 Memory.init，與教材建議順序不同。若完全使用這組 Jack OS 原始碼，可能在記憶體初始化前就進行配置，因此應優先調整初始化順序並重新測試。

### 4.2 Memory：記憶體管理

Hack 使用 16-bit word。Jack 的整數範圍為 -32768 到 32767。記憶體配置如下（教材投影片 47、115）：

| 位址（十進位） | 用途 |
|---|---|
| 0 | SP：堆疊頂端指標 |
| 1 | LCL：區域變數區段的基底 |
| 2 | ARG：參數區段的基底 |
| 3 | THIS：物件資料的基底 |
| 4 | THAT：間接存取／陣列資料的基底 |
| 5–12 | VM temp 區段 |
| 13–15 | VM Translator 可使用的暫存器 |
| 16–255 | static 變數區 |
| 256–2047 | Stack（堆疊） |
| 2048–16383 | Heap（動態配置區） |
| 16384–24575 | Screen 顯示記憶體（8192 words） |
| 24576 | Keyboard 鍵盤映射暫存器 |
| 24577–32767 | 未使用的位址範圍 |

Memory.peek(address) 取得指定位置的值，Memory.poke(address, value) 寫入指定位置。程式利用 Array 指標從位址 0 開始尋址。

#### 動態配置：Best Fit（最佳適配）

GitHub 版本利用 free list（空閒區塊串列）管理 Heap。初始化時，從 2048 開始建立長度 14336 words 的空閒區塊。

```text
空閒區塊：
+----------------+-----------------+----------------+
| 區塊總長度      | 下一空閒區塊指標  | 可用空間       |
+----------------+-----------------+----------------+

已配置區塊：
+----------------+-------------------------------+
| 區塊總長度      | 呼叫者可使用的資料空間        |
+----------------+-------------------------------+
                 ↑ 回傳的 Array 指標
```

當呼叫 Memory.alloc(size) 時：

1. best_fit(size) 走訪所有空閒區塊，尋找可容納需求且最小的候選區塊。
2. do_alloc() 若有足夠剩餘空間，切割成已配置區與新的空閒區；否則使用整個區塊。
3. 更新空閒串列，回傳越過配置標頭之後的資料位址。
4. 呼叫者使用此位址讀寫物件或陣列。

例如初始 Heap 為空閒狀態，配置 4 words 後：

```text
2048    2049–2052         2053             ...
[長度5] [4 words 資料]    [剩餘空閒區塊 ........]
        ↑ 回傳位址 2049
```

當 Memory.deAlloc(object) 執行時，先取得資料前方的區塊長度，再按位址將該區塊放回空閒串列，並檢查前後區塊是否相鄰。如果相鄰，就將兩塊合併，減少外部碎片。搜尋與尋找插入位置的成本與空閒區塊數量成線性關係。

**設計取捨：** Best Fit 可以減少單次配置留下的空間，但仍可能留下過小的碎片，而且需要遍歷串列。此版本未使用分頁、虛擬記憶體或自動垃圾回收。原始碼的找不到區塊分支最後仍回傳 found_block+1（若為 null 即得到 1），並沒有可靠的記憶體不足錯誤處理，值得改善。另外，教材 59–61 的示意標頭排列與 GitHub 版本不完全相同；上述是依原始碼分析。

### 4.3 Array：陣列管理

Array 並沒有實作複雜的容器，而是把 Memory.alloc 和 Memory.deAlloc 包裝成較容易使用的介面。

```jack
var Array a;
let a = Array.new(3);
let a[0] = 10;
let a[1] = 20;
let a[2] = 30;
do a.dispose();
```

假設 a 的基底位址是 2049，則 a[2] 對應位址 2051。編譯器會將索引運算轉成基底位址加上偏移量，再透過 VM 的 pointer / that 區段操作記憶體。

Array 本身不儲存陣列長度，也沒有自動進行索引範圍檢查，因此不可以超過配置大小存取資料，釋放後也不應繼續使用舊指標。

### 4.4 Math：數學運算

Hack ALU 可進行加法、減法與基本位元邏輯運算，但沒有直接對應的乘法、除法與平方根機器指令，所以由 Math 提供軟體演算法。Jack 編譯器會將乘法及除法運算式轉成 Math.multiply、Math.divide 的呼叫。

#### 乘法：二進位加法與倍增

Math.init 建立 16 個 2 的次方的查表資料。Math.multiply(x,y) 檢查 y 的每個位元，如果該位元為 1，就把對應倍數的 x 加入總和，每次將 x 加倍，等效於左移一位。

例如 7 × 5，而 5 的低四位二進位是 0101：

| 位元 | 倍增後的 x | 是否累加 | sum |
|---|---:|---|---:|
| 0 | 7 | 是 | 7 |
| 1 | 14 | 否 | 7 |
| 2 | 28 | 是 | 35 |

所以答案為 35。實際版本固定檢查 16 個位元；結果以 16-bit 表示，可能溢位。

#### 除法：遞迴倍增

Math.divide(x,y) 先處理正負號，再以遞迴方式計算 x 除以兩倍的 y，逐層返回後將商乘 2，利用剩餘值判斷是否需要再加 1。

概念：20 ÷ 3 的整數商是 6，因為 3 × 6 = 18，餘數為 2。這種方法比一直重複減去 3 更有效率，通常只需與商的位元數成比例的遞迴層數。

但原始碼未妥善處理除數為 0、倍增溢位及最小負整數取絕對值等邊界問題。

以 20 ÷ 3 為例，正數且未發生溢位時，可將遞迴拆開：

| 呼叫的除數 | 回傳整數商 | 原因 |
|---:|---:|---|
| 24 | 0 | 24 已超過 20，停止遞迴 |
| 12 | 1 | 2 × 0 + 1 |
| 6 | 3 | 2 × 1 + 1 |
| 3 | 6 | 2 × 3，剩下 2 不足再除一次 |

#### 平方根：由高位到低位試探

Math.sqrt(x) 從較大的二次方開始，逐步試探候選值。只有候選值平方不超過 x 且平方為正時才接受。例：sqrt(20) 的整數結果為 4。

其他如 abs、min、max 透過條件判斷完成。GitHub 版本還提供 bit、two_to_the 和 mod 等輔助函式，並供其他模組使用。

### 4.5 String：字串操作

String 物件包括三項資料：

| 欄位 | 用途 |
|---|---|
| buffer | 用 Array 儲存字元 |
| buffer_len | 字串可容納的最大長度 |
| str_len | 目前的字元數量 |

例如 String.new(5) 建立字元容量 5 的物件，appendChar 將字元放至 buffer[str_len]，再增加 str_len；eraseLastChar 則縮短目前長度。

#### 字串轉整數

intValue() 先判斷是否有負號，然後逐字元解析數字，每次將累積結果乘 10，再加上目前數字。例：字串 "123"：

```text
0 × 10 + 1 = 1
1 × 10 + 2 = 12
12 × 10 + 3 = 123
```

遇到非數字字元就停止。setInt() 則透過除以 10 及取得餘數，遞迴處理高位再附加低位，從整數建立字串。

此版本使用固定容量的 buffer，不會自動擴充，也沒有完整的越界與數值溢位檢查。String.dispose() 釋放 buffer，但未釋放 String 物件本身，可能留下記憶體未回收的問題。

### 4.6 Screen：圖形顯示

Hack 螢幕解析度為 512 × 256 像素，每個 16-bit word 表示同一列中的 16 個黑白像素，因此每列 32 words，共 8192 words。

像素 (x,y) 所對應的 RAM 位址為：

```text
16384 + y × 32 + floor(x / 16)
```

例如 (20,2) 對應 16384 + 64 + 1 = 16449。

drawPixel() 透過遮罩（bit mask）選取該 word 中的一個位元；畫黑色時對原本的值做 OR，畫白色時做 AND 搭配反相遮罩，避免改變其他像素。

教材投影片 97 使用 word 內 x mod 16 的位元位置。老師 GitHub 版本依其硬體位元順序註解，實際使用 15 - (x & 15) ，所以應依使用的硬體或模擬器驗證左右方向是否正確。

圖形功能：

- drawLine()：水平線與垂直線分開處理。斜線透過整數誤差量決定下一個像素往水平或垂直方向移動，不需要浮點運算。
- drawRectangle()：逐列繪製水平線，填滿矩形。
- drawCircle()：根據圓方程式 x²+y²=r²，對 dy=-r 到 r 計算 dx=floor(sqrt(r²-dy²))，在每一列畫從 cx-dx 到 cx+dx 的水平線，形成實心圓。
- clearScreen()：將顯示記憶體中的 8192 words 清成 0。

教材建議半徑不超過 181，以避免 r² 超出 16-bit 正整數範圍；原始碼沒有完整檢查半徑與螢幕座標的合法性。

### 4.7 Output：文字顯示

螢幕只認得像素，而不是文字。Output 利用字型點陣（bitmap）把每個字元轉換成 8 × 11 像素的字元格。每列可放 64 個字元，共 23 列。

printChar(c) 的步驟：

1. 使用字元碼查出對應的 11 列字型資料。
2. 根據 cursor_x、cursor_y 計算該字元的起始 word。
3. 每列寫入對應 8-bit 字型資料，由於一個 word 可放兩個字元，需要使用位元遮罩保存另一個字元。
4. 將游標移到下一欄，若到達最右邊則換行。

printString(s) 逐一呼叫 printChar；printInt(i) 先建立暫時 String 物件，透過 setInt 轉成文字，再輸出並釋放。

原始碼對 cursor 的控制主要是移動位置；scroll() 只會將游標重設成左上角，並非真正把畫面內容往上捲動。另外，兩個 charMasks 在目前程式均為 255，未能正確分別保護左右兩個 byte，顯示效果應進一步測試。

### 4.8 Keyboard：鍵盤輸入

鍵盤透過記憶體映射 I/O 將目前按鍵碼放在位址 24576，沒有按鍵時值為 0（教材投影片 116）。

```text
按下鍵盤 → RAM[24576] → Keyboard.keyPressed()
                      → Keyboard.readChar()
                      → Keyboard.readLine()
                      → String.intValue()（需要整數時）
```

keyPressed() 直接取得映射值。readChar() 使用輪詢（polling），先等待按鍵，再等待放開，以避免一次按鍵被重複讀取，並透過 Output 顯示輸入字元。

readLine(message) 先顯示提示文字，再建立容量 50 的字串。若讀到換行碼 128，回傳結果；若讀到退格碼 129，刪除最後一個字元，否則加入字串。readInt(message) 則將輸入字串轉成整數。

常用特殊鍵碼：

| 鍵盤事件 | 值 |
|---|---:|
| 未按鍵 | 0 |
| Enter | 128 |
| Backspace | 129 |
| 左、上、右、下 | 130、131、132、133 |
| Esc | 140 |
| F1 至 F12 | 141 至 152 |

輪詢實作簡單，不需要中斷硬體，但等待期間仍會執行迴圈、占用 CPU。本版本的退格與換行主要影響字串內容，畫面上未必有完整的特殊按鍵顯示行為。

### 4.9 模組之間的依賴關係

```mermaid
flowchart TD
    Sys --> Memory
    Sys --> Math
    Sys --> Screen
    Sys --> Output
    Sys --> Keyboard
    Math --> Array
    Array --> Memory
    String --> Array
    String --> Math
    Output --> String
    Output --> Array
    Output --> ScreenRAM[顯示記憶體]
    Screen --> Math
    Screen --> ScreenRAM
    Keyboard --> Output
    Keyboard --> String
    Keyboard --> KBD[鍵盤映射暫存器]
```

線條代表初始化或主要功能所需的服務，並不是所有可能的呼叫路徑。Memory 是陣列、字串與其他需要配置空間的類別的重要基礎。

### 4.10 同一 API 的不同實作方式

參考同學的導讀後，發現同一 OS API 可能對應不同的底層演算法。因此要先辨認正在閱讀的版本。

| 功能 | 老師 GitHub 的 Jack 程式 | 同學 README 對參考 VM 實作的描述 |
|---|---|---|
| 記憶體配置 | Best Fit；空閒區 2-word 標頭，已配置區 1-word 標頭 | First Fit；使用 2-word 標頭 |
| 整數除法 | 遞迴將除數加倍 | 預先建立倍數表，再由大到小扣除 |
| 畫圓 | 逐掃描列計算平方根 | 中點圓演算法與對稱水平線 |
| 鍵盤行輸入容量 | 50 個字元 | 80 個字元 |
| 初始化 | 原始碼把 Memory.init 放到較後面 | Memory.init 最先執行 |

右欄來自同學公開 README 的描述，並非本次直接檢查其電腦內的 `tools/OS/*.vm`。本作業延續老師指定版本，不將兩者混為同一實作。API 相容代表對外提供相同類型的服務，並不代表內部演算法、效能或所有邊界行為完全相同。

### 4.11 演算法的時間成本

以下以老師 GitHub 的原始碼為主，b 代表整數位元數（Hack 為 16），k 為空閒區塊數量，L 為字串長度；假設固定寬度的基本加減與位元操作為常數成本。

| 功能 | 成本及原因 |
|---|---|
| Memory.alloc / deAlloc | O(k)，走訪空閒串列尋找適合區塊或插入位置 |
| Array 索引 | O(1)，基底位址加索引 |
| Math.multiply | O(b)，逐位檢查乘數 |
| Math.divide | 在正數且可正常終止時，O(b) 層遞迴；考慮每層乘法則約 O(b²) |
| Math.sqrt | O(b) 次位元嘗試；計入平方使用的乘法為 O(b²) |
| String.intValue | O(L) 次字元處理；每次包含固定寬度乘法 |
| Output.printString | O(L) 次字元輸出，每字元為固定大小點陣 |
| Screen.drawRectangle | 依填入的列數、完整 words 與邊緣像素數增加 |
| Keyboard.readChar | 視使用者何時按鍵與放開而定 |

在實際 Hack 架構中 b 固定為 16，因此數學函式有固定的位元迴圈上限（除法等仍需正確的邊界處理）。參數化分析主要用於理解演算法的擴充性。

## 五、完整運作範例

下列是自行撰寫的簡短 Jack 示範程式，用來理解 OS 模組如何合作。輸入 7 與 5，預期顯示 35。

```jack
class Main {
    function void main() {
        var int a, b, result;
        let a = Keyboard.readInt("A: ");
        let b = Keyboard.readInt("B: ");
        let result = a * b;
        do Output.println();
        do Output.printString("Result: ");
        do Output.printInt(result);
        return;
    }
}
```

```mermaid
flowchart TD
    A[Sys.init 啟動] --> B[Main.main]
    B --> C[Keyboard.readInt 讀取兩個整數]
    C --> D[String.intValue 解析輸入]
    D --> E[Math.multiply 執行乘法]
    E --> F[Output.printInt]
    F --> G[String.setInt 數字轉字串]
    G --> H[Output.printChar 查字型點陣]
    H --> I[顯示記憶體 寫入位元]
    I --> J[螢幕顯示結果]
    J --> K[Sys.halt]
```

在執行過程中，String 與 Array 都會透過 Memory 使用 Heap；顯示文字則由 Output 直接操作顯示記憶體。這個例子說明，使用者只需要簡單的 API 呼叫，實際的硬體操作與數學演算法由作業系統負責。

## 六、錯誤代碼及防止非法操作

正常使用 Jack OS 時，呼叫者應遵守函式的輸入條件。例如不能除以 0、不能使用已釋放位址、也不能對螢幕範圍之外的座標進行非法存取。

以下參考模擬器內建 Jack OS 類別共用的錯誤代碼定義。這些是供理解的參考規約，不代表老師 GitHub 的 Jack 版本全都已實作對應檢查。

| 錯誤碼 | 代表的異常 |
|---:|---|
| 1 | 等待時間為負值 |
| 2 | 陣列大小非正數 |
| 3 | 除數為零 |
| 4 | 負數開平方根 |
| 5 | 配置大小無效（依實作規約） |
| 6 | Heap 空間不足 |
| 7、8、9 | 像素、直線或矩形的座標非法 |
| 12、13 | 圓心或半徑無效 |
| 14、15、16 | 字串長度非法或字元索引越界 |
| 17、18、19 | 附加字元超過容量、刪除空字串字元或轉換整數時容量不足 |
| 20 | 游標位置超過合法範圍 |

例如呼叫 Math.divide(8,0) 時，完善的 OS 應回報相應錯誤並停止，而不是進入無窮遞迴。錯誤處理也是作業系統 API 正確性的重要部分。

## 七、測試方法

老師的 GitHub 提供八個對應的測試資料夾。可將要測試的 .jack 類別放入對應測試目錄，用 JackCompiler 編譯，再以 VM Emulator 開啟測試目錄，執行測試並比較輸出或觀察畫面。

| 測試資料夾 | 驗證重點 |
|---|---|
| ArrayTest | 陣列寫入、讀取及釋放 |
| MathTest | 乘除法、平方根與基本數學運算 |
| MemoryTest | 記憶體讀寫、配置及釋放 |
| StringTest | 字串操作與數值轉換 |
| ScreenTest | 繪製線條、矩形與圓形 |
| OutputTest | 字元、字串、數字輸出與游標 |
| KeyboardTest | 按鍵、單字元、一行文字及整數 |
| SysTest | 系統服務與等待功能 |

官方 VM Emulator 有內建的 OS 實作；測試單一自寫類別時，可利用其餘內建服務。但整合測試時應確定八個自訂 .vm 類別都已載入，以免把內建 OS 的功能誤認為自訂版本的測試成果。

### 7.1 Windows 操作示範

以下以自己的 Nand2Tetris 目錄為工作資料夾，使用相對路徑，不引用同學電腦的私人目錄。

```bat
cd /d C:\nand2tetris
tools\JackCompiler.bat projects\12\MathTest
tools\VMEmulator.bat projects\12\MathTest\MathTest.tst
```

上述測試前，要先確認已把欲測試的 Math.jack 實作放進 MathTest 資料夾。官方 Project 12 的 MemoryTest、ArrayTest、MathTest 提供自動比較用腳本與 .cmp 檔，其他模組則需要依各自測試說明觀察畫面或操作鍵盤。

### 7.2 預期驗證案例

| 模組 | 測試操作 | 預期 |
|---|---|---|
| Math | 7 × 5、20 ÷ 3、sqrt(20) | 35、6、4 |
| Memory | 配置三塊陣列，釋放相鄰區塊 | 正確取得不同位址，回收後相鄰區塊可合併 |
| Array | 建立 3 格陣列，逐一寫入 10、20、30 | 讀回相同資料 |
| String | 將 "-123abc" 轉成整數 | -123 |
| Screen | 畫出像素 (20,2) | 對應 RAM[16449] 的目標位元改變 |
| Output | 顯示整數 35 | 螢幕應呈現字元 3、5 |
| Keyboard | 按下 A 再放開 | 按住時鍵碼 65，放開後為 0 |
| Sys | Main.main 返回 | 進入 halt，不再執行後續應用程式指令 |

本次作業為閱讀與設計分析，以上是建議測試方式與預期行為，並未實際執行或通過這些測試。尤其是原始碼前述初始化、遮罩與邊界條件問題，需以測試驗證後才能視為修正完成。

## 八、與一般作業系統的差異

| 比較項目 | Jack OS | 一般 Windows / Linux |
|---|---|---|
| 設計目標 | 教學用、提供基本服務 | 支援通用電腦及各種應用 |
| 執行方式 | 單一應用程式流程 | 多程序、多執行緒 |
| 記憶體 | 實體位址與 Heap 配置 | 虛擬記憶體、分頁、程序隔離 |
| 輸入輸出 | 記憶體映射鍵盤、螢幕 | 驅動程式、各種裝置、中斷等 |
| 檔案管理 | 無完整檔案系統 | 支援持久化儲存與權限 |
| 安全性 | 未提供完整隔離保護 | 使用者權限、核心模式及資源隔離 |

## 九、學習心得與結論

透過這次閱讀，可以將前面幾週的硬體、組譯器、虛擬機與編譯器串接起來。作業系統不是只有提供視窗介面，它其實也負責建立更容易使用的抽象層。

例如，乘法看起來只是使用一個星號，但 Hack 必須透過 Math 模組執行二進位加法；文字顯示看起來只是呼叫 printString，但背後實際上需要查詢點陣字型並修改顯示記憶體；建立陣列則需要進行 Heap 配置。這讓我更容易理解高階語言與硬體之間的關係，以及為什麼作業系統的設計會影響程式的正確性與效率。

Jack OS 的規模雖小，仍能呈現記憶體管理、硬體抽象、輸入輸出、模組化與系統初始化等重要概念。

## 十、AI 使用說明

## 十、參考資料

1. [老師 GitHub：Nand2Tetris 第 12 章原始碼與測試資料夾](https://github.com/ccc115a/co/tree/main/nand2tetris/12)（八個 .jack 類別均已閱讀）
2. [Lecture 12 – Operating System（第二版教材）](https://drive.google.com/file/d/137PiYjt4CAZ3ROWiD0DJ8XMUbMM0_VHR/view)（查閱章節大綱及重點投影片；非逐頁全文閱讀）
3. [Nand2Tetris 官方 Project 12](https://www.nand2tetris.org/project12)
4. [Nand2Tetris 官方工具與軟體介紹](https://www.nand2tetris.org/software)

5. [同學第13週 Jack OS 導讀](https://github.com/s111410525-del/_co/tree/main/week13)（參考章節安排與對照閱讀方法）
6. [JackOSClass.java 錯誤碼常數（公開原始碼鏡像）](https://www.javatips.net/api/nand2tetris-emu-master/BuiltInVMCode/src/main/java/builtInVMCode/JackOSClass.java)
