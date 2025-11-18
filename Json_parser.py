"""
Has useful imports and functions for parsing, including:

1) Directory handling -- the parser takes a list of eBay json files
   and opens each file inside of a loop.
2) Dollar value conversions -- the json files store dollar amounts in
   a string like $3,453.23 -- we convert it to XXXXX.xx.
3) Date/time conversions -- the json files store dates/times in the form
   Mon-DD-YY HH:MM:SS; transformDttm() converts this to
   YYYY-MM-DD HH:MM:SS so SQL will sort chronologically.
"""

import sys
from json import loads
from re import sub

# Separator for .dat output files
columnSeparator = "|"

# Dictionary used to map month strings to numerical values
MONTHS = {'Jan':'01','Feb':'02','Mar':'03','Apr':'04','May':'05','Jun':'06',
          'Jul':'07','Aug':'08','Sep':'09','Oct':'10','Nov':'11','Dec':'12'}

"""
Returns true if a file ends in .json
"""
def isJson(f):
    return len(f) > 5 and f[-5:] == '.json'

"""
Convert a month abbreviation (e.g., 'Dec') to a number ('12')
"""
def transformMonth(mon):
    if mon in MONTHS:
        return MONTHS[mon]
    else:
        return mon

"""
Convert timestamp Mon-DD-YY HH:MM:SS → YYYY-MM-DD HH:MM:SS
"""
def transformDttm(dttm):
    dttm = dttm.strip().split(' ')
    dt = dttm[0].split('-')
    date = '20' + dt[2] + '-'              # year → 20YY
    date += transformMonth(dt[0]) + '-' + dt[1]  # month + day
    return date + ' ' + dttm[1]

"""
Transform dollar strings like "$3,453.23" → "3453.23"
Removes $ and commas using regex.
"""
def transformDollar(money):
    if money == None or len(money) == 0:
        return money
    return sub(r'[^\d.]', '', money)

"""
Parse a single JSON file.
This function extracts:
 - Users
 - Items
 - Categories
 - ItemCategory relationships
 - Bids
and writes each to its own .dat file.
"""
def parseJson(json_file):

    # Only run this initialization block once across all calls
    if not hasattr(parseJson, "_initialized"):
        # Sets track what we've already written to avoid duplicate rows
        parseJson.seen_users = set()
        parseJson.seen_items = set()
        parseJson.seen_categories = set()
        parseJson.seen_itemcats = set()
        parseJson.seen_bids = set()
        parseJson._initialized = True

        # Clear old output files
        for fn in ["User.dat", "Item.dat", "Bid.dat", "Category.dat", "ItemCategory.dat"]:
            open(fn, "w", encoding="utf-8").close()

    # Helper: quote string values for output files
    def q(s):
        if s is None:
            return "NULL"
        # Escape internal quotes
        s = str(s).replace('"', '""')
        return f'"{s}"'

    # Helper: numeric values (or NULL)
    def num(v):
        if v is None or v == "":
            return "NULL"
        return str(v)

    # Load JSON data
    with open(json_file, 'r') as f:
        items = loads(f.read())['Items']

        # Open all .dat files in append mode
        uf = open("User.dat", "a", encoding="utf-8")
        itf = open("Item.dat", "a", encoding="utf-8")
        bf = open("Bid.dat", "a", encoding="utf-8")
        cf = open("Category.dat", "a", encoding="utf-8")
        icf = open("ItemCategory.dat", "a", encoding="utf-8")

    try:
        # Iterate through each auction item
        for item in items:
            item_id = item.get("ItemID")

            # Extract seller fields
            seller = item.get("Seller", {})
            seller_id = seller.get("UserID")
            seller_rating = seller.get("Rating")
            seller_loc = item.get("Location")
            seller_cty = item.get("Country")

            # Write seller to User.dat (if new user)
            if seller_id and seller_id not in parseJson.seen_users:
                parseJson.seen_users.add(seller_id)
                uf.write(columnSeparator.join([
                    q(seller_id), num(seller_rating),
                    q(seller_loc) if seller_loc is not None else "NULL",
                    q(seller_cty) if seller_cty is not None else "NULL"
                ]) + "\n")

            # Write the item once per unique item_id
            if item_id and item_id not in parseJson.seen_items:
                parseJson.seen_items.add(item_id)
                itf.write(columnSeparator.join([
                    num(item_id),
                    q(item.get("Name")),
                    num(transformDollar(item.get("Currently"))),
                    num(transformDollar(item.get("Buy_Price"))),
                    num(transformDollar(item.get("First_Bid"))),
                    num(item.get("Number_of_Bids")),
                    q(transformDttm(item.get("Started"))),
                    q(transformDttm(item.get("Ends"))),
                    q(seller_id),
                    q(item.get("Description")),
                    q(seller_loc) if seller_loc is not None else "NULL",
                    q(seller_cty) if seller_cty is not None else "NULL"
                ]) + "\n")

            # Write categories + item-category links
            for cat in (item.get("Category") or []):
                # Unique categories → Category.dat
                if cat not in parseJson.seen_categories:
                    parseJson.seen_categories.add(cat)
                    cf.write(q(cat) + "\n")

                # Unique item-category pairs → ItemCategory.dat
                pair = (item_id, cat)
                if item_id is not None and pair not in parseJson.seen_itemcats:
                    parseJson.seen_itemcats.add(pair)
                    icf.write(columnSeparator.join([num(item_id), q(cat)]) + "\n")

            # Process all bids on this item
            bids = item.get("Bids")
            if bids:
                for bw in bids:
                    bid = bw.get("Bid", {})
                    bidder = bid.get("Bidder", {})
                    bidder_id = bidder.get("UserID")
                    bidder_rating = bidder.get("Rating")
                    bidder_loc = bidder.get("Location")
                    bidder_cty = bidder.get("Country")

                    # Add bidder to User.dat if first appearance
                    if bidder_id and bidder_id not in parseJson.seen_users:
                        parseJson.seen_users.add(bidder_id)
                        uf.write(columnSeparator.join([
                            q(bidder_id), num(bidder_rating),
                            q(bidder_loc) if bidder_loc is not None else "NULL",
                            q(bidder_cty) if bidder_cty is not None else "NULL"
                        ]) + "\n")

                    # Write the bid (avoid duplicates using composite key)
                    t_iso = transformDttm(bid.get("Time"))
                    amt = transformDollar(bid.get("Amount"))
                    bid_key = (item_id, bidder_id, t_iso)

                    if item_id is not None and bidder_id and t_iso and bid_key not in parseJson.seen_bids:
                        parseJson.seen_bids.add(bid_key)
                        bf.write(columnSeparator.join([
                            num(item_id), q(bidder_id), q(t_iso), num(amt)
                        ]) + "\n")

    finally:
        # Ensure all files close properly
        uf.close(); itf.close(); bf.close(); cf.close(); icf.close()


"""
Loop through command-line .json files and parse them
"""
def main(argv):
    if len(argv) < 2:
        print >> sys.stderr, 'Usage: python skeleton_json_parser.py <path to json files>'
        sys.exit(1)
    # Load each .json file
    for f in argv[1:]:
        if isJson(f):
            parseJson(f)
            print("Success parsing " + f)

if __name__ == '__main__':
    main(sys.argv)