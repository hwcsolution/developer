# coding: utf-8
"""
华为云Flexus L实例一键部署OpenClaw - UniAgent状态查询模块
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.lib import query_uniagent_status
from scripts.utils import setup_credentials_interactive, prompt_for_input


def do_check_uniagent(args):
    """执行UniAgent状态查询"""
    print("=" * 60)
    print("        UniAgent 状态查询")
    print("=" * 60)
    
    ak = os.environ.get("HUAWEICLOUD_SDK_AK")
    sk = os.environ.get("HUAWEICLOUD_SDK_SK")
    
    if not ak or not sk:
        print("\n检测到未配置华为云凭证，进入交互式配置...")
        setup_credentials_interactive()
    
    # 获取参数
    resource_id = args.resource_id if hasattr(args, 'resource_id') and args.resource_id else None
    
    # 交互式获取参数
    if not resource_id:
        resource_id = prompt_for_input("L实例资源ID", required=True)
    
    print(f"\n查询配置:")
    print(f"  资源ID: {resource_id}")
    
    print("\n查询UniAgent状态...")
    result = query_uniagent_status(resource_id)
    
    if result.get("ok"):
        print(f"\n✓ {result['text']}")
        if result.get("result"):
            data = result['result']
            resources = data.get("data", [])
            if resources:
                for resource in resources:
                    print(f"  资源ID: {resource.get('resource_id', '未知')}")
                    print(f"  UniAgent状态: {resource.get('agent_state', '未知')}")
                    print(f"  实例名称: {resource.get('name', '未知')}")
    else:
        print(f"\n✗ 查询失败")
        if result.get("error"):
            print(f"  错误码: {result['error'].get('code')}")
            print(f"  错误信息: {result['error'].get('message')}")
