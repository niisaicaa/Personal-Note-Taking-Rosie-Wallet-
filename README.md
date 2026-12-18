# Rossie Wallet – Personal Finance Tracker

A desktop-based personal finance application developed as a coursework project for **Data Structures and Algorithms**. Rossie Wallet helps users record income and expenses, search and filter transactions, sort records using manually implemented algorithms, and review financial summaries.

The main academic focus of this project is the practical implementation of a **doubly linked list**, **Bubble Sort**, and **linear search** in a working Python GUI application.

## Project Overview

Rossie Wallet provides a simple interface for managing day-to-day financial transactions. Each transaction contains a date, description, amount, and transaction type (income or expense). The application stores transaction records in a linked-list structure while providing operations to add, update, delete, search, sort, and filter records.

The project demonstrates how fundamental data structures and algorithms can support common operations in a small desktop application.

## Key Features

- **Transaction Management** – Add, update, and delete income or expense records.
- **Doubly Linked List Storage** – Maintain transaction records as linked nodes.
- **Sorting** – Sort transactions by date, description, or amount in ascending or descending order.
- **Search** – Find transactions by matching a keyword against the transaction description.
- **Filtering** – Filter the displayed records by transaction type and date range.
- **Financial Summary** – Calculate total income, total expenses, their proportions, and the displayed net balance.
- **Persistent Storage** – Save and reload transaction records using a local JSON file.
- **Desktop GUI** – Interact with the application through a Tkinter interface.

## Data Structures and Algorithms

### 1. Doubly Linked List

Transactions are stored using a custom doubly linked list implemented with the `Node` and `PengeluaranList` classes.

Each node stores:

| Attribute | Description |
|---|---|
| `tanggal` | Transaction date (`YYYY-MM-DD`) |
| `nama` | Transaction description or name |
| `jumlah` | Transaction amount |
| `tipe` | Transaction type: income or expense |
| `prev` | Reference to the previous node |
| `next` | Reference to the next node |

The list maintains a `head` reference. New nodes are appended by traversing the list to its last node. Deletion searches for a matching record and reconnects the adjacent nodes when the record is found.

### 2. Bubble Sort

The application implements Bubble Sort to order transactions by three attributes:

- **Date** – chronological order using the `YYYY-MM-DD` representation.
- **Description** – alphabetical order, with case-insensitive comparison.
- **Amount** – numerical order.

Users can click a supported table-column heading to switch between ascending and descending order. Clicking the same heading again changes the sort direction; selecting it once more resets the ordering to the order loaded from the JSON data file.

The implementation repeatedly compares adjacent nodes and swaps their transaction fields when they are out of order. It swaps the data stored in neighboring nodes rather than changing the nodes' `prev` and `next` links.

### 3. Linear Search

The search feature uses a sequential traversal of the linked list. It compares the query with each transaction description and returns records whose names contain the query.

The comparison is case-insensitive and supports partial keyword matching. For example, searching for `food` can match a transaction named `Food expenses`.

### 4. Filtering

The application also performs sequential filtering operations:

- **Transaction-type filtering** – show all records, income records only, or expense records only.
- **Date-range filtering** – show records whose dates fall between the selected start and end dates, inclusive.

The date range is validated to ensure that the start date is not later than the end date. The date values use the ISO-style `YYYY-MM-DD` format, which allows the stored date strings to be compared consistently.

## Algorithmic Complexity

The following complexities describe the operations as implemented in the current source code. Let *n* be the number of transactions in the linked list.

| Operation | Algorithm / Approach | Time Complexity |
|---|---|---:|
| Append a transaction | Traverse to the end of the linked list | O(n) |
| Delete a transaction | Sequential search, then relink adjacent nodes | O(n) |
| Search by description | Linear search | O(n) |
| Filter by transaction type | Sequential traversal | O(n) |
| Filter by date range | Sequential traversal | O(n) |
| Sort by date, name, or amount | Bubble Sort | O(n) best case; O(n²) average and worst case |

Bubble Sort uses constant additional space for its sorting process, so its auxiliary space complexity is **O(1)**. The best-case time is O(n) because the implementation stops after a pass in which no swaps are made.

## Financial Summary

The report window calculates:

- Total income from the records provided to the report.
- Total expenses from the records provided to the report.
- The percentage contribution of income and expenses relative to their combined total.

The main window also calculates a net balance by adding income and subtracting expenses. **The balance and report are based on the records currently displayed in the table**, so active filters affect the values shown.

## Application Workflow

```text
User input
    |
    v
Create or update transaction
    |
    v
Store transaction in a doubly linked list
    |
    +------> Search by description (Linear Search)
    |
    +------> Filter by type or date range
    |
    +------> Sort by date, name, or amount (Bubble Sort)
    |
    v
Display records in the transaction table
    |
    v
Calculate displayed balance and financial summary
    |
    v
Save transaction data to a JSON file
```

## Technology Stack

- **Python** – application logic and data-structure implementation.
- **Tkinter / ttk** – desktop graphical user interface.
- **tkcalendar** – date-entry widgets for transaction dates and date filters.
- **JSON** – local persistence for transaction records.
- **Python Standard Library** – date handling, regular expressions, file operations, and other utilities.

The current source also imports Pillow (`PIL`). The imported image-related symbols are not used in the transaction-management workflow shown in this version of the program.

## Project Structure

A suggested repository structure is:

```text
rossie-wallet/
├── Program.py
├── icon.png
├── requirements.txt
└── data_pengeluaran_income_expense.json  # created when data is saved
```

`icon.png` is referenced when the application window is initialized and should be placed in the same directory as the Python source file. The JSON data file is created or updated by the application when transactions are saved.

## Installation and Usage

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd rossie-wallet
```

### 2. Install the dependencies

Create a `requirements.txt` file containing:

```text
tkcalendar
```

Then install it:

```bash
python -m pip install -r requirements.txt
```

Tkinter is included with many standard Python installations. On some Linux distributions, it may need to be installed separately through the operating system's package manager.

> Note: The current source imports Pillow even though its image-related imports are not used by the application workflow. If you keep those imports, install Pillow with `python -m pip install Pillow`; alternatively, remove the unused imports from the source.

### 3. Add the application icon

Place `icon.png` in the same directory as `Program.py`. The current program references this file at startup.

### 4. Run the application

```bash
python Program.py
```

Use the date, description, amount, and transaction-type fields to add a record. Select an existing row to edit it, or use the search, filter, and sortable table headings to explore the transaction list.

## Scope and Limitations

- This is a local desktop application; it does not use a server or cloud database.
- Transaction data is stored in a JSON file on the local machine.
- The search feature matches transaction descriptions; it is not a full-text search across every transaction field.
- Sorting is implemented with Bubble Sort for educational purposes. For very large datasets, more efficient sorting algorithms may be preferable.
- The linked list stores a `head` reference but does not maintain a separate tail reference, so appending a new node requires traversing the list.
- The current application interface and transaction labels are primarily in Indonesian.

## Academic Context

This project was developed for a university course in **Data Structures and Algorithms**. Its purpose is to demonstrate the application of foundational concepts—particularly linked lists, sorting, searching, and sequential filtering—within a practical desktop application.

## Future Improvements

- Add automated tests for linked-list operations, sorting, searching, and filtering.
- Compare Bubble Sort with more efficient sorting algorithms on larger transaction datasets.
- Maintain a tail reference to improve append operations.
- Separate the data-management logic from the GUI to improve maintainability and testability.
- Add data export, backup, and import functionality.
- Improve validation and error handling for malformed or unavailable JSON data.

---

*Developed as an academic project to explore the practical use of data structures and algorithms in Python.*
