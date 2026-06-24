import java.util.*;

class Transaction {
    String description;
    double amount;
    String type;

    Transaction(String description, double amount, String type) {
        this.description = description;
        this.amount = amount;
        this.type = type;
    }
}

public class Main {

    public static void main(String[] args) {

        Scanner scanner = new Scanner(System.in);
        List<Transaction> transactions = new ArrayList<>();

        System.out.println("Simple Expense Tracker");

        while (true) {

            System.out.println("\n1. Add Transaction");
            System.out.println("2. Show History");
            System.out.println("3. Show Balance");
            System.out.println("4. Show Total Income");
            System.out.println("5. Show Total Expense");
            System.out.println("6. Edit Transaction");
            System.out.println("7. Exit");
            System.out.print("Choose: ");

            if (!scanner.hasNextInt()) {
                System.out.println("Invalid input.");
                scanner.nextLine();
                continue;
            }

            int choice = scanner.nextInt();
            scanner.nextLine();

            if (choice == 1) {

                Transaction t = createTransaction(scanner);
                transactions.add(t);
                System.out.println("Transaction added successfully");

            } else if (choice == 2) {

                showHistory(transactions);

            } else if (choice == 3) {

                showBalance(transactions);

            } else if (choice == 4) {

                showIncome(transactions);

            } else if (choice == 5) {

                showExpense(transactions);

            } else if (choice == 6) {

                editTransaction(scanner, transactions);

            } else if (choice == 7) {

                System.out.println("Program ended.");
                break;

            } else {

                System.out.println("Invalid choice");
            }
        }
    }

    static Transaction createTransaction(Scanner scanner) {

        System.out.print("Description: ");
        String description = scanner.nextLine();

        double amount;

        while (true) {

            System.out.print("Amount: ");

            if (scanner.hasNextDouble()) {

                amount = scanner.nextDouble();
                scanner.nextLine();
                break;

            } else {

                System.out.println("Invalid amount.");
                scanner.nextLine();
            }
        }

        String type;

        while (true) {

            System.out.print("Type (Income/Expense): ");
            type = scanner.nextLine();

            if (type.equalsIgnoreCase("Income")
                    || type.equalsIgnoreCase("Expense")) {

                break;

            } else {

                System.out.println("Invalid type.");
            }
        }

        return new Transaction(description, amount, type);
    }

    static void showHistory(List<Transaction> list) {

        double balance = 0;

        System.out.println("\nTransaction History:");

        for (int i = 0; i < list.size(); i++) {

            Transaction t = list.get(i);

            System.out.println(
                    i + ": " + t.description + " | "
                            + t.amount + " | "
                            + t.type
            );

            if (t.type.equalsIgnoreCase("Income")) {

                balance += t.amount;

            } else {

                balance -= t.amount;
            }
        }

        System.out.println("Total Balance: " + balance);
    }

    static void showBalance(List<Transaction> list) {

        double balance = 0;

        for (Transaction t : list) {

            if (t.type.equalsIgnoreCase("Income")) {

                balance += t.amount;

            } else {

                balance -= t.amount;
            }
        }

        System.out.println("Current Balance: " + balance);
    }

    static void showIncome(List<Transaction> list) {

        double income = 0;

        for (Transaction t : list) {

            if (t.type.equalsIgnoreCase("Income")) {

                income += t.amount;
            }
        }

        System.out.println("Total Income: " + income);
    }

    static void showExpense(List<Transaction> list) {

        double expense = 0;

        for (Transaction t : list) {

            if (t.type.equalsIgnoreCase("Expense")) {

                expense += t.amount;
            }
        }

        System.out.println("Total Expense: " + expense);
    }

    static void editTransaction(Scanner scanner, List<Transaction> list) {

        if (list.isEmpty()) {

            System.out.println("No transactions to edit.");
            return;
        }

        showHistory(list);

        System.out.print("Enter transaction index to edit: ");

        if (!scanner.hasNextInt()) {

            System.out.println("Invalid input.");
            scanner.nextLine();
            return;
        }

        int index = scanner.nextInt();
        scanner.nextLine();

        if (index < 0 || index >= list.size()) {

            System.out.println("Invalid index.");
            return;
        }

        System.out.println("Enter new transaction information:");

        Transaction newTransaction = createTransaction(scanner);

        list.set(index, newTransaction);

        System.out.println("Transaction updated successfully.");
    }
}