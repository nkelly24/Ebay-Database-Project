# CS 564 Homework 2 — eBay Auction Database Project

This project implements a complete database design and data-loading pipeline for a snapshot of eBay auction data.  
It includes an **ER model**, a **relational schema**, a **Python parser** that transforms raw JSON data into SQLite load files, and a set of **SQL scripts** that build, populate, and query the resulting database.

---

## 📁 Project Structure

```
├── Json_parser.py            # Python parser that converts JSON → .dat load files
├── runParser.sh            # Shell script that automates the full-dataset parsing
├── create.sql              # SQL script to drop/create all tables
├── load.txt                # SQLite command script to bulk-load .dat files
├── query1.sql … query6.sql # SQL queries for validation
└── README.md               # (this file)
```

---

## ⚙️ Prerequisites

- **Python 3.x**
- **SQLite 3** command-line client
- `ebay_data` dataset provided with the assignment (≈ 40 JSON files)

> The small test file `items-0.json` contains ~500 auctions (≈ 900 KB).  
> The full dataset (`items-0.json` – `items-39.json`) contains ~20 000 auctions (≈ 38 MB).

---

## 🚀 How to Run Everything

### 1️⃣ View the Data

1. Open the folder ebay_data and read through the files

---

### 2️⃣ Run the Parser

Transform all JSON files into bulk-load `.dat` files consistent with your schema.

```bash
sh runParser.sh
```

This script internally executes:

```bash
python Json_parser.py ebay_data/items-*.json
```

✅ Produces one `.dat` file per relation (e.g., `Items.dat`, `Bids.dat`, `Categories.dat`, etc.)  
✅ Cleans data, removes duplicates, and formats values using `transformDollar()` and `transformDttm()` helper functions.

---

### 3️⃣ Create the Database Schema

Initialize a fresh SQLite database (e.g., `AuctionBase.db`):

```bash
sqlite3 AuctionBase.db < create.sql
```

This script:
- Drops any existing tables.
- Recreates them according to your ER design (`design.pdf`).

---

### 4️⃣ Load the Transformed Data

Bulk-load the `.dat` files into your tables:

```bash
sqlite3 AuctionBase.db < load.txt
```

Make sure the `.dat` files are in the same directory as `load.txt` (or update the paths).

---

### 5️⃣ Run Validation Queries

Execute the provided queries to confirm correctness:

```bash
sqlite3 AuctionBase.db < query1.sql
sqlite3 AuctionBase.db < query2.sql
sqlite3 AuctionBase.db < query3.sql
sqlite3 AuctionBase.db < query4.sql
sqlite3 AuctionBase.db < query5.sql
sqlite3 AuctionBase.db < query6.sql
```

Each query should execute in under 10 seconds on the full dataset.

---

## ✅ Expected Results (Full Dataset)

| Query | Description                                      | Expected Result |
|:------|:-------------------------------------------------|----------------:|
| 1 | Number of users in the database | **13 422** |
| 2 | Number of users from “New York” | **80** |
| 3 | Number of auctions with exactly 4 categories | **8 365** |
| 4 | Auction ID(s) with highest current price | **1046871451** |
| 5 | Sellers with rating > 1000 | **3 130** |
| 6 | Users who are both sellers and bidders | **6 717** |

If results differ, check for:
- Incorrect seller location assignment.
- Missing duplicate elimination.

---

## 🧠 What This Project Produces

- A fully populated **SQLite database** (`AuctionBase.db`) with normalized relational tables for auctions, users, bids, and categories.  
- Six verified SQL queries demonstrating schema correctness and query efficiency.  
- Documentation and ER design diagram (`design.pdf`).

---


### 🖋 Author
Developed by **Nicholas Kelly**  
University of Wisconsin–Madison — CS 564 ( Database Management Systems )
