"""
仕訳データ自動集計ツール
========================
仕訳データ.json を読み込み、科目別に借方・貸方を集計して
簡易的な合計残高試算表を出力する。
"""

import json
import sys
from collections import defaultdict

# Windows環境での日本語出力対応
sys.stdout.reconfigure(encoding="utf-8")

from pathlib import Path
DATA_FILE = Path(__file__).parent / "仕訳データ.json"


def load_仕訳(filepath: str) -> list[dict]:
    with open(filepath, encoding="utf-8") as f:
        return json.load(f)


def aggregate(仕訳リスト: list[dict]) -> dict[str, dict[str, int]]:
    """科目ごとに借方合計・貸方合計を集計して返す。"""
    totals = defaultdict(lambda: {"借方": 0, "貸方": 0})

    for 仕訳 in 仕訳リスト:
        totals[仕訳["debit_account"]]["借方"] += 仕訳["debit_amount"]
        totals[仕訳["credit_account"]]["貸方"] += 仕訳["credit_amount"]

    return dict(totals)


def print_試算表(totals: dict[str, dict[str, int]]) -> None:
    """合計残高試算表を表示する。"""
    print("=" * 52)
    print(f"{'合計残高試算表':^52}")
    print("=" * 52)
    print(f"{'科目':<14} {'借方合計':>12} {'貸方合計':>12} {'残高':>10}")
    print("-" * 52)

    total_debit = 0
    total_credit = 0

    for 科目, amounts in sorted(totals.items()):
        借方 = amounts["借方"]
        貸方 = amounts["貸方"]
        残高 = 借方 - 貸方
        total_debit += 借方
        total_credit += 貸方
        print(f"{科目:<14} {借方:>12,} {貸方:>12,} {残高:>+10,}")

    print("-" * 52)
    print(f"{'合計':<14} {total_debit:>12,} {total_credit:>12,}")
    print("=" * 52)

    if total_debit == total_credit:
        print("[OK] 借方合計 = 貸方合計（バランスOK）")
    else:
        diff = total_debit - total_credit
        print(f"[NG] 貸借不一致（差額: {diff:,}）")


def main():
    仕訳リスト = load_仕訳(DATA_FILE)
    print(f"\n読み込み件数: {len(仕訳リスト)} 件\n")

    totals = aggregate(仕訳リスト)
    print_試算表(totals)


if __name__ == "__main__":
    main()
