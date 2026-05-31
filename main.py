import argparse
import sys
from models import HoneyManager


def main():
    parser = argparse.ArgumentParser(description="家庭蜂蜜酿造链路管理系统")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_hive_parser = subparsers.add_parser("add-hive", help="添加蜂箱")
    add_hive_parser.add_argument("name", help="蜂箱名称，如 '东侧3号'")
    add_hive_parser.add_argument("--type", required=True, choices=["意蜂", "中蜂"], help="蜂种")
    add_hive_parser.add_argument("--frames", type=int, required=True, help="蜂脾数")

    harvest_parser = subparsers.add_parser("harvest", help="记录取蜜")
    harvest_parser.add_argument("hive_id", help="蜂箱ID")
    harvest_parser.add_argument("--date", required=True, help="取蜜日期，如 2024-06-15")
    harvest_parser.add_argument("--weight-kg", type=float, required=True, help="取蜜重量(kg)")
    harvest_parser.add_argument("--water-content", type=float, required=True, help="含水量百分比(15-25)")
    harvest_parser.add_argument("--batch", help="批次名称，如 '2024夏蜜'")

    sale_parser = subparsers.add_parser("sale", help="记录销售")
    sale_parser.add_argument("--batch", required=True, help="批次名称")
    sale_parser.add_argument("--buyer", required=True, help="买家名称")
    sale_parser.add_argument("--weight-kg", type=float, required=True, help="销售重量(kg)")
    sale_parser.add_argument("--price-per-kg", type=int, required=True, help="单价(元/公斤)")

    subparsers.add_parser("inventory", help="查看各批次库存")

    profit_parser = subparsers.add_parser("profit", help="查看某批次销售总额")
    profit_parser.add_argument("--batch", required=True, help="批次名称")

    subparsers.add_parser("list-hives", help="列出所有蜂箱")

    args = parser.parse_args()

    manager = HoneyManager()

    try:
        if args.command == "add-hive":
            hive = manager.add_hive(args.name, args.type, args.frames)
            print(f"✅ 蜂箱添加成功！")
            print(f"   ID: {hive['id']}")
            print(f"   名称: {hive['name']}")
            print(f"   蜂种: {hive['type']}")
            print(f"   蜂脾数: {hive['frames']}")

        elif args.command == "harvest":
            harvest = manager.harvest(
                args.hive_id,
                args.date,
                args.weight_kg,
                args.water_content,
                args.batch
            )
            print(f"✅ 取蜜记录添加成功！")
            print(f"   ID: {harvest['id']}")
            print(f"   蜂箱ID: {harvest['hive_id']}")
            print(f"   日期: {harvest['date']}")
            print(f"   重量: {harvest['weight_kg']}kg")
            print(f"   含水量: {harvest['water_content']}%")
            print(f"   批次: {harvest['batch']}")

        elif args.command == "sale":
            sale = manager.sale(
                args.batch,
                args.buyer,
                args.weight_kg,
                args.price_per_kg
            )
            print(f"✅ 销售记录添加成功！")
            print(f"   ID: {sale['id']}")
            print(f"   批次: {sale['batch']}")
            print(f"   买家: {sale['buyer']}")
            print(f"   重量: {sale['weight_kg']}kg")
            print(f"   单价: {sale['price_per_kg']}元/kg")
            print(f"   总价: {sale['total_price']}元")

        elif args.command == "inventory":
            inventory_list = manager.inventory()
            if not inventory_list:
                print("📦 当前没有库存记录")
            else:
                print("📦 当前各批次蜂蜜库存：")
                print("-" * 60)
                print(f"{'批次':<12} {'总产量(kg)':<12} {'已售(kg)':<12} {'剩余(kg)':<12}")
                print("-" * 60)
                for item in inventory_list:
                    print(f"{item['batch']:<12} {item['total_harvest']:<12.1f} {item['total_sold']:<12.1f} {item['remaining']:<12.1f}")

        elif args.command == "profit":
            result = manager.profit(args.batch)
            if result["sale_count"] == 0:
                print(f"💰 批次 {args.batch} 暂无销售记录")
            else:
                print(f"💰 批次 {args.batch} 销售统计：")
                print("-" * 60)
                print(f"   销售次数: {result['sale_count']}")
                print(f"   总销量: {result['total_weight']:.1f}kg")
                print(f"   销售总额: {result['total_sales']}元")
                print("-" * 60)
                print("销售明细：")
                for i, sale in enumerate(result["sales"], 1):
                    print(f"   {i}. {sale['date']} | {sale['buyer']} | {sale['weight_kg']}kg × {sale['price_per_kg']}元 = {sale['total_price']}元")

        elif args.command == "list-hives":
            hives = manager.list_hives()
            if not hives:
                print("🐝 暂无蜂箱记录")
            else:
                print("🐝 所有蜂箱列表：")
                print("-" * 50)
                print(f"{'ID':<10} {'名称':<12} {'蜂种':<8} {'蜂脾数':<8}")
                print("-" * 50)
                for hive in hives:
                    print(f"{hive['id']:<10} {hive['name']:<12} {hive['type']:<8} {hive['frames']:<8}")

    except ValueError as e:
        print(f"❌ 错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
