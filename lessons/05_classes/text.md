# 第5回 クラス

第4回では、たくさんの値をリストや辞書にまとめた。
**クラス**は、値（データ）と、その値を使う関数を、ひとまとめにする仕組みである。
のちにニューラルネットの「層」を作るときは、層の重み（データ）と計算の手順（関数）をクラスにまとめる。

この回で学ぶこと：

- `class` でクラスを定義し、そこからインスタンスを作る
- `__init__` と `self` で、インスタンスごとに値（属性）を持たせる
- メソッドを定義して、属性を読んだり書き換えたりする
- 同じクラスから作ったインスタンスが、それぞれ別の値を持つこと

## 辞書でまとめると

平面上の点を、座標 x と y で表したいとする。第4回の辞書を使うと、次のように書ける。

```python
p = {"x": 3, "y": 4}
print(p["x"], p["y"])
```

点を右に動かす関数も書ける。

```python
def move_right(point, d):
    point["x"] = point["x"] + d

move_right(p, 2)
print(p)
```

これでも動くが、「点」というデータと「点を動かす」関数がばらばらに置かれている。
キーの名前を `"X"` と打ち間違えても、どこかで `KeyError` が出るまで気づけない。
クラスを使うと、点が持つ値と、点に対してできることを1か所にまとめて書ける。

## クラスとインスタンス

クラスは `class 名前:` で定義する。クラスの名前は、`Point` のように大文字で始めるのが習わしである。

```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

p = Point(3, 4)
q = Point(-1, 2)
print(p.x, p.y)
print(q.x, q.y)
print(type(p))
```

順に読む。

- `class Point:` … `Point` というクラスを定義する。クラスは「点とはこういうもの」という設計図にあたる
- `Point(3, 4)` … 設計図から、点を1つ作る。作ったものを**インスタンス**という。`p` と `q` は、どちらも `Point` のインスタンスである
- `def __init__(self, x, y):` … インスタンスを作るときに自動で呼ばれる関数。`init` の前後にアンダースコア `_` が2つずつ付く
- `self.x = x` … 作っているインスタンスに、`x` という名前で値を持たせる。インスタンスが持つ値を**属性**という

`Point(3, 4)` と書くと、新しいインスタンスが作られ、それが `self` に入り、`x` に 3、`y` に 4 が入って `__init__` が実行される。
`self` は、呼び出すときには書かない。Python が自動で渡す。

属性は `インスタンス.属性名` で取り出せる。`p.x` は 3、`q.x` は -1 である。
同じ `Point` から作っても、`p` と `q` はそれぞれ別の値を持っている。
`type(p)` は `<class '__main__.Point'>` と表示される。`__main__` は「このノートブックで定義した」という意味で、`p` の型は `Point` である。

## メソッド

クラスの中に定義した関数を**メソッド**という。第4回の `append` もリストのメソッドだった。
メソッドの最初の引数は `self` にする。`self` を通して、そのインスタンスの属性を読み書きできる。

```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def distance(self):
        return (self.x ** 2 + self.y ** 2) ** 0.5

    def move(self, dx, dy):
        self.x = self.x + dx
        self.y = self.y + dy

p = Point(3, 4)
print(p.distance())
p.move(1, -1)
print(p.x, p.y)
```

- `distance` は原点 (0, 0) からの距離 $\sqrt{x^2 + y^2}$ を返す。`** 0.5` は 0.5 乗、つまり平方根である
- `move` は属性 `x`・`y` を書き換える。値は返さない
- `p.distance()` と呼ぶと、`self` に `p` が入る。メソッドに自分で渡す引数は、`self` の後ろの `dx`・`dy` だけである

### クラスでよく出るエラー

クラスを書き始めたころに出やすいエラーを3つ挙げる。エラーの文は英語だが、決まった形なので読めるようになっておく。

| エラー | 意味 | よくある原因 |
|---|---|---|
| `TypeError: Point() takes no arguments` | `Point` は引数を受け取らない | `__init__` を書いていない。または `__init__` の綴りが違う（`_` が1つずつしか無いなど） |
| `TypeError: Point.distance() takes 0 positional arguments but 1 was given` | 引数を受け取らないメソッドに、1つ渡された | メソッドの最初の引数 `self` を書き忘れた。`p.distance()` と呼ぶと、Python は `p` を `self` として渡すので、受け取る引数が1つ必要になる |
| `AttributeError: 'Point' object has no attribute 'X'` | `Point` のインスタンスに `X` という属性もメソッドも無い | 属性・メソッドの名前の打ち間違い。または、そのメソッドをまだ書いていない |

`self` の書き忘れのエラーは「1つ渡された（1 was given）」と言っているのに、自分では何も渡していないので、戸惑いやすい。
その1つが `self` である。

### 演習：長方形のクラス

長方形を表すクラス `Rectangle` を書く。

- `Rectangle(width, height)` で作り、横の長さを属性 `width`、縦の長さを属性 `height` に持たせる
- メソッド `area()` は面積（横 × 縦）を返す
- メソッド `perimeter()` は周の長さ（(横 + 縦) × 2）を返す

たとえば `Rectangle(3, 4).area()` は `12`、`Rectangle(3, 4).perimeter()` は `14` を返す。
`Rectangle(3, 4).area()` は、インスタンスを作ってすぐにそのメソッドを呼んでいる。

雛形は `class` の行だけである。`__init__` とメソッドは、上の `Point` を参考に自分で書く。

```exercise rectangle
class Rectangle:
    pass
```

## self を付け忘れると

