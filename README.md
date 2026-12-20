# 油絵_Su (AnisotropicKuwahara_Su)

**Polynomial Anisotropic Kuwahara フィルター**（多項式重み付き異方性クワハラ）を実装した AviUtl2 向けフィルタ効果スクリプトです。

物体の輪郭や流れを構造テンソルで検出し、サンプリング領域を輪郭に沿った楕円へ回転・伸縮させながら 8 セクターの多項式重み付きソフト平均を行うことで、矩形ブロック感や動画でのちらつきを抑えた油絵・絵画調の表現を作ります。

<img src="https://raw.githubusercontent.com/Suzukeh/AnisotropicKuwahara_Su/refs/heads/main/docs/before-after.png" width="720" alt="適用前と適用後">

> 作例は AviUtl2 (v2.1.23) の実出力です（左: 適用前 / 右: 既定値適用後。テスト素材には Wikimedia Commons の CC0 実写写真を使用）。

## AI利用について

スクリプトの一部はAIによって作成されています。問題や改善については私の責任感に従い誠実な対応をするつもりですが、私の能力を超えて対応不能なケースが生じうることをご理解ください。

## 特長

- **輪郭に沿った異方性筆致** — Scharr 微分によるカラー構造テンソルから局所方向と異方性を求め、楕円カーネルを輪郭に沿って回転・伸縮させます
- **ブロック感・ちらつきの抑制** — Kyprianidis et al. (2010) の 8 セクター多項式重み付けと、分散の逆数によるソフト加重平均により、古典的 Kuwahara で起きやすい矩形アーティファクトや動画でのちらつきを抑えます
- **同輝度・異色相境界の保持** — 輝度だけでなく RGB 3 チャンネルの分散和で判定するため、明るさが同じで色相だけが異なる境界でも色が濁りにくくなっています
- **透過オブジェクト対応** — アルファ値を重みに反映し、透明領域由来の縁の黒ずみを防ぎます
- **フィルタオブジェクト対応** — 単体オブジェクトだけでなく、シーン全体への一括適用にも対応します

## 動作環境

- AviUtl2 2.1.x（Windows 10 / 11 64bit、v2.1.23 にて実機動作確認済み）
- 追加のランタイムや外部ツールは不要

## インストール

1. [Releases](https://github.com/Suzukeh/AnisotropicKuwahara_Su/releases) から最新の配布 zip（例: `AnisotropicKuwahara_Su-v1.0.0.zip`）をダウンロードします。
2. zip 内の `Script/油絵_Su.anm2` を、AviUtl2 の `data/Script/` 以下（例: `data/Script/Suzuke/`）に配置します。
3. AviUtl2 を起動し、フィルタ効果の「加工」から `油絵_Su` を追加します。

詳しくは [インストール](https://github.com/Suzukeh/AnisotropicKuwahara_Su/blob/main/docs/install.md) を参照してください。

## 使い方

動画・画像オブジェクトにフィルタ効果として追加するか、レイヤーにフィルタオブジェクトとして配置します。

- 筆致の大きさは **半径**
- 輪郭に沿う流れの強さは **異方性**（0% で等方的な Generalized Kuwahara）
- 境界のくっきり具合は **シャープさ**

で調整できます。全パラメータの詳細は [使い方・パラメータ](https://github.com/Suzukeh/AnisotropicKuwahara_Su/blob/main/docs/usage.md) を参照してください。

## ドキュメント

- [インストール](https://github.com/Suzukeh/AnisotropicKuwahara_Su/blob/main/docs/install.md)
- [使い方・パラメータ](https://github.com/Suzukeh/AnisotropicKuwahara_Su/blob/main/docs/usage.md)
- [しくみと制限](https://github.com/Suzukeh/AnisotropicKuwahara_Su/blob/main/docs/notes.md)

## ライセンス

MIT License（[LICENSE](https://github.com/Suzukeh/AnisotropicKuwahara_Su/blob/main/LICENSE)）
