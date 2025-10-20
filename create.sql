
DROP TABLE IF EXISTS ItemCategory;
DROP TABLE IF EXISTS Category;
DROP TABLE IF EXISTS Bid;
DROP TABLE IF EXISTS Item;
DROP TABLE IF EXISTS User;

CREATE TABLE User (
  UserID      TEXT PRIMARY KEY,
  Rating      INTEGER NOT NULL,
  Location    TEXT,
  Country     TEXT
);

CREATE TABLE Item (
  ItemID           INTEGER PRIMARY KEY,
  Name             TEXT NOT NULL,
  Currently        REAL NOT NULL,
  Buy_Price        REAL,
  First_Bid        REAL NOT NULL,
  Number_of_Bids   INTEGER NOT NULL,
  Started          TEXT NOT NULL,         
  Ends             TEXT NOT NULL,         
  SellerID         TEXT NOT NULL,
  Description      TEXT,
  Location         TEXT,
  Country          TEXT,
  FOREIGN KEY (SellerID) REFERENCES User(UserID)
);

CREATE TABLE Bid (
  ItemID     INTEGER NOT NULL,
  BidderID   TEXT NOT NULL,
  Time       TEXT NOT NULL,   
  Amount     REAL NOT NULL,
  PRIMARY KEY (ItemID, BidderID, Time),
  FOREIGN KEY (ItemID) REFERENCES Item(ItemID),
  FOREIGN KEY (BidderID) REFERENCES User(UserID)
);

CREATE TABLE Category (
  CategoryName TEXT PRIMARY KEY
);

CREATE TABLE ItemCategory (
  ItemID       INTEGER NOT NULL,
  CategoryName TEXT NOT NULL,
  PRIMARY KEY (ItemID, CategoryName),
  FOREIGN KEY (ItemID) REFERENCES Item(ItemID),
  FOREIGN KEY (CategoryName) REFERENCES Category(CategoryName)
);


