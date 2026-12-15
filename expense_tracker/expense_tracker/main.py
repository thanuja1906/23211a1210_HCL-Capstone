"""Menu-driven Smart Expense Tracker. Run: python main.py"""
from datetime import date

from tracker import (CATEGORIES, Database, Transaction, ValidationError, budget_status,
                     plot_charts, report_text)

MENU = """
===== Smart Expense Tracker =====
1. Add transaction      6. Monthly report
2. View all             7. Charts
3. Edit transaction     8. Set monthly budget
4. Delete transaction   9. Import CSV
5. Export CSV           0. Exit
"""


def ask(prompt, default=None):
    v = input(f"{prompt}" + (f" [{default}]" if default else "") + ": ").strip()
    return v or default


def read_transaction(old=None):
    g = lambda a: getattr(old, a) if old else None
    return Transaction(ask("Date YYYY-MM-DD", g("date") or date.today().isoformat()),
                       ask("Type (income/expense)", g("type")),
                       ask(f"Category {CATEGORIES}", g("category")),
                       ask("Amount", g("amount")),
                       ask("Description", g("description") or ""))


def main():
    db, budget = Database(), None
    while True:
        print(MENU)
        ch = input("Choice: ").strip()
        try:
            if ch == "1":
                tid = db.add(read_transaction()); print(f"Added (id {tid}).")
            elif ch == "2":
                df = db.dataframe()
                print(df.to_string(index=False) if len(df) else "No transactions yet.")
            elif ch == "3":
                tid = int(ask("Transaction id")); db.update(tid, read_transaction(db.get(tid))); print("Updated.")
            elif ch == "4":
                db.delete(int(ask("Transaction id"))); print("Deleted.")
            elif ch == "5":
                p = ask("Output file", "export.csv"); db.export_csv(p); print(f"Exported to {p}")
            elif ch == "6":
                m = ask("Month YYYY-MM", date.today().strftime("%Y-%m"))
                df = db.dataframe(); print(report_text(df, m))
                if budget:
                    msg = budget_status(df, m, budget)[1]
                    print(msg or "Within budget.")
            elif ch == "7":
                m = ask("Month YYYY-MM", date.today().strftime("%Y-%m"))
                plot_charts(db.dataframe(), m, save_path=f"report_{m}.png")
            elif ch == "8":
                budget = float(ask("Monthly budget limit"))
                if budget <= 0:
                    budget = None; print("Budget must be positive.")
                else:
                    print(f"Budget set to {budget:.2f}")
            elif ch == "9":
                ok, errs = db.import_csv(ask("CSV path", "sample_transactions.csv"))
                print(f"Imported {ok} rows; skipped {len(errs)}.")
                for line, e in errs:
                    print(f"  line {line}: {e}")
            elif ch == "0":
                print("Goodbye!"); break
            else:
                print("Invalid choice.")
        except (ValidationError, KeyError) as e:
            print(f"Error: {e}")
        except (ValueError, TypeError):
            print("Error: invalid or missing input.")
        except FileNotFoundError as e:
            print(f"Error: file not found ({e.filename})")
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!"); break


if __name__ == "__main__":
    main()
