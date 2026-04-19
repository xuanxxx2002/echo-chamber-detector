# echo-chamber-detector

使用多種社群偵測演算法分析社交網路，識別具有高度內部隔離的「同溫層（Echo Chamber）」社群。

![image](https://github.com/xuanxxx2002/echo-chamber-detector/blob/main/echo_chamber_result.png)

## 分析內容

### 社群偵測演算法（三種比較）

| 演算法 | 說明 |
|---|---|
| Leiden | 高品質社群偵測，模組度最佳化 |
| Louvain | 快速貪婪模組度最佳化 |
| Label Propagation | 基於標籤傳播的輕量演算法 |

### 評估指標

| 指標 | 說明 | 判斷標準 |
|---|---|---|
| Modularity Q | 社群結構品質 | > 0.3 代表有明顯結構 |
| Conductance | 社群邊界強度 | 越低代表社群越封閉 |
| Isolation Ratio | 內部邊 / 總邊比例 | ≥ 0.6 判定為同溫層 |

## 輸出

| 檔案 | 內容 |
|---|---|
| `algorithm_comparison.csv` | 三種演算法的模組度與導出率比較 |
| `echo_chamber_analysis.csv` | 各社群的 Isolation Ratio 與同溫層判定 |
| `echo_chamber_result.png` | 網路圖（左）＋ 演算法比較（中）＋ Isolation 長條圖（右）|

## 快速開始

**安裝依賴**

```bash
python -m pip install networkx matplotlib pandas cdlib leidenalg
```

**執行**

```bash
python echo_chamber_detector.py
```

## 資料集

預設使用 [Zachary's Karate Club](https://en.wikipedia.org/wiki/Zachary%27s_karate_club)（34 節點、78 邊），可替換 `G = nx.karate_club_graph()` 為任何 NetworkX 圖形。