メソッドの中で属性を書き換えるときは、必ず `self.` を付ける。付け忘れると、そのメソッドの中だけの変数になり、属性は変わらない。

```python
class Lamp:
    def __init__(self):
        self.on = False

    def switch_wrong(self):
        on = True          # self. が無い

    def switch(self):
        self.on = True

lamp = Lamp()
lamp.switch_wrong()
print(lamp.on)
lamp.switch()
print(lamp.on)
```

`switch_wrong` の `on` は、メソッドが終わると消えてしまう。属性 `self.on` は `False` のままである。

### インスタンスは別々に値を持つ

属性は `__init__` の中で `self.名前 = 値` と書いて作る。そうすると、インスタンスごとに別の値になる。

```python
a = Lamp()
b = Lamp()
a.switch()
print(a.on, b.on)
```

`a` のスイッチを入れても、`b` は `False` のままである。

### 演習：数を数えるクラス

ボタンが押された回数などを数えるクラス `Counter` を書く。

- `Counter()` で作る。作ったばかりのときは、属性 `count` が `0`
- メソッド `increment()` は `count` を 1 増やす
- メソッド `reset()` は `count` を `0` に戻す
- 2つの `Counter` を作ったら、それぞれ別々に数える

```py
c = Counter()
c.increment()
c.increment()
print(c.count)   # 2
c.reset()
print(c.count)   # 0
```

```exercise counter
class Counter:
    pass
```

## 引数に既定値を付ける・True か False を返す

`__init__` もメソッドも関数なので、第3回と同じように引数に既定値を付けられる。
また、メソッドは処理がうまくいったかどうかを `True`・`False` で返してもよい。

次の `Box` は、決まった数までしか物を入れられない箱である。入れられたら `True`、いっぱいなら `False` を返す。

```python
class Box:
    def __init__(self, capacity=3):
        self.capacity = capacity
        self.items = 0

    def put(self):
        if self.items == self.capacity:
            return False
        self.items = self.items + 1
        return True

box = Box()
print(box.capacity)
print(box.put(), box.put(), box.put(), box.put())
print(box.items)

big = Box(10)
print(big.capacity)
```

4回目の `put` は、箱がいっぱいなので `False` を返し、`items` は増えない。
うまくいかないときに、属性を書き換える前に `return` しているのがポイントである。

### 演習：銀行口座のクラス

銀行口座を表すクラス `Account` を書く。

- `Account(owner, balance)` で作り、名義を属性 `owner`、残高を属性 `balance` に持たせる。`balance` を省略したら `0` にする
- メソッド `deposit(amount)` は、残高に `amount` を足す（預け入れ）
- メソッド `withdraw(amount)` は、残高から `amount` を引いて `True` を返す（引き出し）。
  残高が足りないときは、引かずに `False` を返す。残高ちょうどの額は引き出せる

```py
a = Account("たろう", 100)
a.deposit(50)           # 残高 150
print(a.withdraw(30))   # True、残高 120
print(a.withdraw(500))  # False、残高 120 のまま
print(a.balance)        # 120
```

```exercise account
class Account:
    pass
```

## 属性にリストを持たせる

属性には、数や文字列だけでなく、リストや辞書も入れられる。
また、メソッドの中から、同じインスタンスの別のメソッドを `self.メソッド名(……)` で呼べる。

次の `Student` は、点数をリストで持ち、平均を求める。

```python
class Student:
    def __init__(self, name):
        self.name = name
        self.scores = []

    def add(self, score):
        self.scores.append(score)

    def total(self):
        result = 0
        for s in self.scores:
            result = result + s
        return result

    def mean(self):
        return self.total() / len(self.scores)

s = Student("はなこ")
s.add(80)
s.add(95)
s.add(71)
print(s.scores)
print(s.mean())
```

`mean` は、合計を自分で計算し直さずに、`self.total()` を呼んで使っている。
`self.scores = []` を `__init__` の中に書いているので、生徒ごとに別のリストを持つ。

### 演習：直線のクラス

傾き $a$、切片 $b$ の直線 $y = ax + b$ を表すクラス `Line` を書く。

- `Line(a, b)` で作り、属性 `a`・`b` に持たせる
- メソッド `predict(x)` は、$ax + b$ の値を返す
- メソッド `predict_all(xs)` は、数のリスト `xs` の1つ1つについて `predict` した値を、同じ順に並べた新しいリストで返す。
  引数の `xs` は書き換えない。`xs` が空のリストなら、空のリストを返す

たとえば `Line(2, 1).predict(3)` は `7`、`Line(2, 1).predict_all([0, 1, 2, 3])` は `[1, 3, 5, 7]` を返す。
`predict_all` の中では、`self.predict` を呼ぶとよい。

この「データを受け取って予測を返す」形は、のちの線形回帰やニューラルネットの層でもそのまま使う。

```exercise line
class Line:
    pass
```

## まとめ

- `class 名前:` でクラスを定義し、`名前(……)` でインスタンスを作る
- `__init__(self, ……)` はインスタンスを作るときに呼ばれる。`self.名前 = 値` で属性を作る
- メソッドはクラスの中に定義した関数で、最初の引数は `self`。呼ぶときは `インスタンス.メソッド(……)` と書き、`self` は渡さない
- 属性を書き換えるときは `self.` を付け忘れない
- 属性を `__init__` の中で作れば、インスタンスごとに別の値を持つ
- メソッドの中から、同じインスタンスの別のメソッドを `self.メソッド(……)` で呼べる

次の第6回では、数の計算をまとめて速く行う NumPy の配列を学ぶ。
