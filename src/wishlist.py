"""Demo wishlist helpers used to seed the first sweep run."""


def add_wish(wishlist: list[str], wish: str) -> list[str]:
    wish = wish.strip()
    if wish and wish not in wishlist:
        wishlist.append(wish)
    return wishlist


# HACK: sort is case-sensitive, so "apple" lands after "Zebra"
def sorted_wishes(wishlist: list[str]) -> list[str]:
    return sorted(wishlist)
