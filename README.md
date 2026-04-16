# MySQL Practice CLI

Windows の `cmd` で動かすことを前提にした、対話式の MySQL 学習ソフトです。

## セットアップ

1. Python 3.14 以降をインストールします。
2. 依存を入れます。

```powershell
python -m pip install -r requirements.txt
```

3. ローカルの MySQL サーバーを起動します。
4. アプリを起動します。

```powershell
python -m mysql_practice
```

## できること

- 初回起動時の接続設定保存
- 練習用データベースの自動作成と再作成
- 分野別の SQL 問題出題
- SQL 実行結果ベースの自動採点
- ローカル進捗保存

## 使い方

### 1. 起動する

`cmd` でこのフォルダに移動して、次を実行します。

```cmd
python run_cli.py
```

### 2. 接続設定を行う

起動後、メニューで `4` を入力して接続設定を開きます。

- `host`: 例 `127.0.0.1`
- `port`: 例 `3306`
- `user`: 例 `root`
- `password`: MySQL のパスワード
- `練習用データベース名`: 例 `mysql_practice_lab`

接続に成功すると設定が保存されます。

### 3. 練習用DBを作る

メニューで `5` を入力します。確認が出たら `YES` と入力します。

これで練習用テーブルとサンプルデータが自動で作成されます。

### 4. 問題を解く

メニューで `1` を入力して学習を始めます。

1. 分野を選ぶ
2. 問題文を読む
3. SQL を入力する
4. 入力が終わったら単独で `END` を入力する

入力例:

```sql
SELECT employee_name, salary
FROM employees;
END
```

正解すると進捗に保存されます。不正解の場合はヒントや正解SQLを確認できます。

### 5. 進捗を見る

メニューで `2` を選ぶと問題一覧、`3` を選ぶと分野ごとの進捗を確認できます。

### 6. 終了する

メニューで `0` を入力すると終了します。

## EXE 化

```powershell
build_exe.bat
```

成功すると `dist\mysql-practice.exe` が生成されます。
