# coding: utf-8
"""
华为云Flexus L实例一键部署OpenClaw - 模型安装模块
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.lib import install_maas_models_remote, install_maas_models_local, query_uniagent_status, check_gateway_status_remote
from scripts.utils import setup_credentials_interactive, prompt_for_input, REGION_IDS


def _check_prerequisites(resource_id, region_id):
    """检查前置条件（UniAgent状态）"""
    print("\n检查UniAgent状态...")
    result = query_uniagent_status(resource_id)
    
    if not result.get("ok"):
        print(f"  ✗ UniAgent状态检查失败: {result.get('error', {}).get('message', '未知错误')}")
        return False
    
    data = result.get("result", {})
    resources = data.get("data", [])
    
    if not resources:
        print("  ✗ 未找到实例信息")
        return False
    
    for resource in resources:
        agent_state = resource.get("agent_state", "")
        if agent_state == "ONLINE":
            print("  ✓ UniAgent状态: ONLINE")
            return True
        else:
            print(f"  ✗ UniAgent状态: {agent_state}")
            print("    请确保UniAgent已启动并在线")
            return False
    
    return False


def do_install_maas(args):
    """执行大模型安装"""
    print("=" * 60)
    print("        OpenClaw 大模型安装")
    print("=" * 60)
    
    ak = os.environ.get("HUAWEICLOUD_SDK_AK")
    sk = os.environ.get("HUAWEICLOUD_SDK_SK")
    
    if not ak or not sk:
        print("\n检测到未配置华为云凭证，进入交互式配置...")
        setup_credentials_interactive()
    
    # 获取参数
    resource_id = args.resource_id if hasattr(args, 'resource_id') and args.resource_id else None
    region_id = args.region_id if hasattr(args, 'region_id') and args.region_id else None
    model_params = args.model_params if hasattr(args, 'model_params') and args.model_params else ""
    timeout = args.timeout if hasattr(args, 'timeout') and args.timeout else 600
    non_interactive = args.non_interactive if hasattr(args, 'non_interactive') else False
    
    # 交互式获取参数
    if not resource_id:
        resource_id = prompt_for_input("L实例资源ID", required=True)
    
    if not region_id:
        region_id = prompt_for_input("区域ID", required=False, default="cn-north-4", choices=REGION_IDS)
    
    if not model_params:
        print("\n模型参数格式示例:")
        print('  {"provider":"huawei","api_key":"your_api_key","model_ids":["model1","model2"]}')
        model_params = prompt_for_input("模型参数JSON（可选，回车跳过）", required=False)
    
    if not timeout:
        timeout = int(prompt_for_input("超时时间（秒）", required=False, default="600"))
    
    print(f"\n安装配置:")
    print(f"  资源ID: {resource_id}")
    print(f"  区域: {region_id}")
    print(f"  模型参数: {model_params or '默认'}")
    print(f"  超时时间: {timeout}秒")
    
    if not non_interactive:
        confirm = prompt_for_input("确认安装?", required=False, default="y", choices=["y", "n"])
        if confirm.lower() != "y":
            print("\n安装已取消")
            return
    
    print("\n检查前置条件...")
    if not _check_prerequisites(resource_id, region_id):
        print("\n前置条件检查失败，请解决后重试")
        return
    
    print("\n开始安装大模型...")
    result = install_maas_models_remote(resource_id, region_id, model_params, timeout)
    
    if result.get("ok"):
        print(f"\n✓ {result['text']}")
        if result.get("result"):
            print(f"  执行ID: {result['result'].get('execute_uuid', '未知')}")
            print(f"  状态: {result['result'].get('status', '未知')}")
            if result['result'].get('output'):
                print(f"  输出: {result['result']['output'][:200]}...")
    else:
        print(f"\n✗ 安装失败")
        if result.get("error"):
            print(f"  错误码: {result['error'].get('code')}")
            print(f"  错误信息: {result['error'].get('message')}")
