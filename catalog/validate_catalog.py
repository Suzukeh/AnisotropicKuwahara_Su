# -*- coding: utf-8 -*-
"""AviUtl2 カタログ (v0.3.3 GUI JSON入力) 用マニフェスト検証スクリプト."""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path
import xxhash

ROOT = Path(__file__).resolve().parent.parent
GUI_JSON = ROOT / "catalog" / "Suzuke.AnisotropicKuwahara_Su.gui-import.json"
SCRIPT = ROOT / "Script" / "油絵_Su.anm2"


def main() -> None:
    raw = json.loads(GUI_JSON.read_text(encoding="utf-8"))

    # 1. AviUtl2 カタログ v0.3.3 の「JSON入力」はトップレベルが配列必須
    assert isinstance(raw, list) and len(raw) == 1, "gui-import.json は要素1の配列 [ { ... } ] である必要があります"
    entry = raw[0]
    assert isinstance(entry, dict), "配列要素はオブジェクトである必要があります"

    # 2. 必須フィールド確認
    for key in [
        "id", "name", "type", "summary", "description", "author",
        "repoURL", "latest-version", "licenses", "tags", "dependencies",
        "images", "installer", "version",
    ]:
        assert key in entry, f"必須キーが不足しています: {key}"

    # 3. v0.3.3 の direct 上書きバグ回避チェック
    src = entry["installer"]["source"]
    assert "direct" in src and src["direct"] is None, "v0.3.3 GUI取込用に installer.source.direct = null が必要です"
    gh = src["github"]
    pat = re.compile(gh["pattern"])
    zip_name = f"AnisotropicKuwahara_Su-{entry['latest-version']}.zip"
    assert pat.match(zip_name), f"pattern {gh['pattern']} が {zip_name} に一致しません"

    # 4. 画像ファイル存在確認
    for img_entry in entry["images"]:
        thumb_name = Path(img_entry["thumbnail"]).name
        assert (ROOT / "catalog" / "images" / thumb_name).is_file(), f"サムネイルが見つかりません: {thumb_name}"
        for info_p in img_entry.get("infoImg", []):
            prev_name = Path(info_p).name
            assert (ROOT / "catalog" / "images" / prev_name).is_file(), f"プレビュー画像が見つかりません: {prev_name}"

    # 5. XXH3_128 ハッシュ照合（Script本体＆ビルド済みzipがあればzip内も）
    actual_hash = xxhash.xxh3_128_hexdigest(SCRIPT.read_bytes())
    latest_ver = entry["version"][-1]
    assert latest_ver["version"] == entry["latest-version"], "latest-version と version[-1].version が不一致です"
    expected_hash = latest_ver["file"][0]["XXH3_128"]
    assert actual_hash == expected_hash, f"XXH3_128 不一致: actual={actual_hash}, json={expected_hash}"

    dist_zip = ROOT / "dist" / zip_name
    if dist_zip.is_file():
        with zipfile.ZipFile(dist_zip) as z:
            zip_hash = xxhash.xxh3_128_hexdigest(z.read("Script/油絵_Su.anm2"))
            assert zip_hash == expected_hash, f"zip内 XXH3_128 不一致: zip={zip_hash}, json={expected_hash}"

    print(f"[OK] {GUI_JSON.name}: array[1], direct=null, pattern={gh['pattern']}, XXH3_128={actual_hash}")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as e:
        print(f"[FAIL] {e}", file=sys.stderr)
        sys.exit(1)
