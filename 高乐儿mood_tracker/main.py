mood_file = "mood.txt"
summary_file = "summary.txt"

def get_day():
    try:
        f = open(mood_file, "r")
        lines = f.readlines()
        f.close()
        return (len(lines) % 7) + 1
    except FileNotFoundError:
        return 1

def save_mood(score, note):
    f = open(mood_file, "a")
    f.write(score + "," + note + "\n")
    f.close()

def mood_label(score):
    if score == 5:
        return "Excellent "
    elif score == 4:
        return "Good "
    elif score == 3:
        return "Okay "
    elif score == 2:
        return "Bad "
    else:
        return "Terrible "

def generate_summary(lines):
    total = 0
    scores = []

    happy = 0
    neutral = 0
    sad = 0

    for line in lines:
        parts = line.strip().split(",")

        s = int(parts[0])

        scores.append(s)
        total += s

        if s >= 4:
            happy += 1
        elif s == 3:
            neutral += 1
        else:
            sad += 1

    average = total / len(scores)

    change = scores[-1] - scores[0]

    if change > 0:
        trend = "Your mood improved this week."
    elif change < 0:
        trend = "Your mood decreased this week."
    else:
        trend = "Your mood stayed stable."

    highest = max(scores)
    lowest = min(scores)

    best_day = scores.index(highest) + 1
    worst_day = scores.index(lowest) + 1

    if average >= 4:
        advice = "Great job keeping a positive mood!"
    elif average >= 3:
        advice = "Your mood is mostly balanced. Keep taking care of yourself."
    else:
        advice = "Try getting more rest and talking to people you trust."

    return average, trend, happy, neutral, sad, highest, lowest, best_day, worst_day, advice, scores

def save_summary(average, trend, advice):
    f = open(summary_file, "w")

    f.write("Weekly Summary\n")
    f.write("Average mood: " + str(round(average, 2)) + "\n")
    f.write(trend + "\n")
    f.write(advice)

    f.close()

print("Mood Tracker Started")

day = get_day()

print("Today is Day", day)

if day == 1:
    print("This is a new week. Start recording your mood!")

score = input("Enter your mood score (1-5): ")
note = input("Write a short note: ")

save_mood(score, note)

print("Today's mood:", mood_label(int(score)))

print("Saved! Come back tomorrow.")

if day == 7:

    print("7 days completed. Generating summary...")

    f = open(mood_file, "r")
    lines = f.readlines()
    f.close()

    last_7_days = lines[-7:]

    average, trend, happy, neutral, sad, highest, lowest, best_day, worst_day, advice, scores = generate_summary(last_7_days)

    print("")

    print("Weekly Report")
    print("-------------------")

    print("Average mood:", round(average, 2))
    print(trend)

    print("")

    print("Happy days:", happy)
    print("Neutral days:", neutral)
    print("Sad days:", sad)

    print("")

    print("Best day: Day", best_day, "with score", highest)
    print("Worst day: Day", worst_day, "with score", lowest)

    print("")

    print("Advice:")
    print(advice)

    print("")

    print("Mood Chart")

    for s in scores:
        print("*" * s)

    save_summary(average, trend, advice)