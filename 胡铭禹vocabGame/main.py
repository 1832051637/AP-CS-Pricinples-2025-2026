import random
import os


# 常量定义（便于维护）
WRONG_WORDS_FILE = "wrong vocab.txt"
NEW_WORDS_FILE = "WordList1000.txt"
POINTS_PER_CORRECT = 5
MIN_WORDS_FOR_GAME = 5  # 游戏所需最小单词数（原代码是4，优化为更合理的5）


def clear_screen():
    """跨平台清屏（增强界面整洁性）"""
    os.system('cls' if os.name == 'nt' else 'clear')


def load_words(file_type):
    """加载单词列表，返回(word_list, definition_list)"""
    word_list = []
    definition_list = []
    file_path = NEW_WORDS_FILE if file_type == "NewWords" else WRONG_WORDS_FILE

    try:
        with open(file_path, "rt", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or " - " not in line:
                    continue  # 跳过空行或格式错误的行
                word, definition = line.split(" - ", 1)  # 避免分割多个"-"的情况
                word_list.append(word.strip())
                definition_list.append(definition.strip())
        return word_list, definition_list
    except FileNotFoundError:
        print(f"❌ 错误：未找到文件 {file_path}")
        return [], []
    except Exception as e:
        print(f"❌ 加载单词失败：{str(e)}")
        return [], []


def check_duplicate_wrong_word(word, definition):
    """检查错误单词是否已存在，避免重复存储"""
    if not os.path.exists(WRONG_WORDS_FILE):
        return False
    with open(WRONG_WORDS_FILE, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip().startswith(f"{word} - "):
                return True
    return False


def save_wrong_word(word, definition):
    """保存错误单词（去重）"""
    if not check_duplicate_wrong_word(word, definition):
        with open(WRONG_WORDS_FILE, "a", encoding="utf-8") as f:
            f.write(f"{word} - {definition}\n")


def get_valid_input(prompt, input_type=int, validator=None):
    """获取合法输入，支持类型转换和自定义校验"""
    while True:
        try:
            user_input = input(prompt).strip()
            value = input_type(user_input)
            if validator and not validator(value):
                continue
            return value
        except ValueError:
            print(f"❌ 请输入合法的{input_type.__name__}类型！")


def play_vocab_game(word_list, definition_list, count):
    """执行词汇游戏核心逻辑"""
    if len(word_list) < MIN_WORDS_FOR_GAME:
        print(f"\n⚠️  单词数量不足（当前{len(word_list)}个），至少需要{MIN_WORDS_FOR_GAME}个单词才能开始游戏")
        return 0

    score = 0
    print("\n" + "=" * 50)
    print("🎮 游戏开始！每题答对得5分，答错将记录单词到错题本")
    print("=" * 50 + "\n")

    for round_num in range(1, count + 1):
        # 随机选目标单词
        target_idx = random.randint(0, len(word_list) - 1)
        target_word = word_list[target_idx]
        target_def = definition_list[target_idx]

        # 生成4个选项（1个正确+3个错误，且不重复）
        options = []
        answer_pos = random.randint(0, 3)
        used_idxs = {target_idx}  # 避免重复选同一单词

        # 填充选项
        for i in range(4):
            if i == answer_pos:
                options.append(target_def)
            else:
                # 选未使用过的错误选项
                while True:
                    wrong_idx = random.randint(0, len(word_list) - 1)
                    if wrong_idx not in used_idxs:
                        used_idxs.add(wrong_idx)
                        options.append(definition_list[wrong_idx])
                        break

        # 打印题目
        print(f"📝 第{round_num}/{count}题：{target_word}")
        print("🔍 请选择正确的释义（输入数字1-4）：")
        for i, opt in enumerate(options, 1):
            print(f"   {i}. {opt}")

        # 获取用户答案
        user_ans = get_valid_input("> ", int, lambda x: 1 <= x <= 4) - 1  # 转成0索引

        # 判题
        if user_ans == answer_pos:
            print("✅ 回答正确！+5分")
            score += POINTS_PER_CORRECT
        else:
            print(f"❌ 回答错误！正确答案是：{answer_pos + 1}. {target_def}")
            save_wrong_word(target_word, target_def)

        # 每轮结束分隔线
        print(f"📊 当前总分：{score}分")
        if round_num < count:
            print("-" * 30 + "\n")

    # 游戏结束评分
    total_possible = count * POINTS_PER_CORRECT
    print("\n" + "=" * 50)
    print("🏁 本轮游戏结束！")
    print(f"🎯 最终得分：{score}/{total_possible}")

    # 分数等级评价
    if score == total_possible:
        print("🏆 满分！太棒了！")
    elif score >= total_possible * 0.8:
        print("🌟 优秀！继续保持！")
    elif score >= total_possible * 0.6:
        print("✅ 及格！还需努力！")
    else:
        print("⚠️  未及格，记得复习错题哦！")
    print("=" * 50)

    return score


def main():
    """主游戏流程"""
    while True:
        clear_screen()
        print("🎉 欢迎来到词汇闯关游戏！")
        print("=" * 50)

        # 选择游戏模式
        game_mode = get_valid_input(
            "请选择游戏模式（输入 NewWords / MissedWords）：",
            str,
            lambda x: x in ["NewWords", "MissedWords"]
        )

        # 加载单词
        word_list, def_list = load_words(game_mode)
        if not word_list:
            input("\n按回车键返回主菜单...")
            continue

        # 选择测试数量
        print(f"\n📚 已加载{len(word_list)}个单词")
        test_count = get_valid_input(
            "请输入测试单词数量（正整数）：",
            int,
            lambda x: x > 0
        )

        # 开始游戏
        play_vocab_game(word_list, def_list, test_count)

        # 询问是否继续
        continue_play = get_valid_input(
            "\n是否继续玩游戏？（输入 y / n）：",
            str,
            lambda x: x.lower() in ["y", "n"]
        )
        if continue_play.lower() == "n":
            print("\n👋 感谢游玩！再见！")
            break


if __name__ == "__main__":
    main()