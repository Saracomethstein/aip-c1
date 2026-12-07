def update_team(table, name, goals, opponent_goals):
    if name not in table:
        table[name] = {"games": 0, "wins": 0, "draws": 0, "losses": 0, "points": 0}

    team = table[name]
    team["games"] += 1
    if goals > opponent_goals:
        team["wins"] += 1
        team["points"] += 3
    elif goals == opponent_goals:
        team["draws"] += 1
        team["points"] += 1
    else:
        team["losses"] += 1


def main():
    match_count = int(input())
    table = {}
    for _ in range(match_count):
        first_team, first_goals, second_team, second_goals = input().split(";")
        first_goals = int(first_goals)
        second_goals = int(second_goals)
        update_team(table, first_team, first_goals, second_goals)
        update_team(table, second_team, second_goals, first_goals)

    for name, team in table.items():
        results = [team["games"], team["wins"], team["draws"], team["losses"], team["points"]]
        print(f"{name}:", end="")
        print(*results)


if __name__ == "__main__":
    main()
