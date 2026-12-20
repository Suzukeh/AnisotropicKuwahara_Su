# しくみと制限

## アルゴリズム

Jan Eric Kyprianidis, Henry Kang, Jürgen Döllner による *"Anisotropic Kuwahara Filtering with Polynomial Weighting Functions"* (GPU Pro, 2010) に基づいています。

### パス構成（4 パス）

1. **`ps_tensor_Su`（構造テンソル算出）**
   - プリマルチプライドアルファをストレート RGB に戻し、回転対称性の高い Scharr $3 \times 3$ フィルタで RGB 勾配 $\partial_x \mathbf{c}, \partial_y \mathbf{c}$ を計算します。
   - カラー構造テンソル（Di Zenzo テンソル）$E = |\partial_x \mathbf{c}|^2$, $F = \partial_x \mathbf{c} \cdot \partial_y \mathbf{c}$, $G = |\partial_y \mathbf{c}|^2$ を算出します。
   - 負値クランプの影響を避けるため、常に非負となる $F_{\mathrm{pos}} = F + \frac{E+G}{2} \ge 0$ の形式でキャッシュバッファへ格納します。
2. **`ps_st_blur_h_Su`（水平ガウスぼかし）**
   - 構造テンソルを水平方向に平滑化します。
3. **`ps_st_blur_v_Su`（垂直ガウスぼかし＋固有解析）**
   - 垂直方向に平滑化した後、ガウスぼかしの線形性から $F = F_{\mathrm{pos}} - \frac{E+G}{2}$ を誤差なく復元します。
   - 固有値 $\lambda_1, \lambda_2$ と最小固有値に対応する固有ベクトル（エッジの接線方向）から接線角度 $\phi$ と異方性 $A = \frac{\lambda_1 - \lambda_2}{\lambda_1 + \lambda_2 + \epsilon}$ を算出し、`[0, 1]` 範囲にエンコードします。
4. **`ps_kuwahara_Su`（8 セクター多項式異方性クワハラ本体）**
   - 角度 $\phi$ と異方性 $A$ から楕円の長軸・短軸を決め、回転楕円を包含するバウンディングボックス内をサンプリングします。
   - 単位円空間で 8 セクターの多項式重みとガウス減衰を計算し、各セクターの RGB 平均と 3 チャンネル分散和 $s^2$ を求めます。
   - 各セクターを $w_k = \frac{1}{1 + (1000 s_k^2)^{q/2}}$ でソフト加重平均して最終色を出力します。

## キャッシュバッファと他スクリプトとの共存

- 内部で `cache:AKuwahara_Su_st0` / `cache:AKuwahara_Su_st1` を使用します。
- `obj.draw()` による直接描画は行わず、`"object"` バッファへ出力するため、後続のフィルタ効果と正常に併用できます。

## 制限・注意点

- 2D 楕円カーネルを走査するため、高解像度（1920x1080 以上）で **半径** を大きく（例: 16 以上）し、**異方性** を 100% に近づけると GPU 負荷が高くなります。プレビューが重い場合は「品質」グループの **ステップ間隔** を `1.5` 〜 `2` に上げてください。
- 楕円バウンディングボックスの走査範囲は GPU ハング防止のため片側 48 ステップまでに制限しています。
