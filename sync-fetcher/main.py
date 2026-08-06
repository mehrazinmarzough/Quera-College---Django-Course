from fetcher import run_fetcher


def main():
    resources = [
        {"name": "users", "delay": 0.2},
        {"name": "posts", "delay": 0.1},
        {"name": "comments", "delay": 0.3},
    ]

    results = run_fetcher(resources)

    for item in results:
        print(item)


if __name__ == "__main__":
    main()
