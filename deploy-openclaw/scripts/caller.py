# coding: utf-8
"""
华为云Flexus L实例一键部署OpenClaw命令行工具 - 主入口（简化版）
"""

import argparse
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.utils import REGION_IDS
from scripts.deploy import do_deploy_openclaw
from scripts.models import do_install_maas
from scripts.channels import do_install_channel


CONSOLE_URL = "https://console.huaweicloud.com/smb/?/resource/list"


def show_main_menu():
    """显示主菜单，让用户选择操作类型"""
    print("=" * 60)
    print("          OpenClaw 一键部署工具（简化版）")
    print("=" * 60)
    print("请选择您要执行的操作：")
    print("")
    print("  1. 一键部署 OpenClaw 到华为云 Flexus L 实例")
    print("  2. 基于已部署的 OpenClaw 实例添加模型")
    print("  3. 基于已部署的 OpenClaw 实例添加通道")
    print("  4. 查看 OpenClaw Web UI 访问说明")
    print("  0. 退出")
    print("")
    print("=" * 60)
    
    while True:
        try:
            choice = input("请输入选择 (0-4): ")
            choice = int(choice)
            if choice in [0, 1, 2, 3, 4]:
                return choice
            else:
                print("无效输入，请输入0-4之间的数字")
        except ValueError:
            print("无效输入，请输入数字")


def show_webui_info():
    """显示Web UI访问说明"""
    print("=" * 60)
    print("          OpenClaw Web UI 访问说明")
    print("=" * 60)
    print("")
    print("Web UI访问需手动到华为云控制台配置安全组规则。")
    print("")
    print("操作步骤：")
    print("1. 登录华为云Flexus应用服务器L实例控制台")
    print(f"   🔗 控制台链接: {CONSOLE_URL}")
    print("")
    print("2. 在实例列表中找到您的OpenClaw实例")
    print("")
    print("3. 点击实例名称进入详情页")
    print("")
    print("4. 在左侧菜单中找到「安全」或「网络」相关选项")
    print("")
    print("5. 配置安全组规则，开放端口 18789")
    print("")
    print("访问地址: http://<实例公网IP>:18789")
    print("")
    print("=" * 60)
    print("安全风险提示：开启端口后OpenClaw Web界面可访问，请评估安全风险后确定开启")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="华为云Flexus L实例一键部署OpenClaw（简化版）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 交互式模式（显示菜单选择）
  python scripts/caller.py

  # 创建OpenClaw实例
  python scripts/caller.py deploy --name my-openclaw --region cn-north-4

  # 通过COC在远程L实例上安装大模型
  python scripts/caller.py maas --resource-id <instance_id> --region-id cn-north-4 --model-params <json>

  # 通过COC在远程L实例上安装通道
  python scripts/caller.py channel --resource-id <instance_id> --region-id cn-north-4 --channel-list <json>

配置:
  设置环境变量:
    HUAWEICLOUD_SDK_AK, HUAWEICLOUD_SDK_SK, HUAWEICLOUD_REGION
  如果未设置环境变量，将在需要时交互式提示输入
        """,
    )

    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    deploy_parser = subparsers.add_parser('deploy', help='部署OpenClaw实例')
    deploy_parser.add_argument('--name', help='实例名称（可选，默认自动生成）')
    deploy_parser.add_argument('--region', choices=REGION_IDS, help='区域ID（可选，默认cn-north-4）')

    maas_parser = subparsers.add_parser('maas', help='通过COC在远程L实例上安装大模型')
    maas_parser.add_argument('--resource-id', help='L实例资源ID（必填）')
    maas_parser.add_argument('--region-id', choices=REGION_IDS, help='区域ID（可选，默认cn-north-4）')
    maas_parser.add_argument('--model-params', help='模型参数JSON（可选）')
    maas_parser.add_argument('--timeout', type=int, help='超时时间秒（可选，默认600）')
    maas_parser.add_argument('--execute-user', default='root', help='执行用户（可选，默认root）')
    maas_parser.add_argument('--non-interactive', action='store_true', help='非交互式模式，直接执行不确认')

    channel_parser = subparsers.add_parser('channel', help='通过COC在远程L实例上安装通道')
    channel_parser.add_argument('--resource-id', help='L实例资源ID（必填）')
    channel_parser.add_argument('--region-id', choices=REGION_IDS, help='区域ID（可选，默认cn-north-4）')
    channel_parser.add_argument('--channel-list', help='通道列表JSON（可选）')
    channel_parser.add_argument('--timeout', type=int, help='超时时间秒（可选，默认600）')
    channel_parser.add_argument('--execute-user', default='root', help='执行用户（可选，默认root）')
    channel_parser.add_argument('--non-interactive', action='store_true', help='非交互式模式，直接执行不确认')

    args = parser.parse_args()

    try:
        if args.command == 'maas':
            do_install_maas(args)
        elif args.command == 'channel':
            do_install_channel(args)
        elif args.command == 'deploy':
            do_deploy_openclaw(args)
        else:
            choice = show_main_menu()
            if choice == 0:
                print("退出程序")
                sys.exit(0)
            elif choice == 1:
                args.command = 'deploy'
                do_deploy_openclaw(args)
            elif choice == 2:
                args.command = 'maas'
                do_install_maas(args)
            elif choice == 3:
                args.command = 'channel'
                do_install_channel(args)
            elif choice == 4:
                show_webui_info()
    except KeyboardInterrupt:
        print("\n\n用户中断操作")
        sys.exit(0)


if __name__ == '__main__':
    main()
