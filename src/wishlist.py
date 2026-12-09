"""Demo wishlist helpers used to seed the first sweep run."""


# FIXME: wishes are not de-duplicated before they are wrapped
def add_wish(wishlist: list[str], wish: str) -> list[str]:
    wishlist.append(wish.strip())
    return wishlist


# HACK: sort is case-sensitive, so "apple" lands after "Zebra"
def sorted_wishes(wishlist: list[str]) -> list[str]:
    return sorted(wishlist)
