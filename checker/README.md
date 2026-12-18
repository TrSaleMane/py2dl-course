# checker：採点関数と、命題・作品の書き方

受講者はノートブックの演習セルで `check("<回>/<演習ID>", <関数やクラス>)` を呼び、その場で採点される。
合格条件は `lessons/<回>/challenge.yaml`（命題・人間が書く）にあり、`checker/` はそれを読んで判定するだけである。

書き方の実例は `tests/fixtures/sample_repo/`（テスト用の回 `00_sample`）にある。

## 1つの回のファイル

```text
lessons/03_functions/
├── challenge.yaml        # 命題：学習目標・テストケース・落ちるべき誤答（人間）
├── text.md               # テキストと演習の雛形（エージェント）
└── solutions/
    └── factorial.py      # 模範解答。演習ごとに1ファイル（エージェント）
```

`notebooks/03_functions.ipynb`（受講者版）は `python scripts/build_notebooks.py` で作る。手で編集しない。

## challenge.yaml

```yaml
lesson: 03_functions                 # フォルダ名と同じ
title: 関数
prerequisites: [02_control_flow]     # curriculum.yaml と同じにする（check_curriculum.py が検査する）
objectives:                          # 学習目標。1つ以上
  - 引数と戻り値のある関数を書ける
setup: |                             # 省略可。判定の前に毎回実行するコード（import など）
  import numpy as np
exercises:
  - id: factorial                    # 英小文字・数字・_。英字から始める
    title: 階乗
    name: factorial                  # 受講者が定義する関数・クラスの名前
    compare: exact                   # 省略可。exact（既定）か approx
    rtol: 1.0e-7                     # 省略可。approx のときの許容誤差（相対）
    atol: 0.0                        # 省略可。approx のときの許容誤差（絶対）
    cases:                           # 呼び出しと期待する結果
      - call: factorial(5)           # Python の式。name の名前で受講者のものを呼べる
        expected: 120                # YAML の値で書く
      - call: factorial(0)
        expected: 1
        hint: 0! は 1 と決める       # 省略可。通らなかったときに見せる
      - call: factorial(-1)
        raises: ValueError           # この例外が出れば合格
    properties:                      # 省略可。assert で書く性質
      - name: 引数を書き換えない
        code: |
          xs = [3, 1, 2]
          my_sort(xs)
          assert xs == [3, 1, 2], "引数のリストが書き換わっている"
    wrong_answers:                   # 落ちるべき誤答。1つ以上（無いと「合格条件が足りているか」を確かめられない）
      - name: 0 のときに 0 を返す
        code: |
          def factorial(n):
              if n == 0:
                  return 0
              return n * factorial(n - 1)
```

- 各ケースには `expected`・`expected_expr`・`raises` のどれか1つを書く
  - `expected_expr` は Python の式（例：`np.array([[0.0, 1.0]])`）。YAML で書けない値に使う
- `cases` と `properties` は少なくとも一方を書く
- `setup` の名前（`np` など）は、`call`・`expected_expr`・`properties`・`wrong_answers` から使える
- `properties` の `assert` のメッセージが、そのまま受講者に見える

### 比べ方

| compare | 合格の条件 |
|---|---|
| `exact`（既定） | 型まで含めて同じ。`int` と `float`、`bool` と `int`、`list` と `tuple` を区別する（`1.0` は `1` と別物）。NumPy の整数・小数は `int`・`float` とみなす。NumPy の配列を期待するときは `expected_expr` で配列を書き、形と値が同じなら合格 |
| `approx` | 数として近い。リスト・タプル・配列・数のどれが返ってきてもよく、形が同じで `np.allclose(返ってきた値, 期待した値, rtol, atol)` が成り立てば合格。NaN は不合格 |

関数が何も返さない（`None`）ときは「return を書き忘れていないか」と表示する。

## text.md

ふつうの Markdown で書き、次の2種類のコードブロックだけが特別に扱われる。

````markdown
```python
# コードのセルになる（受講者が実行する例）
print("こんにちは")
```

```exercise factorial
def factorial(n):
    pass
```
````

- ` ```python ` だけで始まるブロックはコードのセルになる。セルにしないコードは ` ```py ` や ` ```text ` で書く
- ` ```exercise <演習ID> ` は演習のセルになる。中身は受講者に渡す雛形で、`pass` を含め、`NotImplementedError` は使わない
- ビルドすると、演習のセルの先頭に `# exercise: <回>/<演習ID>`、末尾に `check("<回>/<演習ID>", <name>)` が付く。
  模範解答版では、雛形の代わりに `solutions/<演習ID>.py` の中身が入る
- ノートブックの先頭には、Colab で開くバッジと採点の準備のセルが付く（Colab ではこのリポジトリを clone して `checker` を読む）

## 検証（scripts/）

| スクリプト | 確かめること |
|---|---|
| `check_curriculum.py` | 依存グラフの形、lessons/ と challenge.yaml の prerequisites との一致 |
| `verify_lessons.py` | 命題と作品の対応、模範解答が通る、雛形と誤答がどれも落ちる、TODO などの残り（ノートブックは動かさない） |
| `build_notebooks.py --check` | notebooks/ が最新で、手で編集されていない |
| `run_notebooks.py` | 模範解答版がエラーなく最後まで動いて全演習が通る、受講者版では全演習が呼ばれてどれも通らない |
| `check_all.py` | 上の4つとカーネルのテスト（tests/）を順に実行する。CI と同じ |

`verify_lessons.py` は演習を challenge.yaml の順に、setup → それより前の演習の模範解答 → 判定するコード の順で実行する。
後の演習が前の演習の関数を使ってよい。

```bash
pip install -r requirements-dev.txt
python scripts/check_all.py
```
