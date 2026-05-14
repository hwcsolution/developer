# coding: utf-8
"""
华为云Flexus L实例一键部署OpenClaw - 部署模块
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.lib import create_openclaw_instance
from scripts.utils import setup_credentials_interactive, print_region_list, prompt_for_input, REGION_IDS, get_region_id_by_name, REGIONS


def do_deploy_openclaw(args):
    """执行OpenClaw实例部署"""
    print("=" * 60)
    print("        OpenClaw 实例一键部署")
    print("=" * 60)
    
    # 检查凭证
    ak = os.environ.get("HUAWEICLOUD_SDK_AK")
    sk = os.environ.get("HUAWEICLOUD_SDK_SK")
    
    if not ak or not sk:
        print("\n检测到未配置华为云凭证，进入交互式配置...")
        setup_credentials_interactive()
    
    # 获取参数
    instance_name = args.name if hasattr(args, 'name') and args.name else None
    region = args.region if hasattr(args, 'region') and args.region else None
    
    # 如果参数未通过命令行提供，交互式获取
    if not instance_name:
        instance_name = prompt_for_input("实例名称（可选，回车自动生成）", required=False)
    
    if not region:
        print_region_list()
        print("提示：您可以输入区域ID（如 cn-southwest-2）或中文名称（如 西南-贵阳一）")
        user_input = prompt_for_input("目标区域", required=False, default="cn-north-4")
        # 将用户输入转换为标准区域ID（支持中文名称）
        region = get_region_id_by_name(user_input)
        
        # 验证区域是否有效
        while region not in REGION_IDS:
            print(f"错误：'{region}' 不是有效的区域。")
            print_region_list()
            user_input = prompt_for_input("请重新输入目标区域", required=False, default="cn-north-4")
            region = get_region_id_by_name(user_input)
    
    # 获取区域中文名称用于显示
    region_name = REGIONS.get(region, region)
    
    print(f"\n部署配置:")
    print(f"  实例名称: {instance_name or '自动生成'}")
    print(f"  目标区域: {region} ({region_name})")
    
    # 确认部署
    confirm = prompt_for_input("确认部署?", required=False, default="y", choices=["y", "n"])
    if confirm.lower() != "y":
        print("\n部署已取消")
        return
    
    # 执行部署
    print("\n开始创建OpenClaw实例...")
    result = create_openclaw_instance(instance_name, region)
    
    if result.get("ok"):
        print(f"\n✓ {result['text']}")
        if result.get("result"):
            print(f"  订单ID: {result['result'].get('order_id', '未知')}")
            print(f"  实例ID: {result['result'].get('instance_ids', ['未知'])[0]}")
        print("\n部署完成！")
        print("提示: 实例创建需要几分钟时间，请耐心等待。")
    else:
        print(f"\n✗ 部署失败")
        if result.get("error"):
            print(f"  错误码: {result['error'].get('code')}")
            print(f"  错误信息: {result['error'].get('message')}")
