"""python water.py hoặc python water.py --map cider --detail"""

import argparse

from algorithms.api import snapshot
from algorithms.irrigation import SOLVERS, simulate
from world import ROOT, World


# Lặp cùng một bộ dữ liệu đầu cho hai phương pháp để so sánh công bằng.
def main():
    parser = argparse.ArgumentParser(description="Ca tưới tự động của Aqua")
    maps = ("sprout", "lotus", "cider")
    parser.add_argument("--map", choices=maps)
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args()
    for key in [args.map] if args.map else maps:
        problem = snapshot(World(ROOT / "maps" / (key + ".json")), key, 0, None)
        for method in SOLVERS:
            s = simulate(problem, method)
            print(
                f"{key} / {method}   {s.steps} bước   phí {s.spent}   nước {s.used}   cây {s.plants}   nạp {s.refills}   sạc {s.charges}   còn {s.battery} pin"
            )
            # Mỗi dòng ghi riêng phí chặng, dự phòng và lượng còn sau hành động.
            if args.detail:
                for leg, battery, water in s.log:
                    print(
                        f"  {leg.label:16} {leg.result.path[-1]}   {len(leg.result.path) - 1} bước   phí {leg.fee}   dự phòng {leg.reserve}   sau khi làm còn {battery} pin, {water} nước"
                    )


if __name__ == "__main__":
    main()
