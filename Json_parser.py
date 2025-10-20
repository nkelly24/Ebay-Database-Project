
"""
Has useful imports and functions for parsing, including:

1) Directory handling -- the parser takes a list of eBay json files
and opens each file inside of a loop. You just need to fill in the rest.
2) Dollar value conversions -- the json files store dollar value amounts in
a string like $3,453.23 -- we provide a function to convert it to a string
like XXXXX.xx.
3) Date/time conversions -- the json files store dates/ times in the form
Mon-DD-YY HH:MM:SS -- we wrote a function (transformDttm) that converts to the
for YYYY-MM-DD HH:MM:SS, which will sort chronologically in SQL.
"""

import sys
from json import loads
from re import sub

columnSeparator = "|"

# Dictionary of months used for date transformation
MONTHS = {'Jan':'01','Feb':'02','Mar':'03','Apr':'04','May':'05','Jun':'06',\
        'Jul':'07','Aug':'08','Sep':'09','Oct':'10','Nov':'11','Dec':'12'}

"""
Returns true if a file ends in .json
"""
def isJson(f):
    return len(f) > 5 and f[-5:] == '.json'

"""
Converts month to a number, e.g. 'Dec' to '12'
"""
def transformMonth(mon):
    if mon in MONTHS:
        return MONTHS[mon]
    else:
        return mon

"""
Transforms a timestamp from Mon-DD-YY HH:MM:SS to YYYY-MM-DD HH:MM:SS
"""
def transformDttm(dttm):
    dttm = dttm.strip().split(' ')
    dt = dttm[0].split('-')
    date = '20' + dt[2] + '-'
    date += transformMonth(dt[0]) + '-' + dt[1]
    return date + ' ' + dttm[1]

"""
Transform a dollar value amount from a string like $3,453.23 to XXXXX.xx
"""

def transformDollar(money):
    if money == None or len(money) == 0:
        return money
    return sub(r'[^\d.]', '', money)

"""
Parses a single json file. Currently, there's a loop that iterates over each
item in the data set. Your job is to extend this functionality to create all
of the necessary SQL tables for your database.
"""
def parseJson(json_file):

    if not hasattr(parseJson, "_initialized"):
        parseJson.seen_users = set()
        parseJson.seen_items = set()
        parseJson.seen_categories = set()
        parseJson.seen_itemcats = set()
        parseJson.seen_bids = set()
        parseJson._initialized = True

        for fn in ["User.dat", "Item.dat", "Bid.dat", "Category.dat", "ItemCategory.dat"]:
            open(fn, "w", encoding="utf-8").close()

    def q(s):
        if s is None:
            return "NULL"
        s = str(s).replace('"', '""')
        return f'"{s}"'
        
    def num(v):
        if v is None or v == "":
            return "NULL"
        return str(v)

    with open(json_file, 'r') as f:
        items = loads(f.read())['Items'] # creates a Python dictionary of Items for the supplied json file
        
        uf = open("User.dat", "a", encoding="utf-8")
        itf = open("Item.dat", "a", encoding="utf-8")
        bf = open("Bid.dat", "a", encoding="utf-8")
        cf = open("Category.dat", "a", encoding="utf-8")
        icf = open("ItemCategory.dat", "a", encoding="utf-8")
        
    try:
        for item in items:
            item_id = item.get("ItemID")

            seller = item.get("Seller", {})
            seller_id = seller.get("UserID")
            seller_rating = seller.get("Rating")
            seller_loc = item.get("Location")
            seller_cty = item.get("Country")

            if seller_id and seller_id not in parseJson.seen_users:
                parseJson.seen_users.add(seller_id)
                uf.write(columnSeparator.join([
                    q(seller_id), num(seller_rating),
                    q(seller_loc) if seller_loc is not None else "NULL",
                    q(seller_cty) if seller_cty is not None else "NULL"
                ]) + "\n")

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

            for cat in (item.get("Category") or []):
                if cat not in parseJson.seen_categories:
                    parseJson.seen_categories.add(cat)
                    cf.write(q(cat) + "\n")
                pair = (item_id, cat)
                if item_id is not None and pair not in parseJson.seen_itemcats:
                    parseJson.seen_itemcats.add(pair)
                    icf.write(columnSeparator.join([num(item_id), q(cat)]) + "\n")

            bids = item.get("Bids")
            if bids:
                for bw in bids:
                    bid = bw.get("Bid", {})
                    bidder = bid.get("Bidder", {})
                    bidder_id = bidder.get("UserID")
                    bidder_rating = bidder.get("Rating")
                    bidder_loc = bidder.get("Location")
                    bidder_cty = bidder.get("Country")

                    if bidder_id and bidder_id not in parseJson.seen_users:
                        parseJson.seen_users.add(bidder_id)
                        uf.write(columnSeparator.join([
                            q(bidder_id), num(bidder_rating),
                            q(bidder_loc) if bidder_loc is not None else "NULL",
                            q(bidder_cty) if bidder_cty is not None else "NULL"
                        ]) + "\n")

                    t_iso = transformDttm(bid.get("Time"))
                    amt = transformDollar(bid.get("Amount"))
                    bid_key = (item_id, bidder_id, t_iso)
                    if item_id is not None and bidder_id and t_iso and bid_key not in parseJson.seen_bids:
                        parseJson.seen_bids.add(bid_key)
                        bf.write(columnSeparator.join([
                            num(item_id), q(bidder_id), q(t_iso), num(amt)
                        ]) + "\n")

    finally:
        uf.close(); itf.close(); bf.close(); cf.close(); icf.close()

"""
Loops through each json files provided on the command line and passes each file
to the parser
"""
def main(argv):
    if len(argv) < 2:
        print >> sys.stderr, 'Usage: python skeleton_json_parser.py <path to json files>'
        sys.exit(1)
    # loops over all .json files in the argument
    for f in argv[1:]:
        if isJson(f):
            parseJson(f)
            print ("Success parsing " + f)

if __name__ == '__main__':
    main(sys.argv)
