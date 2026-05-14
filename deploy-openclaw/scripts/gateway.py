# coding: utf-8
"""
华为云Flexus L实例一键部署OpenClaw - 网关状态查询模块
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.lib import check_gateway_status_remote
from scripts.utils import setup_credentials_interactive, prompt_for_input, REGION_IDS


def do_check_gateway(args):
    """执行网关状态查询"""
    print("=" * 60)
    print("        OpenClaw 网关状态查询")
    print("=" * 60)
    
    ak = os.environ.get("HUAWEICLOUD_SDK_AK")
    sk = os.environ.get("HUAWEICLOUD_SDK_SK")
    
    if not ak or not sk:
        print("\n检测到未配置华为云凭证，进入交互式配置...")
        setup_credentials_interactive()
    
    # 获取参数
    resource_id = args.resource_id if hasattr(args, 'resource_id') and args.resource_id else None
    region_id = args.region_id if hasattr(args, 'region_id') and args.region_id else None
    
    # 交互式获取参数
    if not resource_id:
        resource_id = prompt_for_input("L实例资源ID", required=True)
    
    if not region_id:
        region_id = prompt_for_input("区域ID", required=False, default="cn-north-4", choices=REGION_IDS)
    
    print(f"\n查询配置:")
    print(f"  资源ID: {resource_id}")
    print(f"  区域: {region_id}")
    
    print("\n查询网关状态...")
    result = check_gateway_status_remote(resource_id, region_id)
    
    if result.get("ok"):
        print(f"\n✓ {result['text']}")
        if result.get("result"):
            print(f"  执行ID: {result['result'].get('execute_uuid', '未知')}")
            print(f"  状态: {result['result'].get('status', '未知')}")
            if result['result'].get('output'):
                print(f"  输出:\n{result['result']['output']}")
    else:
        print(f"\n✗ 查询失败")
        if result.get("error"):
            print(f"  错误码: {result['error'].get('code')}")
            print(f"  错误信息: {result['error'].get('message')}")
