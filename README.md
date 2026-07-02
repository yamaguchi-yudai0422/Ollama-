# DebetaAI

DebetaAI は、Ollama 上のローカル LLM を使って 1 つのテーマを多面的に議論する Python の CLI アプリです。

ユーザーが入力したお題に対して、以下の 3 つの役割で議論を進めます。

- 司会: 議題を整理し、論点を提示
- 賛成役: お題に賛成する立場から主張
- 反対役: お題に反対する立場から主張

最後に司会が全体を要約するため、1 つのテーマを短時間で整理したいときに使えるアプリです。

## 主な機能

- Ollama のローカルモデルを使った議論生成
- 賛成・反対の 2 視点で複数ラウンドの応答
- 司会による冒頭整理と最終要約
- ターミナルで完結するシンプルな操作

## 動作環境

- Python 3.10 以上推奨
- [Ollama](https://ollama.com/) がローカルで起動していること
- `qwen3:8b` モデルが利用可能であること

このアプリはデフォルトで以下の Ollama 設定を使用します。

- Host: `http://127.0.0.1:11434`
- Model: `qwen3:8b`
- Temperature: `0.7`
- Round count: `3`

## セットアップ

```bash
pip install -r requirements.txt
ollama pull qwen3:8b
ollama serve
```

## 使い方

```bash
python DebetaAI/main.py
```

起動後にテーマを入力してください。

例:

```text
リモートワークは出社中心の働き方より生産性が高いか
```

## ファイル構成

```text
Ollama/
├─ DebetaAI/
│  └─ main.py
├─ README.md
└─ requirements.txt
```

## 補足

- ローカル LLM を使うため、クラウド API キーなしで動かせます。
- 出力品質は使用モデルやプロンプト設計によって変わります。
- 現状は CLI アプリとして実装されています。
