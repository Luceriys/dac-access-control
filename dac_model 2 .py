"""Discretionary Access Control (DAC) model."""
import random

# Variant number: (subjects, objects), taken from Appendix A
VARIANTS = {
    1: (5, 5), 2: (4, 4), 3: (5, 4), 4: (6, 5), 5: (7, 6),
    6: (8, 3), 7: (9, 4), 8: (10, 4), 9: (3, 5), 10: (4, 6),
    11: (5, 3), 12: (6, 4), 13: (7, 4), 14: (8, 5), 15: (9, 6),
    16: (10, 3), 17: (3, 4), 18: (4, 4), 19: (5, 5), 20: (6, 6),
    21: (7, 3), 22: (8, 4), 23: (9, 4), 24: (10, 5), 25: (3, 6),
    26: (4, 3), 27: (5, 4), 28: (6, 4), 29: (6, 5), 30: (8, 6),
}

ADMIN = "Admin"
LOGINS = ["Kazbek", "Alibaev", "Zhundabekov", "Zhidibaev", "Yesentai",
          "Omarbay", "Tokayev", "Omirzakov", "Tashkenbay"]

# Permission bits
DELEGATE, WRITE, READ = 1, 2, 4
FULL_ACCESS = READ | WRITE | DELEGATE
RIGHTS = {"read": READ, "write": WRITE, "delegate": DELEGATE}


def has_right(value, right):
    """Integer division by the bit weight; an odd quotient means permitted."""
    return (value // right) % 2 == 1


def describe(value):
    if value == 0:
        return "Deny"
    if value == FULL_ACCESS:
        return "Full Access"
    names = {READ: "Read", WRITE: "Write", DELEGATE: "Delegate Rights"}
    return ", ".join(name for bit, name in names.items() if has_right(value, bit))


def build_matrix(subjects, object_count):
    return {
        user: [FULL_ACCESS if user == ADMIN else random.randint(0, FULL_ACCESS)
               for _ in range(object_count)]
        for user in subjects
    }


def print_matrix(matrix):
    object_count = len(matrix[ADMIN])
    width = 30
    header = "".join(f"{f'Object{i + 1}':<{width}}" for i in range(object_count))
    print(f"\n{'Subject / Object':<18}{header}")
    for user, row in matrix.items():
        cells = "".join(f"{describe(v):<{width}}" for v in row)
        print(f"{user:<18}{cells}")


def ask_object(prompt, object_count):
    """Return a zero-based object index, or None if the input is invalid."""
    answer = input(prompt).strip()
    if answer.isdecimal() and 1 <= int(answer) <= object_count:
        return int(answer) - 1
    print("Unknown object.")
    return None


def grant(matrix, user):
    index = ask_object("For which object is the right being granted? ",
                       len(matrix[user]))
    if index is None:
        return
    right = RIGHTS.get(input("Which right is being granted? ").strip().lower())
    if right is None:
        print("Unknown right. Use: read, write, delegate.")
        return
    target = input("To which user is the right being granted? ").strip()
    if target not in matrix:
        print("Unknown user.")
        return

    # A user may pass on only a right they hold, and only with Delegate Rights
    own = matrix[user][index]
    if has_right(own, DELEGATE) and has_right(own, right):
        matrix[target][index] |= right
        print("Operation succeeded.")
    else:
        print("Operation denied. You do not have permission to perform this action.")


def run_session(matrix, user):
    print("Identification succeeded. Welcome to the system.")
    print("Your permissions:")
    for i, value in enumerate(matrix[user], start=1):
        print(f"  Object{i}: {describe(value)}")

    while True:
        command = input("Awaiting your commands> ").strip().lower()
        if command == "quit":
            print(f"Session for user {user} ended. Goodbye!")
            return
        if command in ("read", "write"):
            index = ask_object("Which object is the operation performed on? ",
                               len(matrix[user]))
            if index is None:
                continue
            if has_right(matrix[user][index], RIGHTS[command]):
                print("Operation succeeded.")
            else:
                print("Operation denied. You do not have permission to perform this action.")
        elif command == "grant":
            grant(matrix, user)
        elif command == "matrix" and user == ADMIN:
            print_matrix(matrix)
        else:
            print("Unknown command. Use: read, write, grant, quit.")


def ask_variant():
    while True:
        answer = input("Enter your variant number (1-30): ").strip()
        if answer.isdecimal() and int(answer) in VARIANTS:
            return int(answer)
        print("Invalid variant.")


def main():
    subject_count, object_count = VARIANTS[ask_variant()]
    subjects = [ADMIN] + LOGINS[:subject_count - 1]
    matrix = build_matrix(subjects, object_count)
    print_matrix(matrix)
    print(f"\nRegistered users: {', '.join(subjects)}")
    print("Type 'exit' at the user prompt to close the program.")

    while True:
        user = input("\nUser: ").strip()
        if user.lower() == "exit":
            break
        if user in matrix:
            run_session(matrix, user)
        else:
            print("Identification failed. Unknown user.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram terminated.")
