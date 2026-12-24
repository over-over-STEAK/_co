# 第14週：Nand2Tetris 課程總結 — 從 Compiler 到 Gate

課程：計算機結構  
學校：國立金門大學資訊工程學系  
學生：林家煒  
學號：111210564  
作業紀錄：[我的計算機結構 GitHub](https://github.com/over-over-STEAK/_co)

## 一、我從這門課學到什麼？

在修習這門課以前，我比較常接觸高階程式語言。平常使用變數、迴圈、條件判斷以及函式，就可以讓電腦完成指定的工作，但是對程式背後的執行過程並沒有完整的認識。

透過 Nand2Tetris，我開始理解一台電腦並不是憑空就能執行程式，而是由許多不同層級的元件與軟體共同組成。從第一階段建立邏輯閘，到後面完成 ALU、暫存器、記憶體及 CPU 的設計，再接觸組譯器、虛擬機、Jack 編譯器與作業系統，每一個階段都讓我更了解前一個階段的用途。

回顧整學期的作業，我最重要的收穫不是單獨記住某一種指令，而是知道高階程式如何逐步轉換成電腦可以執行的指令，以及這些指令如何透過電路完成運算。

## 二、整條流程：從 Compiler 到 Gate

老師要求的五個層級，正好可以串聯本學期的硬體及軟體作業。我以下從高階軟體往底層硬體回顧自己的學習內容。

### 1. OS + Compiler：高階語言與作業系統

第12週的作業是 Jack 語言編譯器。在這個專案中，我了解到編譯器除了轉換語言之外，也必須分析語法結構、管理變數及產生程式碼。Jack 編譯器可以將原始程式中的運算式、條件判斷、迴圈及函式轉成 VM 指令。

我的 Python 編譯器專案包含 tokenizer.py、symbol_table.py、compilation_engine.py 與 vm_writer.py 等模組。這些檔案分別處理詞法分析、符號表、語法分析和 VM 程式碼生成。

例如 Jack 程式中的乘法運算會由編譯器轉換成 Math.multiply 的函式呼叫，而不是要求 Hack CPU 直接執行不存在的乘法指令。

第13週則閱讀了 Nand2Tetris 的作業系統。我了解到 Jack OS 具有八個主要類別：Array、Keyboard、Math、Memory、Output、Screen、String 及 Sys。這些服務分別負責記憶體管理、數學運算、輸入輸出與系統初始化等工作。

Jack OS 提供的功能比較接近執行期函式庫，並不是像 Windows 或 Linux 一樣的完整多工作業系統。

透過這兩週的作業，我理解了 Compiler 與 OS 的差別：編譯器負責翻譯程式，OS 則提供程式在執行時所需要的共用服務。兩者合作，讓高階語言不需要直接負責所有硬體操作。

我的作業：

- [第12週：Jack Compiler 專案](https://github.com/over-over-STEAK/_co/tree/main/homework-12/week12)
- [第13週：Jack OS 閱讀報告](https://github.com/over-over-STEAK/_co/tree/main/homework-13)

### 2. VM：Virtual Machine（虛擬機）

虛擬機是 Jack 編譯器與 Hack 硬體之間的中間層。從第11週的作業中，我學到 VM 使用堆疊來保存運算資料，並提供不同的記憶體區段及函式呼叫機制。

以加法為例，先將兩個數值推入堆疊，接著執行 add，再把結果放回堆疊。使用 push、pop 指令，就可以對堆疊與記憶體中的資料進行存取。

函式呼叫比單純的加法複雜許多。當程式進入另一個函式時，必須保存原本的執行環境，設定參數與區域變數的位置，在函式返回後再恢復原本的狀態。

VM Translator 負責把這些 VM 指令翻譯成 Hack 組合語言。它和 VM Emulator 不同，後者是用來模擬 VM 程式執行的工具。

我的作業包含 Project 7 的 StackArithmetic、MemoryAccess，以及 Project 8 的 ProgramFlow、FunctionCalls。GitHub 中保存了 SimpleAdd、BasicLoop、FibonacciSeries、NestedCall 等測試的結果。

其中 SimpleAdd 測試將 7 與 8 相加，最後得到 15，堆疊指標 SP 為 257。NestedCall 則用來檢查巢狀函式呼叫與堆疊框架恢復。這些內容讓我更理解 VM 並不是單純的指令翻譯，而是需要維持程式執行時的狀態。

我的作業：

- [Project 7：Stack 與 Memory Access](https://github.com/over-over-STEAK/_co/tree/main/07)
- [Project 8：Program Flow 與 Function Calls](https://github.com/over-over-STEAK/_co/tree/main/08)

### 3. Machine：Real CPU + Memory + Disk + I/O

VM 轉換成組合語言後，仍然需要 Assembler 將指令編碼成 Hack 電腦能直接執行的二進位機器碼。

第5週的機器語言作業中，我接觸了 Mult.asm 和 Fill.asm。Mult 利用簡單的運算指令進行乘法；Fill 則利用鍵盤與顯示記憶體來控制畫面。這些作品使我認識到，沒有高階語言提供的方便函式時，仍可使用機器指令組合出所需要的功能。

第6週，我繪製了 HackCPU 的電路圖，藉由手繪方式辨認 CPU 內部各個元件的功能及資料傳遞方式。第7週的 CPU.hdl、Computer.hdl 和 Memory.hdl 進一步將這些概念轉換成可供模擬的硬體描述。

CPU 執行程式時，會依照 PC 指定的位址讀取指令，辨認指令的操作內容，利用暫存器與 ALU 完成計算，再把結果寫入適當位置。若有符合條件的跳躍指令，則更新下一個指令位址。

記憶體在 Hack 電腦中分為 ROM 與 RAM 等部分，ROM 儲存待執行指令，RAM 提供執行期間需要的資料空間。

真實電腦通常還有 Disk，例如 SSD 或硬碟，用來長期保存檔案與程式。不過本課程標準 Hack 平台沒有實作磁碟硬體或檔案系統，因此不能將它視為本次已完成的元件。

輸入輸出方面，Hack 螢幕利用記憶體位址對應像素，鍵盤則利用特定位址保存按鍵狀態。Fill.asm 是我學習這種記憶體映射輸入輸出方式時的例子。

第10週，我再利用 Python 實作 Assembler。其中的符號表用於處理標籤與變數，指令編碼則負責將 A 指令、C 指令翻譯成機器碼。

我的作業：

- [第5週：Mult.asm 與 Fill.asm](https://github.com/over-over-STEAK/_co/tree/main/homework-5)
- [第7週：CPU、Memory、Computer HDL](https://github.com/over-over-STEAK/_co/tree/main/homework-7)
- [第10週：Python Assembler](https://github.com/over-over-STEAK/_co/tree/main/homework-10/week10)

### 4. Register + Memory + ALU：硬體元件

回到 CPU 的內部，就可以看到暫存器、ALU 及控制電路如何組成資料路徑。

在前面的 HDL 作業中，我接觸到 Bit、Register、RAM8、RAM64、RAM512、RAM4K、RAM16K 與 PC 等元件。這些元件使我理解，一個大型記憶體可以透過許多較小的記憶體模組組合，再使用位址和控制訊號選擇指定的資料。

Register 能保存數值，ALU 負責進行運算，而控制電路則依照機器指令決定目前應讀取哪一組資料、執行何種計算，以及是否寫回結果。

例如 Hack CPU 的 A 暫存器與 D 暫存器可以提供運算資料，ALU 則會依控制位元進行計算。如果指令需要將結果存入 RAM，CPU 就會啟用 writeM 訊號。

#### 第六週：HackCPU 的電路圖

![第六週本人手繪 HackCPU 電路圖](images/HackCPU-week6.webp)

這張圖是我第六週繪製的 HackCPU 電路圖。圖中包含 instruction、A Register、D Register、Mux、ALU、Program Counter 以及記憶體輸入輸出等部分。

透過這張圖，我可以將指令的位元和 CPU 的實際硬體操作連結起來。以圖中的兩個 Mux 為例：

- A 暫存器前方的 Mux 用來選擇 instruction 或 ALU output 作為輸入。A 指令由 instruction 的低 15 位提供數值；C 指令則可以選擇將 ALU 結果寫回。
- ALU 前方的另一個 Mux 用來選擇 A 暫存器輸出的資料或 inM（記憶體的資料），實際選擇由 instruction[12] 決定。
- D 暫存器提供 ALU 的另一個運算元，並在指令允許時保存 ALU 結果。
- ALU 的運算控制位元為 instruction[11..6]，依設定決定運算與邏輯功能。
- outM 是 CPU 提供給記憶體的輸出資料，addressM 指定記憶體位址，writeM 則控制是否寫入。
- PC 保存下一個指令的位置，依據 reset、跳躍條件及時脈更新。

手繪圖主要在協助我掌握資料路徑，完整的 A/C 指令解碼、暫存器載入與跳躍判斷細節則可以搭配下一週的 [CPU.hdl](https://github.com/over-over-STEAK/_co/blob/main/homework-7/CPU.hdl) 對照。

這個作業對我而言是連接硬體與軟體的重要階段，因為原本只知道指令的名稱，畫完電路後才更容易理解指令的不同位元會控制哪些硬體元件。

其他相關作業：

- [半加器、全加器、Add16 與 ALU](https://github.com/over-over-STEAK/_co/tree/main/1/2)
- [Bit、Register、RAM 與 PC](https://github.com/over-over-STEAK/_co/tree/main/3)

### 5. Gates：邏輯閘

課程最初的作業是使用 HDL 描述硬體，從 NAND 閘開始建立 NOT、AND、OR、XOR、Mux 與 DMux 等元件。我了解到 NAND 具有邏輯完備性，可以利用它組成各種布林函數。

前面的加法器作業則把邏輯閘組合成半加器及全加器，接著將多個加法元件組合成多位元加法器及 ALU。如此一來，CPU 才能處理較複雜的算術與邏輯操作。

單純的組合邏輯只取決於目前的輸入，若要讓電路記住之前的資料，還需要具有狀態的循序電路。使用課程提供的 DFF 及時脈控制，可以逐步建立 Bit、Register 與 RAM。

這段學習讓我了解數位電路的基本概念。HDL 不是像 Python 一行接著一行執行的軟體程式，而是用來描述硬體元件之間的連接關係及訊號傳遞方式。

我的作業：

- [基本邏輯閘與硬體測試檔案](https://github.com/over-over-STEAK/_co/tree/main/1)
- [第一週作業測試截圖](https://github.com/over-over-STEAK/_co/tree/main/homework-1%E5%9C%96%E7%89%87)

## 三、整學期的實作成果與測試紀錄

回顧自己的 GitHub 作業，可以看到本學期從早期的硬體描述與機器語言逐漸進入軟體工具鏈的實作。

- 基本硬體：完成的作業資料包含邏輯閘、加法器、ALU、暫存器、RAM 與 PC 的 HDL 檔案及相關測試。
- 第6週：手繪 HackCPU 電路圖，理解暫存器、ALU、Mux、PC 及訊號控制。
- 第7週：GitHub 中有 CPU、Memory、Computer 的 HDL 與測試檔案。
- 第8週：整理 IC 設計與 EDA 筆記，學習硬體描述、邏輯合成、佈局與繞線的關係。
- 第10週：Python Assembler 的測試紀錄顯示 12 項單元測試通過。
- 第11週：Project 7 與 Project 8 的 11 個測試目錄均有 README 標示 PASS，使用 Python Hack CPU 模擬器比對測試結果。
- 第12週：Jack Compiler 的紀錄顯示 20 項單元測試通過，另有 6 組專案測試通過，涵蓋 11 個 Jack 檔案。
- 第13週：完成 Jack OS 的閱讀及運作原理整理，屬於閱讀分析作業。

第12週的測試使用無圖形介面的 VM interpreter 與有限的 OS shim，因此 Pong、Square 等專案的圖形呼叫是記錄而非實際畫面呈現。我不把這些測試描述成已在官方 GUI 模擬器完整執行遊戲。

上述測試結果以自己 GitHub 已保存的文件為依據，本次課程總結沒有重新執行全部測試。

成果紀錄：

- [Assembler 的 12 項測試](https://github.com/over-over-STEAK/_co/blob/main/homework-10/week10/TEST_RESULTS.txt)
- [VM SimpleAdd 測試](https://github.com/over-over-STEAK/_co/blob/main/07/StackArithmetic/SimpleAdd/README.md)
- [VM NestedCall 測試](https://github.com/over-over-STEAK/_co/blob/main/08/FunctionCalls/NestedCall/README.md)
- [Jack Compiler 的 20 項單元測試](https://github.com/over-over-STEAK/_co/blob/main/homework-12/week12/11-1/UNIT_TEST_RESULTS.txt)
- [Jack Compiler 的 6 組專案測試](https://github.com/over-over-STEAK/_co/blob/main/homework-12/week12/11-1/TEST_RESULTS.txt)
- [第8週 IC 設計與 EDA 筆記](https://github.com/over-over-STEAK/_co/blob/main/homework-8/IC_EDA_note.md)

## 四、把整個系統串聯起來

如果要使用 Jack 程式來計算並顯示 7 加 8 的結果，高階程式會先經由編譯器轉換成 VM 的推入堆疊、相加及呼叫輸出函式等操作。

VM Translator 再將這些操作翻譯成 Hack 組合語言，Assembler 產生二進位機器碼。CPU 讀取並執行機器指令，讓資料在記憶體、暫存器以及 ALU 之間傳遞。

ALU 裡面的加法器則利用基本邏輯閘完成二進位運算。當結果 15 被寫回堆疊後，OS 的文字輸出服務可將它轉換為字型資料，寫入對應的顯示記憶體，使螢幕呈現數字。

這個例子讓我把第11週的 SimpleAdd 測試與第6週的 CPU 電路圖聯繫在一起：一個原本看起來簡單的加法，實際上同時涉及軟體翻譯、資料存取、硬體控制及邏輯運算。

## 五、課程帶給我的三項收穫

### 抽象化

在撰寫高階程式時，我不必每次計算都從 NAND 開始設計電路；使用 ALU 時，也不必重新實作每一個加法器。只要理解每個元件提供的功能，就可以在合適的層級上完成設計。

### 模組化

從 HDL 晶片到 Python 編譯器，都需要將複雜問題拆成獨立的小部分。例如編譯器可以分成詞法分析、符號表及程式碼生成，不需要把所有邏輯寫進同一個檔案。

### 驗證與除錯

電路或程式產生結果，不一定代表它是正確的。我從作業中的 .tst、.cmp、.out 以及 Python 測試紀錄了解到，應該根據預期結果檢查每個模組，發現問題時再逐步縮小範圍。

## 六、未來的應用與個人心得

這門課讓我更加理解計算機結構並不是一門只有硬體電路的課程，它實際上也與程式語言、編譯器、作業系統及軟體工程有密切的關係。

我的第8週 IC 與 EDA 筆記也讓我進一步接觸到硬體設計和晶片實現的概念。未來如果接觸嵌入式系統、飛控設備、硬體描述語言或數位 IC 設計，我可以利用本課程的基礎，從處理器、記憶體、輸入輸出及程式執行方式來分析整個系統。

對我而言，這學期最有意義的地方，是能夠把前面看起來分散的作業連接起來。從早期邏輯閘與暫存器作業，到第6週手繪 CPU，再到後面使用 Python 開發組譯器及 Jack 編譯器，每一次作業其實都在解決同一台電腦不同層級的問題。

課程結束後，我對電腦的了解不再只停留在程式如何撰寫，而是更清楚程式為什麼能夠執行，以及每一層如何共同完成運算。這是我從 Nand2Tetris 課程中獲得的重要成果。

## 七、AI 使用說明

使用 ChatGPT 協助整理自己的 GitHub 作業、查閱既有的測試紀錄、分析第6週 HackCPU 電路圖，以及將各週內容依老師要求的五個層級串聯成總結草稿。本篇參考其他學習心得的敘事安排，實作內容與數據則以自己的作業為準，不沿用他人的專案成果。

## 八、參考資料

- [我的計算機結構作業 GitHub](https://github.com/over-over-STEAK/_co)
- [老師的課程教材與範例](https://github.com/ccc115a/co/tree/main/nand2tetris)
- [Nand2Tetris 官方網站](https://www.nand2tetris.org/)
- 第六週 HackCPU 手繪電路圖（本人作業）
