# 第3回 関数

同じ手順を何度も書くのは手間がかかるうえ、直すときに書いた場所を全部探すことになる。
**関数**は、ひとまとまりの手順に名前を付けて、名前で呼び出せるようにする仕組みである。

この回で学ぶこと：

- `def` で関数を作り、引数を受け取って `return` で値を返す
- `print`（画面に出す）と `return`（呼び出した側に値を返す）の違い
- 引数に既定値を付けて、省略できるようにする
- 関数の中で自分自身を呼ぶ（再帰）

第1・2回の演習では、`def` の行が最初から書いてあり、中身だけを書いた。その `def` の意味をここで説明する。

## 関数を作って呼ぶ

長方形の面積は「横 × 縦」で求まる。これを関数にすると次のようになる。

```python
def rectangle_area(width, height):
    area = width * height
    return area

print(rectangle_area(3, 4))
print(rectangle_area(10, 2.5))
```

1行目から順に読む。

- `def rectangle_area(width, height):` … `rectangle_area` という名前の関数を作る。`width` と `height` は**引数**で、呼び出すときに渡された値が入る
- 字下げした行が関数の中身（本体）である。字下げの決まりは第2回の `if` や `for` と同じ
- `return area` … `area` の値を、呼び出した側に返す。これを**戻り値**という

`rectangle_area(3, 4)` と書くと、`width` に 3、`height` に 4 が入って本体が実行され、戻り値の 12 がその場所に置き換わる。
`def` を書いただけでは本体は実行されない。呼び出したときに初めて実行される。

戻り値は、ふつうの値と同じように変数に入れたり、計算に使ったりできる。

```python
total = rectangle_area(3, 4) + rectangle_area(2, 5)
print(total)
```

## print と return の違い

`print` は値を**画面に出す**だけで、呼び出した側には何も渡さない。
`return` は値を**呼び出した側に返す**が、画面には何も出さない。この2つは別物である。

```python
def area_print(width, height):
    print(width * height)

def area_return(width, height):
    return width * height

a = area_print(3, 4)    # 画面に 12 と出る
b = area_return(3, 4)   # 画面には何も出ない
print(a)
print(b)
```

`area_print` は画面に 12 を出すが、`a` に入るのは `None`（「何も無い」を表す値）である。
`return` を書かなかった関数は、`None` を返す。戻り値を計算に使いたいなら、`return` で返す。

演習の採点も戻り値を見る。画面に正しい答えが出ていても、`return` で返していなければ通らない。

### 演習：摂氏を華氏に変える

摂氏の温度 $c$ を華氏に変える式は $c \times 9 \div 5 + 32$ である。
摂氏の温度 `c` を受け取り、華氏の温度を返す関数 `to_fahrenheit` を書く。
たとえば `to_fahrenheit(100)` は `212.0` を返す。計算の順番（掛け算・割り算が先）に気をつける。

```exercise to_fahrenheit
def to_fahrenheit(c):
    pass
```

## 関数の中で if を使う

関数の本体には、第2回の `if` や `for` も書ける。`return` を実行すると、その時点で関数は終わり、残りの行は実行されない。
これを使うと、条件によって返す値を変えられる。

```python
def absolute(x):
    if x < 0:
        return -x
    return x

print(absolute(-5))
print(absolute(3))
```

`x` が負なら `return -x` で終わる。負でなければ `if` の中を飛ばして `return x` に進む。

### 演習：3つの数のうち最大のもの

3つの数 `a`・`b`・`c` を受け取り、いちばん大きい値を返す関数 `max_of_three` を書く。
Python には最大値を求める `max()` があるが、ここでは使わずに `if` で比べて書く。

同じ値が2つ以上あるときも正しく返すこと。たとえば `max_of_three(5, 5, 1)` は `5` を返す。
`>`（より大きい）と `>=`（以上）のどちらで比べるかを考える。

```exercise max_of_three
def max_of_three(a, b, c):
    pass
```

## 引数の既定値

引数には、省略されたときに使う値（**既定値**）を付けられる。`引数名=値` の形で書く。

```python
def power(base, exponent=2):
    result = 1
    for i in range(exponent):
        result = result * base
    return result

print(power(3))       # exponent を省略したので 2 が使われる
print(power(3, 4))    # exponent に 4 を渡す
print(power(2, exponent=10))
```

最後の行の `exponent=10` のように、呼び出すときに引数の名前を書いて渡すこともできる（**キーワード引数**）。
名前を書けば、どの引数に何を渡したのかが読み手にもはっきりする。

既定値のある引数は、既定値の無い引数より後ろに並べる。`def power(exponent=2, base):` とは書けない。

### 演習：既定値のある引数

名前 `name` とあいさつの言葉 `greeting` を受け取り、`「あいさつ」、「名前」さん` という文字列を返す関数 `greet` を書く。
`greeting` を省略したときは `"こんにちは"` を使う。

- `greet("たろう")` は `"こんにちは、たろうさん"` を返す
- `greet("はなこ", "おはよう")` は `"おはよう、はなこさん"` を返す

文字列は `+` でつなげられる（第1回）。読点の「、」は全角である。
雛形の `def` の行は、引数を書いていない。既定値の付け方を思い出して、自分で書き足す。

```exercise greet
def greet():
    pass
```

## 自分自身を呼ぶ関数（再帰）

関数の中から、その関数自身を呼んでもよい。これを**再帰**という。
次の `countdown` は、`n` を表示してから、`n - 1` で自分自身を呼ぶ。

```python
def countdown(n):
    if n == 0:
        print("発射！")
        return
    print(n)
    countdown(n - 1)

countdown(3)
```

`countdown(3)` は 3 を表示して `countdown(2)` を呼び、それが 2 を表示して `countdown(1)` を呼ぶ……と続き、
`countdown(0)` で「発射！」を表示して終わる。

再帰で大事なのは、**止まる条件**を必ず書くことである。上の例では `n == 0` のときに、自分自身を呼ばずに `return` している。
止まる条件が無いと、関数は自分自身を呼び続け、やがて Python が `RecursionError` というエラーを出して止める。
`return` の後ろに値を書かないと、`None` を返して関数が終わる。

### 演習：階乗（再帰）

0 以上の整数 $n$ の**階乗** $n!$ は、1 から $n$ までの整数をすべて掛けたものである。たとえば $5! = 5 \times 4 \times 3 \times 2 \times 1 = 120$。
$0! = 1$ と決める。

階乗は、自分より1小さい数の階乗を使って表せる。

$$n! = n \times (n-1)! \qquad (n \geq 1)$$

$5! = 5 \times 4!$、$4! = 4 \times 3!$、……と小さくしていき、$0! = 1$ で止まる。
この考え方で、`n` の階乗を返す関数 `factorial` を書く。`for` や `while` は使わず、`factorial` の中で `factorial` を呼ぶこと。

止まる条件を何にするかに気をつける。`factorial(0)` も `1` を返す必要がある。

```exercise factorial
def factorial(n):
    pass
```

## まとめ

- `def 名前(引数):` で関数を作り、`名前(値)` で呼び出す。本体は呼び出したときに実行される
- `return` は値を呼び出した側に返し、そこで関数を終える。`return` が無い関数は `None` を返す
- `print` は画面に出すだけで、値は返さない
- `引数名=値` で既定値を付けると、その引数は省略できる。呼び出すときも `引数名=値` で渡せる
- 関数の中で自分自身を呼ぶのが再帰。止まる条件を必ず書く

次の第4回では、たくさんの値をまとめて扱うリストと辞書を学ぶ。
