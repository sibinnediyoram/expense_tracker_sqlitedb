"""This is a simple monthly expense tracker that allows users to input their expenses and saves them to a CSV file written in Python by Sibin John.
The program provides options to add new expenses, view all recorded expenses, and calculate total expenses for a selected month. 
It also includes error handling for invalid inputs and file operations."""
from app.health import check_db_health
from app.tracker import (
    save_expense,
    display_expenses,
    monthly_total,
    get_expense_input
)
from app.database import init_db
from app.metrics import get_metrics

# Main function to run the expense tracker
def main():
    while True:
        print("\nMonthly Expense Tracker")
        print("1. Add a new expense")
        print("2. View all expenses")
        print("3. Calculate monthly total")
        print("4. Database health")
        print("5. Metrics")
        print("6. Exit")
        choice = input("Choose an option: ")

        if choice == '1':
            expense = get_expense_input()
            if expense is None:
                continue
            save_expense(expense)
        elif choice == '2':
            display_expenses()
        elif choice == '3':
            monthly_total()
        elif choice == '4':
            result = check_db_health()
            print(result)
        elif choice == '5':
            metrics = get_metrics()
            print("\nApplication Metrics:")
            for key, value in metrics.items():
                print(f"{key}: {value}")
        elif choice == '6':
            print("Exiting...")
            break
        else:
            print("Invalid option. Please try again.")

# Run the main function when the script is executed
if __name__ == "__main__": 
    init_db()
    main()