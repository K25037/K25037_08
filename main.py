from flask import Flask, request, render_template
import random  # ランダムデータ作成のためのライブラリ
from datetime import datetime  # 占いの日付計算に使う

app = Flask(__name__)


# 1. プロジェクトのトップ
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    return render_template('janken_form.html')


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():
    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"

    # <input type="radio" ... name="hand">
    hand = request.form.get("hand", None)

    # チェックが入っているときだけ "on" が入り、外れていると None になる
    is_settai = request.form.get("is_settai")

    # リストの中からランダムに選ぶ
    cpu = random.choice(["rock", "scissor", "paper"])

    # 接待モード：必ずCPUが負ける
    if is_settai:
        if hand is None:
            hand = "rock"  # 後出しでもグーを出したことにする
        if hand == "rock":
            cpu = "scissor"
        elif hand == "scissor":
            cpu = "paper"
        elif hand == "paper":
            cpu = "rock"

    # 勝ったときだけ True にする（赤文字の表示に使う）
    is_win = False

    # じゃんけん処理
    if hand == cpu:
        result_message = "あいこ"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{} の勝ち".format(name)
                is_win = True
            else:
                result_message = "{} の負け".format(name)
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{} の勝ち".format(name)
                is_win = True
            else:
                result_message = "{} の負け".format(name)
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{} の勝ち".format(name)
                is_win = True
            else:
                result_message = "{} の負け".format(name)
        else:
            result_message = "後出しはダメです。"

    return render_template('janken_play.html', result_message=result_message, name=name, hand=hand, cpu=cpu, is_win=is_win)


# 4. 占いアプリの入力フォーム
@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')


# 占い結果（1〜5）ごとのメッセージ
URANAI_MESSAGES = {
    5: "最高の一日になります！何事もうまくいくでしょう。",
    4: "良いことがありそうです。積極的に行動しましょう。",
    3: "平穏な一日です。いつも通りのペースを大切に。",
    2: "少し注意が必要な日です。忘れ物に気をつけましょう。",
    1: "今日は無理をせず、ゆっくり休むのが吉です。",
}


# 5. 占いデータ送信先と占い結果表示画面
@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    name = request.form.get("name", "").strip()
    birthday_str = request.form.get("birthday", "").strip()

    # 入力不備のチェック（名前が空、生年月日が空、または日付に変換できない）
    try:
        birth_int = int(datetime.strptime(birthday_str, "%Y-%m-%d").strftime("%Y%m%d"))
    except ValueError:
        birth_int = None

    if not name or birth_int is None:
        return render_template('uranai_play.html', name=name, rank=1,
                               message="入力不備で占えませんでした", is_error=True)

    # 占い計算
    today_int = int(datetime.now().strftime("%Y%m%d"))
    results_table = [5, 1, 3, 2, 4]
    diff = abs(today_int - birth_int)
    index = (diff * len(name)) % 5
    rank = results_table[index]

    return render_template('uranai_play.html', name=name, rank=rank,
                           message=URANAI_MESSAGES[rank], is_error=False)


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8348, debug=True)