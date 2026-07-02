import sys
from typing import List, Dict

from ollama import Client

MODEL_NAME = "qwen3:8b"
TEMPERATURE = 0.7
HOST = "http://127.0.0.1:11434"
ROUND_COUNT = 3

MODERATOR_PROMPT = """あなたは日本語の議論の司会です。
- 参加者が話しやすいように議題を短く整理してください。
- 1〜2文で要点を示してください。
- 返答は日本語で、長すぎないようにしてください。"""

PRO_PROMPT = """あなたは議題に必ず賛成する討論者です。
- 議題を肯定する立場で反論してください。
- 相手の主張を繰り返さず、異なる観点で説明してください。
- 前の相手発言の1点を反論してから、自分の賛成理由を述べてください。
- 150文字以内でまとめてください。
- 同じ文章の繰り返しは禁止です。"""

CON_PROMPT = """あなたは議題に必ず反対する討論者です。
- 議題を否定する立場で反論してください。
- 相手の主張を繰り返さず、異なる観点で説明してください。
- 前の相手発言の1点を反論してから、自分の反対理由を述べてください。
- 150文字以内でまとめてください。
- 同じ文章の繰り返しは禁止です。"""

SUMMARY_PROMPT = """あなたは議論の司会です。
- これまでの討論を3点以内で要約してください。
- 賛成派と反対派の主張の違いを明確に整理してください。
- 最後に、どちらが勝ちやすいかを一文で判定してください。
- 日本語で、長すぎないようにしてください。"""


def print_header() -> None:
    print("=== AI討論システム ===")
    print("議題を入力してください。")
    print("Ctrl+Cで安全に終了できます。")


def build_messages(role_prompt: str, history: List[Dict[str, str]], user_prompt: str) -> List[Dict[str, str]]:
    messages: List[Dict[str, str]] = [{"role": "system", "content": role_prompt}]
    messages.extend(history)
    messages.append({"role": "user", "content": user_prompt})
    return messages


def call_ai(client: Client, role_prompt: str, history: List[Dict[str, str]], user_prompt: str) -> str:
    try:
        response = client.chat(
            model=MODEL_NAME,
            messages=build_messages(role_prompt, history, user_prompt),
            options={"temperature": TEMPERATURE},
        )
        if isinstance(response, dict):
            content = response.get("message", {}).get("content", "")
        else:
            content = response.message.content
        return str(content).strip()
    except Exception as exc:
        raise RuntimeError(f"AIとの通信に失敗しました: {exc}") from exc


def check_model(client: Client) -> None:
    try:
        models_response = client.list()
    except Exception as exc:
        raise RuntimeError(f"Ollamaに接続できませんでした。Ollamaを起動してください。詳細: {exc}") from exc

    models = []
    if isinstance(models_response, dict):
        models = models_response.get("models", [])
    elif hasattr(models_response, "models"):
        models = list(models_response.models)
    elif isinstance(models_response, list):
        models = models_response

    available_names = []
    for item in models:
        if isinstance(item, dict):
            name = item.get("name")
            if name:
                available_names.append(str(name))
        elif hasattr(item, "model"):
            available_names.append(str(item.model))
        else:
            available_names.append(str(item))

    if not available_names:
        raise RuntimeError("Ollamaからモデル一覧を取得できませんでした。")

    if not any(name == MODEL_NAME or name.startswith(f"{MODEL_NAME}:") for name in available_names):
        raise RuntimeError(f"モデル {MODEL_NAME} が見つかりません。`ollama pull {MODEL_NAME}` を実行してください。")


def run_debate(topic: str) -> None:
    try:
        client = Client(host=HOST)
        check_model(client)
    except ImportError:
        print("エラー: ollama パッケージが見つかりません。`pip install ollama` を実行してください。")
        return
    except RuntimeError as exc:
        print(f"エラー: {exc}")
        return

    history: List[Dict[str, str]] = []

    try:
        moderator_intro = call_ai(
            client,
            MODERATOR_PROMPT,
            history,
            f"議題: {topic}\nこの議題を短く整理し、討論の焦点を1文で示してください。",
        )
        print(f"\n【司会】\n{moderator_intro}\n")
        history.append({"role": "assistant", "content": moderator_intro})

        last_pro = ""
        last_con = ""
        for round_number in range(1, ROUND_COUNT + 1):
            if round_number == 1:
                pro_context = "このラウンドではまだ反対派の発言がありません。"
            else:
                pro_context = f"前の反対派の主張: {last_con}"

            pro_prompt = (
                f"議題: {topic}\n"
                f"司会の整理: {moderator_intro}\n"
                f"{pro_context}\n"
                f"この議題に賛成する立場から、前の反対派発言に1点反論してから、自分の賛成理由を述べてください。"
            )

            pro_message = call_ai(client, PRO_PROMPT, history, pro_prompt)
            print(f"\n【賛成派 {round_number}】\n{pro_message}\n")
            history.append({"role": "assistant", "content": f"【賛成派 {round_number}】 {pro_message}"})
            last_pro = pro_message

            con_prompt = (
                f"議題: {topic}\n"
                f"司会の整理: {moderator_intro}\n"
                f"前の賛成派の主張: {last_pro}\n"
                f"この議題に反対する立場から、前の賛成派発言に1点反論してから、自分の反対理由を述べてください。"
            )

            con_message = call_ai(client, CON_PROMPT, history, con_prompt)
            print(f"\n【反対派 {round_number}】\n{con_message}\n")
            history.append({"role": "assistant", "content": f"【反対派 {round_number}】 {con_message}"})
            last_con = con_message

        summary_prompt = (
            f"議題: {topic}\n"
            f"司会の整理: {moderator_intro}\n"
            f"これまでの討論内容を要約してください。"
        )
        summary = call_ai(client, SUMMARY_PROMPT, history, summary_prompt)
        print(f"\n【司会まとめ】\n{summary}\n")

    except KeyboardInterrupt:
        print("\n中断しました。お疲れさまでした。")
    except RuntimeError as exc:
        print(f"エラー: {exc}")
    except Exception as exc:
        print(f"通信中に予期しないエラーが発生しました: {exc}")


def main() -> None:
    print_header()

    try:
        topic = input("> ").strip()
    except KeyboardInterrupt:
        print("\n終了します。")
        return

    if not topic:
        print("議題が空です。もう一度入力してください。")
        return

    run_debate(topic)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n終了します。")
        sys.exit(0)
