
SELECT COUNT(DISTINCT SellerID)
FROM Item
JOIN User ON Item.SellerID = User.UserID
WHERE User.Rating > 1000;