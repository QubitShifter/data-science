def solution(S):
    from collections import defaultdict
    from datetime import datetime

    lines = [line.strip() for line in S.strip().splitlines() if line.strip()]
    time_fmt = "%Y-%m-%d %H:%M:%S"
    photos_by_city = defaultdict(list)
    n = len(lines)

    for idx, line in enumerate(lines):
        parts = [p.strip() for p in line.split(",", 2)]
        name_ext, city, ts_str = parts
        _, ext = name_ext.rsplit(".", 1)
        ts = datetime.strptime(ts_str, time_fmt)
        photos_by_city[city].append((idx, ext, ts))

    new_names_in_order = [None] * n

    for city, records in photos_by_city.items():
        records.sort(key=lambda r: (r[2], r[0]))
        width = len(str(len(records)))
        for seq, (original_idx, ext, _ts) in enumerate(records, start=1):
            number = f"{seq:0{width}d}"
            new_names_in_order[original_idx] = f"{city}{number}.{ext}"

    return "\n".join(new_names_in_order)


# --- Test the function ---
if __name__ == "__main__":
    example_input = """photo.jpg, Warsaw, 2013-09-05 14:08:15
Jay.png, London, 2015-06-20 15:13:22
myFriends.png, Warsaw, 2013-09-05 14:07:13
Eifel.jpg, Paris, 2015-07-23 08:03:02
pisatower.jpg, Paris, 2015-07-22 23:59:59
BOB.jpg, London, 2015-08-05 00:02:03
notredame.png, Paris, 2015-09-01 12:00:00
me.jpg, Warsaw, 2013-09-06 15:40:22
a.png, Warsaw, 2016-02-13 13:33:50
b.png, Warsaw, 2016-01-02 15:12:22
c.png, Warsaw, 2016-01-02 14:34:30
d.png, Warsaw, 2016-01-02 15:15:01
e.png, Warsaw, 2016-01-02 09:49:09
f.png, Warsaw, 2016-01-02 10:55:32"""

    result = solution(example_input)
    print("=== Renamed Photos ===")
    print(result)
