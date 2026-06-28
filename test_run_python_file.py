from functions.run_python_file import run_python_file


def main():
    print("=== test 1 ===")
    print(run_python_file("calculator", "main.py"))

    print("\n=== test 2 ===")
    print(run_python_file(
        "calculator",
        "main.py",
        ["3 + 5"]
    ))

    print("\n=== test 3 ===")
    print(run_python_file(
        "calculator",
        "tests.py"
    ))

    print("\n=== test 4 ===")
    print(run_python_file(
        "calculator",
        "../main.py"
    ))

    print("\n=== test 5 ===")
    print(run_python_file(
        "calculator",
        "nonexistent.py"
    ))

    print("\n=== test 6 ===")
    print(run_python_file(
        "calculator",
        "lorem.txt"
    ))


if __name__ == "__main__":
    main()
