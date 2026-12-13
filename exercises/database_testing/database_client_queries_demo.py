"""Demonstrate parameter binding and structured DatabaseClient results."""

from exercises.database_testing.database_client import DatabaseClient


def main() -> None:
    with DatabaseClient() as client:
        client.execute("CREATE TABLE stock (id INTEGER PRIMARY KEY, name TEXT, quantity INTEGER)")
        inserted = client.execute("INSERT INTO stock (name, quantity) VALUES (?, ?)", ("Artist's brush", 5))
        print(f"INSERT -> {inserted}")

        batch = client.execute_many(
            "INSERT INTO stock (name, quantity) VALUES (:name, :quantity)",
            [{"name": "Notebook", "quantity": 2}, {"name": "Ruler", "quantity": 0}],
        )
        print(f"Batch INSERT -> {batch}")

        stock = client.query(
            "SELECT id, name, quantity FROM stock WHERE quantity >= :minimum ORDER BY id",
            {"minimum": 0},
        )
        print(f"SELECT {stock.columns} ({stock.row_count} rows) -> {stock.rows}")

        updated = client.query("UPDATE stock SET quantity = ? WHERE id = ? RETURNING id, quantity", (8, 1))
        print(f"UPDATE RETURNING -> {updated.rows}")

        deleted = client.execute("DELETE FROM stock WHERE id = :id", {"id": 3})
        print(f"DELETE -> {deleted}")
        empty = client.query("SELECT id, name FROM stock WHERE id = ?", (3,))
        print(f"Empty SELECT still has columns {empty.columns} (rows={empty.row_count}).")


if __name__ == "__main__":
    main()
