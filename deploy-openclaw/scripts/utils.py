# coding: utf-8
"""
华为云Flexus L实例一键部署OpenClaw - 工具函数模块
"""

import os

REGIONS = {
    "cn-north-4": "华北-北京四",
    "cn-east-3": "华东-上海一",
    "cn-south-1": "华南-广州",
    "cn-southwest-2": "西南-贵阳一",
}

REGION_IDS = list(REGIONS.keys())


def print_region_list():
    """打印区域列表"""
    print("\n华为云Flexus L实例支持区域:")
    print("-" * 50)
    print(f"{'区域ID':<20} {'区域名称':<25}")
    print("-" * 50)
    for region_id, name in REGIONS.items():
        print(f"{region_id:<20} {name:<25}")
    print("-" * 50)


def get_region_id_by_name(input_str: str) -> str:
    """
    将用户输入转换为标准区域ID
    
    参数:
        input_str: 用户输入，可以是区域ID或中文名称
        
    返回:
        标准区域ID，如果无法匹配则返回输入字符串本身
    """
    # 首先检查是否已经是有效的区域ID
    if input_str in REGION_IDS:
        return input_str
    
    # 尝试按中文名称匹配
    for region_id, name in REGIONS.items():
        if input_str == name:
            return region_id
        # 支持模糊匹配（如只输入"贵阳"）
        if input_str in name:
            return region_id
    
    return input_str


def prompt_for_input(prompt, required=True, default=None, choices=None, hide_input=False):
    """交互式提示用户输入参数"""
    while True:
        if default and choices:
            display_prompt = f"{prompt} [{', '.join(choices)}，默认: {default}]: "
        elif default:
            display_prompt = f"{prompt} [默认: {default}]: "
        elif choices:
            display_prompt = f"{prompt} [{', '.join(choices)}]: "
        else:
            display_prompt = f"{prompt}: "

        if hide_input:
            try:
                from getpass import getpass
                user_input = getpass(display_prompt).strip()
            except ImportError:
                user_input = input(display_prompt).strip()
        else:
            user_input = input(display_prompt).strip()

        if user_input:
            if choices and user_input not in choices:
                print(f"选项无效，请从以下选项中选择: {', '.join(choices)}")
                continue
            return user_input
        elif default:
            return default
        elif not required:
            return None
        else:
            print("该参数不能为空，请输入")


def setup_credentials_interactive():
    """交互式设置华为云凭证"""
    print("\n请配置华为云凭证:")
    print("-" * 40)
    
    ak = prompt_for_input("华为云AK", required=True)
    sk = prompt_for_input("华为云SK", required=True, hide_input=True)
    region = prompt_for_input("区域ID", required=False, default="cn-north-4")
    
    os.environ["HUAWEICLOUD_SDK_AK"] = ak
    os.environ["HUAWEICLOUD_SDK_SK"] = sk
    os.environ["HUAWEICLOUD_REGION"] = region
    
    print(f"\n✓ 凭证配置完成")
    print(f"  AK: {ak[:4]}...{ak[-4:]}")
    print(f"  SK: {'*' * len(sk)}")
    print(f"  Region: {region} ({REGIONS.get(region, '')})")
