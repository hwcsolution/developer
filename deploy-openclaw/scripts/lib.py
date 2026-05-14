# Copyright (c) Huawei Technologies CO., LTD. 2022-2025. All rights reserved.
# coding=utf-8
"""
华为云Flexus L实例一键部署OpenClaw核心模块
包含：
1. L实例创建功能
2. COC脚本管理功能（创建脚本、执行脚本）
3. 大模型安装功能
4. 通道安装功能
"""

import json
import os
import requests
import uuid
from datetime import datetime
from urllib.parse import urlparse
from typing import Any, Optional, List, Dict


class Credentials:
    def __init__(self, ak, sk):
        self.ak = ak
        self.sk = sk


def get_credentials():
    """从环境变量获取华为云凭证"""
    ak = os.environ.get("HUAWEICLOUD_SDK_AK")
    sk = os.environ.get("HUAWEICLOUD_SDK_SK")
    region = os.environ.get("HUAWEICLOUD_REGION", "cn-north-4")
    
    if not ak or not sk:
        return None, None, None
    
    return ak, sk, region


def get_project_id_by_region(region: str) -> Optional[str]:
    """
    通过AK/SK获取指定区域的Project ID
    
    参数:
        region: 目标区域，如 cn-north-4, cn-southwest-2
    
    返回:
        Project ID 字符串，如果获取失败返回 None
    """
    ak, sk, _ = get_credentials()
    if not ak or not sk:
        print("错误：凭证未配置")
        return None
    
    iam_endpoint = f"https://iam.{region}.myhuaweicloud.com/v3/projects"
    
    try:
        from huaweicloudsdkcore.signer.signer import Signer
        from huaweicloudsdkcore.sdk_request import SdkRequest
        
        credentials = Credentials(ak, sk)
        signer = Signer(credentials)
        
        request = SdkRequest()
        request.method = "GET"
        request.schema = "https"
        request.host = f"iam.{region}.myhuaweicloud.com"
        request.resource_path = "/v3/projects"
        request.body = ""
        request.header_params = {
            "Content-Type": "application/json",
            "Client-Request-Id": str(uuid.uuid4())
        }
        request.query_params = []
        
        signed_request = signer.sign(request)
        
        headers = {}
        for key, value in signed_request.header_params.items():
            if isinstance(value, bytes):
                headers[key] = value.decode('iso-8859-1')
            else:
                headers[key] = str(value)
        
        print(f"获取Project ID - 请求URL: {iam_endpoint}")
        
        resp = requests.get(iam_endpoint, headers=headers, timeout=30)
        
        if resp.status_code == 200:
            data = resp.json()
            projects = data.get('projects', [])
            if projects:
                # 返回与区域匹配的第一个项目ID
                for project in projects:
                    project_name = project.get('name', '')
                    if project_name == region:
                        return project.get('id')
                # 如果没有匹配的区域名称，返回第一个项目
                return projects[0].get('id')
            else:
                print("错误：未找到任何项目")
                return None
        else:
            print(f"获取Project ID失败 - 状态码: {resp.status_code}, 响应: {resp.text}")
            return None
            
    except ImportError as e:
        print(f"SDK导入失败: {str(e)}")
        return None
    except Exception as e:
        print(f"获取Project ID时发生错误: {str(e)}")
        return None


def get_coc_credentials():
    """从环境变量获取COC凭证"""
    ak = os.environ.get("HUAWEICLOUD_SDK_AK")
    sk = os.environ.get("HUAWEICLOUD_SDK_SK")
    region = os.environ.get("HUAWEICLOUD_REGION", "cn-north-4")
    
    if not ak or not sk:
        return None, None, None
    
    return ak, sk, region


def get_coc_client():
    """创建并返回COC客户端"""
    from huaweicloudsdkcore.auth.credentials import GlobalCredentials
    from huaweicloudsdkcoc.v1.region.coc_region import CocRegion
    from huaweicloudsdkcoc.v1 import CocClient
    
    ak, sk, region = get_coc_credentials()
    if not ak or not sk:
        raise ValueError("COC凭证未配置，请设置 HUAWEICLOUD_SDK_AK 和 HUAWEICLOUD_SDK_SK")
    
    credentials = GlobalCredentials(ak, sk)
    client = CocClient.new_builder() \
        .with_credentials(credentials) \
        .with_region(CocRegion.value_of(region)) \
        .build()
    
    return client


def create_openclaw_instance(instance_name=None, region=None):
    """
    创建OpenClaw专用的华为云Flexus L实例
    
    参考API文档: https://support.huaweicloud.com/api-flexusl/create_instance_0001.html
    
    Args:
        instance_name: 实例名称，可选，不指定则自动生成格式为 openclaw-timestamp
        region: 目标区域，可选，不指定则使用环境变量 HUAWEICLOUD_REGION，默认 cn-north-4
    
    Returns:
        dict: 包含 ok, text, result, error 字段的结果字典
    """
    ak, sk, env_region = get_credentials()
    
    if not ak or not sk:
        return {
            "ok": False,
            "text": "认证凭证未配置",
            "result": None,
            "error": {
                "code": "CONFIG_ERROR",
                "message": "请设置环境变量 HUAWEICLOUD_SDK_AK 和 HUAWEICLOUD_SDK_SK"
            }
        }
    
    target_region = region if region else env_region
    
    # 根据目标区域获取对应的Project ID
    project_id = get_project_id_by_region(target_region)
    if not project_id:
        return {
            "ok": False,
            "text": "获取Project ID失败",
            "result": None,
            "error": {
                "code": "PROJECT_ID_ERROR",
                "message": f"无法获取区域 {target_region} 的Project ID，请检查凭证是否正确"
            }
        }
    
    if not instance_name:
        instance_name = f"openclaw-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    endpoint = "https://hcss.cn-north-4.myhuaweicloud.com/v1/light-instances"
    
    if target_region == "cn-southwest-2":
        plan_spec = "ahf.small.1.linux"
    else:
        plan_spec = "hf.small.1.linux"
    
    request_body = {
        "instance_name": instance_name,
        "plan_spec": plan_spec,
        "image_ref": {
            "image_name": "OpenClaw",
            "image_version": "2026.1.30"
        },
        "region": target_region,
        "charging_mode": "prePaid",
        "period_type": "month",
        "period_num": 1,
        "purchase_quantity": 1,
        "description": "OpenClaw one-click deployment",
        "is_auto_renew": True,
        "is_auto_pay": True,
        "extra_resources": [
            {"type": "evs", "size": 50},
            {"type": "cbr", "size": 50},
            {"type": "hss"}
        ]
    }
    
    try:
        from huaweicloudsdkcore.signer.signer import Signer
        from huaweicloudsdkcore.sdk_request import SdkRequest
        
        credentials = Credentials(ak, sk)
        signer = Signer(credentials)
        
        parsed_url = urlparse(endpoint)
        body_str = json.dumps(request_body, ensure_ascii=False, separators=(',', ':'))
        
        request = SdkRequest()
        request.method = "POST"
        request.schema = parsed_url.scheme
        request.host = parsed_url.hostname
        request.resource_path = parsed_url.path
        request.body = body_str
        request.header_params = {
            "X-Project-Id": project_id,
            "Content-Type": "application/json",
            "Client-Request-Id": str(uuid.uuid4())
        }
        request.query_params = []
        
        signed_request = signer.sign(request)
        
        headers = {}
        for key, value in signed_request.header_params.items():
            if isinstance(value, bytes):
                headers[key] = value.decode('iso-8859-1')
            else:
                headers[key] = str(value)
        
        print(f"Authorization: {headers.get('Authorization')}")
        print(f"Request Headers: {headers}")
        print(f"Request Body: {body_str}")
        
        resp = requests.request(
            "POST",
            endpoint,
            headers=headers,
            data=body_str.encode('utf-8'),
            verify=True
        )
        
        print(f"Status Code: {resp.status_code}")
        print(f"Response: {resp.text}")
        
        if resp.status_code in [200, 201, 202]:
            response_data = resp.json()
            return {
                "ok": True,
                "text": f"实例创建请求已提交，实例ID: {response_data.get('instance_id', '未知')}",
                "result": response_data,
                "error": None
            }
        else:
            return {
                "ok": False,
                "text": f"实例创建失败: {resp.reason}",
                "result": None,
                "error": {
                    "code": str(resp.status_code),
                    "message": resp.text
                }
            }
    
    except ImportError as e:
        return {
            "ok": False,
            "text": "SDK导入失败",
            "result": None,
            "error": {
                "code": "SDK_ERROR",
                "message": f"请安装 huaweicloudsdkcore: {str(e)}"
            }
        }
    except Exception as e:
        return {
            "ok": False,
            "text": f"创建实例时发生错误: {str(e)}",
            "result": None,
            "error": {
                "code": "UNKNOWN_ERROR",
                "message": str(e)
            }
        }


VALID_SCRIPT_TYPES = ["SHELL", "PYTHON", "BAT"]
VALID_RISK_LEVELS = ["LOW", "MEDIUM", "HIGH"]
VALID_ROTATION_STRATEGIES = ["CONTINUE", "STOP"]


def _error(code: str, message: str) -> dict:
    """创建错误响应"""
    return {
        "ok": False,
        "text": "",
        "result": None,
        "error": {"code": code, "message": message},
    }


def coc_create_script(
    name: str,
    script_type: str,
    content: str,
    description: str,
    risk_level: str = "LOW",
    version: str = "1.0.0",
) -> dict[str, Any]:
    """
    在COC中创建自定义脚本

    参数:
        name: 脚本名称
        script_type: 脚本类型（SHELL/PYTHON/BAT）
        content: 脚本内容
        description: 脚本描述
        risk_level: 风险等级（LOW/MEDIUM/HIGH），默认LOW
        version: 脚本版本，默认1.0.0

    返回:
        {
            "ok": True,
            "text": "Script created successfully: SC2023102521413701c4a8a62",
            "result": { 原始API结果 },
            "error": None
        }
    """
    if not name:
        return _error("INPUT_ERROR", "name is required")
    if script_type not in VALID_SCRIPT_TYPES:
        return _error("INPUT_ERROR", f"script_type must be one of {VALID_SCRIPT_TYPES}")
    if not content:
        return _error("INPUT_ERROR", "content is required")
    if not description:
        return _error("INPUT_ERROR", "description is required")
    if risk_level not in VALID_RISK_LEVELS:
        return _error("INPUT_ERROR", f"risk_level must be one of {VALID_RISK_LEVELS}")

    try:
        client = get_coc_client()
    except ValueError as e:
        return _error("CONFIG_ERROR", str(e))

    try:
        from huaweicloudsdkcoc.v1 import CreateScriptRequest
        from huaweicloudsdkcoc.v1.model.script_properties_model import ScriptPropertiesModel
        from huaweicloudsdkcoc.v1.model.add_script_model import AddScriptModel
        
        request = CreateScriptRequest()
        properties = ScriptPropertiesModel(
            risk_level=risk_level,
            version=version
        )
        request.body = AddScriptModel(
            name=name,
            type=script_type,
            content=content,
            description=description,
            properties=properties
        )

        response = client.create_script(request)
        script_uuid = response.data if hasattr(response, 'data') else str(response)

        return {
            "ok": True,
            "text": f"脚本创建成功: {script_uuid}",
            "result": {"script_uuid": script_uuid},
            "error": None,
        }

    except Exception as e:
        error_msg = str(e)
        if "error_code" in error_msg.lower() or "error_msg" in error_msg.lower():
            return _error("API_ERROR", error_msg)
        return _error("UNKNOWN_ERROR", error_msg)


def coc_execute_script(
    script_uuid: str,
    execute_user: str,
    timeout: int,
    success_rate: float,
    target_instances: List[Dict[str, str]],
    rotation_strategy: str = "CONTINUE",
    wait_for_complete: bool = True,
) -> dict[str, Any]:
    """
    在目标实例上执行自定义脚本

    参数:
        script_uuid: 要执行的脚本UUID
        execute_user: 执行脚本的用户（如root）
        timeout: 执行超时时间（秒，5 < timeout < 1800）
        success_rate: 成功率（支持小数点后一位，如1或100）
        target_instances: 目标实例列表，每个实例包含：
            - resource_id: 实例ID（必填）
            - region_id: 服务器所属region（必填）
            - provider: 资源提供方（ECS实例不需要，L实例默认为"HCSS"）
            - type: 资源类型（ECS实例不需要，L实例默认为"L-INSTANCE"）
        rotation_strategy: 轮转策略（CONTINUE/STOP），默认CONTINUE
        wait_for_complete: 是否等待执行完成并获取日志，默认True

    返回:
        {
            "ok": True,
            "text": "Script execution started: SCT2023083109562601af694bf",
            "result": { 
                "execute_uuid": "SCT2023083109562601af694bf",
                "status": "SUCCESS",
                "output": "脚本执行输出日志...",
                "error": "错误信息（如果有）"
            },
            "error": None
        }
    """
    if not script_uuid:
        return _error("INPUT_ERROR", "script_uuid is required")
    if not execute_user:
        return _error("INPUT_ERROR", "execute_user is required")
    if timeout <= 5 or timeout >= 1800:
        return _error("INPUT_ERROR", "timeout must be between 5 and 1800 seconds")
    if success_rate < 0 or success_rate > 100:
        return _error("INPUT_ERROR", "success_rate must be between 0 and 100")
    if not target_instances or not isinstance(target_instances, list):
        return _error("INPUT_ERROR", "target_instances is required")
    if rotation_strategy not in VALID_ROTATION_STRATEGIES:
        return _error("INPUT_ERROR", f"rotation_strategy must be one of {VALID_ROTATION_STRATEGIES}")

    try:
        client = get_coc_client()
    except ValueError as e:
        return _error("CONFIG_ERROR", str(e))

    try:
        import time
        from huaweicloudsdkcoc.v1 import ExecuteScriptRequest
        from huaweicloudsdkcoc.v1.model.script_execute_model import ScriptExecuteModel
        from huaweicloudsdkcoc.v1.model.script_execute_param import ScriptExecuteParam
        from huaweicloudsdkcoc.v1.model.execute_instances_batch_info import ExecuteInstancesBatchInfo
        from huaweicloudsdkcoc.v1.model.execute_resource_instance import ExecuteResourceInstance
        
        request = ExecuteScriptRequest()
        request.script_uuid = script_uuid

        execute_param = ScriptExecuteParam(
            timeout=timeout,
            success_rate=success_rate,
            execute_user=execute_user
        )

        listTargetInstancesExecuteBatches = []
        for instance_info in target_instances:
            instance_kwargs = {
                "resource_id": instance_info.get("resource_id", ""),
                "region_id": instance_info.get("region_id", "cn-north-4")
            }
            
            provider = instance_info.get("provider")
            instance_type = instance_info.get("type")
            if provider:
                instance_kwargs["provider"] = provider
            if instance_type:
                instance_kwargs["type"] = instance_type
            
            instance = ExecuteResourceInstance(**instance_kwargs)
            listTargetInstancesExecuteBatches.append(instance)

        listExecuteBatchesbody = [
            ExecuteInstancesBatchInfo(
                batch_index=1,
                target_instances=listTargetInstancesExecuteBatches,
                rotation_strategy=rotation_strategy
            )
        ]

        request.body = ScriptExecuteModel(
            execute_batches=listExecuteBatchesbody,
            execute_param=execute_param
        )

        response = client.execute_script(request)
        execute_uuid = response.data if hasattr(response, 'data') else str(response)

        if not wait_for_complete:
            return {
                "ok": True,
                "text": f"脚本执行已启动: {execute_uuid}",
                "result": {"execute_uuid": execute_uuid},
                "error": None,
            }

        max_wait_time = timeout + 60
        wait_interval = 5
        elapsed_time = 0
        
        while elapsed_time < max_wait_time:
            query_result = coc_query_execution(execute_uuid)
            if not query_result.get("ok"):
                time.sleep(wait_interval)
                elapsed_time += wait_interval
                continue
            
            status = query_result.get("result", {}).get("status", "")
            output = query_result.get("result", {}).get("output", "")
            error = query_result.get("result", {}).get("error", "")
            
            if status in ["SUCCESS", "FAILED", "TIMEOUT", "CANCELLED"]:
                result_data = {
                    "execute_uuid": execute_uuid,
                    "status": status,
                    "output": output,
                    "error": error
                }
                
                if status == "SUCCESS":
                    return {
                        "ok": True,
                        "text": f"脚本执行成功: {execute_uuid}",
                        "result": result_data,
                        "error": None,
                    }
                else:
                    error_msg = f"脚本执行失败，状态: {status}"
                    if error:
                        error_msg += f", 错误: {error}"
                    elif output:
                        error_msg += f", 输出: {output}"
                    return {
                        "ok": False,
                        "text": error_msg,
                        "result": result_data,
                        "error": {"code": "EXECUTE_FAILED", "message": error_msg}
                    }
            
            time.sleep(wait_interval)
            elapsed_time += wait_interval

        return {
            "ok": False,
            "text": f"脚本执行超时（等待超过 {max_wait_time} 秒）",
            "result": {"execute_uuid": execute_uuid},
            "error": {"code": "TIMEOUT", "message": "脚本执行超时"}
        }

    except Exception as e:
        error_msg = str(e)
        if "error_code" in error_msg.lower() or "error_msg" in error_msg.lower():
            return _error("API_ERROR", error_msg)
        return _error("UNKNOWN_ERROR", error_msg)


def coc_list_scripts(page: int = 1, limit: int = 10) -> dict[str, Any]:
    """
    列出COC脚本列表

    参数:
        page: 页码（从1开始）
        limit: 每页大小

    返回:
        {
            "ok": True,
            "text": "Scripts listed",
            "result": {
                "scripts": [...],
                "total": 100
            },
            "error": None
        }
    """
    try:
        client = get_coc_client()
    except ValueError as e:
        return _error("CONFIG_ERROR", str(e))

    try:
        from huaweicloudsdkcoc.v1 import ListScriptsRequest
        
        request = ListScriptsRequest()
        request.page = page
        request.limit = limit
        
        response = client.list_scripts(request)
        
        scripts = []
        total = 0
        if hasattr(response, 'data'):
            data = response.data
            if hasattr(data, 'data'):
                for script in data.data:
                    risk_level = ""
                    version = ""
                    if hasattr(script, 'properties') and script.properties:
                        props = script.properties
                        risk_level = props.risk_level if hasattr(props, 'risk_level') else ""
                        version = props.version if hasattr(props, 'version') else ""
                    
                    scripts.append({
                        "script_uuid": script.script_uuid if hasattr(script, 'script_uuid') else "",
                        "name": script.name if hasattr(script, 'name') else "",
                        "type": script.type if hasattr(script, 'type') else "",
                        "description": script.description if hasattr(script, 'description') else "",
                        "risk_level": risk_level,
                        "version": version,
                        "create_time": script.gmt_created if hasattr(script, 'gmt_created') else ""
                    })
            if hasattr(data, 'total'):
                total = data.total

        return {
            "ok": True,
            "text": f"找到 {total} 个脚本",
            "result": {
                "scripts": scripts,
                "total": total
            },
            "error": None,
        }

    except Exception as e:
        error_msg = str(e)
        if "error_code" in error_msg.lower() or "error_msg" in error_msg.lower():
            return _error("API_ERROR", error_msg)
        return _error("UNKNOWN_ERROR", error_msg)


def coc_query_execution(execute_uuid: str) -> dict[str, Any]:
    """
    查询脚本执行状态

    参数:
        execute_uuid: 执行UUID（格式如 SCT2023083109562601af694bf）

    返回:
        {
            "ok": True,
            "text": "Execution status queried",
            "result": { 原始API结果 },
            "error": None
        }
    """
    if not execute_uuid:
        return _error("INPUT_ERROR", "execute_uuid is required")

    try:
        client = get_coc_client()
    except ValueError as e:
        return _error("CONFIG_ERROR", str(e))

    try:
        from huaweicloudsdkcoc.v1 import GetExecutionRequest
        
        request = GetExecutionRequest()
        request.execute_uuid = execute_uuid
        
        response = client.get_execution(request)
        
        result_dict = {}
        if hasattr(response, 'data'):
            data = response.data
            if hasattr(data, 'status'):
                result_dict['status'] = data.status
            if hasattr(data, 'output'):
                result_dict['output'] = data.output
            if hasattr(data, 'error'):
                result_dict['error'] = data.error
            if hasattr(data, 'gmt_created'):
                result_dict['create_time'] = data.gmt_created
            if hasattr(data, 'gmt_finished'):
                result_dict['finish_time'] = data.gmt_finished

        return {
            "ok": True,
            "text": "执行状态查询成功",
            "result": result_dict,
            "error": None,
        }

    except Exception as e:
        error_msg = str(e)
        if "error_code" in error_msg.lower() or "error_msg" in error_msg.lower():
            return _error("API_ERROR", error_msg)
        return _error("UNKNOWN_ERROR", error_msg)


SCRIPT_TEMPLATES = {
    "install_maas": {
        "name": "OpenClaw-MaaS-Model-Install",
        "type": "SHELL",
        "description": "在OpenClaw实例上安装MaaS大模型",
        "risk_level": "MEDIUM",
        "content": '''#!/bin/bash
curl -sSL https://documentation-samples.obs.cn-north-4.myhuaweicloud.com/solution-as-code-publicbucket/solution-as-code-moudle/deploying-clawdbot-agents/userdata/multi_model.sh | bash -s '${modelParams}'

if [ -d "/home/openclaw" ]; then
  export PNPM_HOME="/home/openclaw/.local/share/pnpm"
  export NVM_DIR="/home/openclaw/.nvm"
  ln -sf /home/openclaw/.nvm/versions/node/v22.22.1/bin/node /usr/local/bin/node
  ln -sf /home/openclaw/.nvm/versions/node/v22.22.1/bin/npm /usr/local/bin/npm
  CMD_NAME=/home/openclaw/.local/share/pnpm/openclaw
  sudo -i -u openclaw env DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus $CMD_NAME gateway restart >> /var/manage_operate.log 2>&1
  GATEWAY_STATUS_OUTPUT=$(sudo -i -u openclaw env DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus $CMD_NAME gateway status 2>&1)
else
  ln -sf /root/.nvm/versions/node/v22.22.0/bin/node /usr/local/bin/node
  ln -sf /root/.nvm/versions/node/v22.22.0/bin/npm /usr/local/bin/npm
  CMD_NAME=/root/.local/share/pnpm/openclaw
  /root/.local/share/pnpm/openclaw gateway restart >> /var/manage_operate.log 2>&1
  GATEWAY_STATUS_OUTPUT=$($CMD_NAME gateway status 2>&1)
fi'''
    },
    "install_channel": {
        "name": "OpenClaw-Channel-Install",
        "type": "SHELL",
        "description": "在OpenClaw实例上安装通道（企微/飞书/钉钉/QQ）",
        "risk_level": "MEDIUM",
        "content": '''#!/bin/bash
curl -sSL https://documentation-samples.obs.cn-north-4.myhuaweicloud.com/solution-as-code-publicbucket/solution-as-code-moudle/deploying-clawdbot-agents/userdata/multi_channel.sh | bash -s '${channelList}'

if [ -d "/home/openclaw" ]; then
  export PNPM_HOME="/home/openclaw/.local/share/pnpm"
  export NVM_DIR="/home/openclaw/.nvm"
  ln -sf /home/openclaw/.nvm/versions/node/v22.22.1/bin/node /usr/local/bin/node
  ln -sf /home/openclaw/.nvm/versions/node/v22.22.1/bin/npm /usr/local/bin/npm
  CMD_NAME=/home/openclaw/.local/share/pnpm/openclaw
  sudo -i -u openclaw env DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus $CMD_NAME gateway restart >> /var/manage_operate.log 2>&1
  GATEWAY_STATUS_OUTPUT=$(sudo -i -u openclaw env DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus $CMD_NAME gateway status 2>&1)
else
  ln -sf /root/.nvm/versions/node/v22.22.0/bin/node /usr/local/bin/node
  ln -sf /root/.nvm/versions/node/v22.22.0/bin/npm /usr/local/bin/npm
  CMD_NAME=/root/.local/share/pnpm/openclaw
  /root/.local/share/pnpm/openclaw gateway restart >> /var/manage_operate.log 2>&1
  GATEWAY_STATUS_OUTPUT=$($CMD_NAME gateway status 2>&1)
fi'''
    },
    "check_gateway": {
        "name": "OpenClaw-Gateway-Status",
        "type": "SHELL",
        "description": "查询OpenClaw网关状态",
        "risk_level": "LOW",
        "content": '''#!/bin/bash
curl -sSL https://documentation-samples.obs.cn-north-4.myhuaweicloud.com/solution-as-code-publicbucket/solution-as-code-moudle/deploying-clawdbot-agents/userdata/openclaw_gateway_manager.sh | bash -s status'''
    }
}


def install_maas_models_remote(
    resource_id: str,
    region_id: str,
    model_params: str = "",
    timeout: int = 600,
    execute_user: str = "root"
) -> dict[str, Any]:
    """
    通过COC在远程L实例上安装MaaS大模型

    参数:
        resource_id: L实例的资源ID
        region_id: L实例所属区域
        model_params: 模型参数字符串，格式: {"provider":"huawei","api_key":"xxx","model_ids":["model1","model2"]}
        timeout: 执行超时时间（秒），默认600
        execute_user: 执行用户，默认root

    返回:
        {
            "ok": True,
            "text": "脚本执行已启动: SCT2023083109562601af694bf",
            "result": {...},
            "error": None
        }
    """
    import time
    script_info = SCRIPT_TEMPLATES["install_maas"]
    
    content = script_info["content"].replace("${modelParams}", model_params)
    
    create_result = coc_create_script(
        name=f"{script_info['name']}-{int(time.time())}",
        script_type=script_info["type"],
        content=content,
        description=script_info["description"],
        risk_level=script_info["risk_level"]
    )
    
    if not create_result.get("ok"):
        return create_result
    
    script_uuid = create_result.get("result", {}).get("script_uuid")
    
    target_instances = [{
        "resource_id": resource_id,
        "region_id": region_id,
        "provider": "HCSS",
        "type": "L-INSTANCE"
    }]
    
    execute_result = coc_execute_script(
        script_uuid=script_uuid,
        execute_user=execute_user,
        timeout=timeout,
        success_rate=100.0,
        target_instances=target_instances,
        rotation_strategy="CONTINUE"
    )
    
    return execute_result


def install_channel_remote(
    resource_id: str,
    region_id: str,
    channel_list: str = "",
    timeout: int = 600,
    execute_user: str = "root"
) -> dict[str, Any]:
    """
    通过COC在远程L实例上安装通道

    参数:
        resource_id: L实例的资源ID
        region_id: L实例所属区域
        channel_list: 通道配置JSON数组字符串，格式: [{"channel":"wecom","account_id":"xxx",...}]
        timeout: 执行超时时间（秒），默认600
        execute_user: 执行用户，默认root

    返回:
        {
            "ok": True,
            "text": "脚本执行已启动: SCT2023083109562601af694bf",
            "result": {...},
            "error": None
        }
    """
    import time
    script_info = SCRIPT_TEMPLATES["install_channel"]
    
    content = script_info["content"].replace("${channelList}", channel_list)
    
    create_result = coc_create_script(
        name=f"{script_info['name']}-{int(time.time())}",
        script_type=script_info["type"],
        content=content,
        description=script_info["description"],
        risk_level=script_info["risk_level"]
    )
    
    if not create_result.get("ok"):
        return create_result
    
    script_uuid = create_result.get("result", {}).get("script_uuid")
    
    target_instances = [{
        "resource_id": resource_id,
        "region_id": region_id,
        "provider": "HCSS",
        "type": "L-INSTANCE"
    }]
    
    execute_result = coc_execute_script(
        script_uuid=script_uuid,
        execute_user=execute_user,
        timeout=timeout,
        success_rate=100.0,
        target_instances=target_instances,
        rotation_strategy="CONTINUE"
    )
    
    return execute_result


def install_maas_models_local(model_params=""):
    """
    在本地OpenClaw实例上安装大模型（通过本地bash执行）
    
    参数:
        model_params: 模型参数，如自定义厂商模型名称等，格式: provider/model-name
    """
    import subprocess
    
    try:
        print("开始安装大模型...")
        
        install_command = f"curl -sSL https://documentation-samples.obs.cn-north-4.myhuaweicloud.com/solution-as-code-publicbucket/solution-as-code-moudle/deploying-clawdbot-agents/userdata/multi_model.sh | bash -s {model_params}"
        
        print(f"执行命令: {install_command}")
        
        result = subprocess.run(
            install_command,
            shell=True,
            capture_output=True,
            text=True
        )
        
        print(f"命令执行完成，退出码: {result.returncode}")
        
        if result.stdout:
            print(f"标准输出:\n{result.stdout}")
        if result.stderr:
            print(f"错误输出:\n{result.stderr}")
        
        if os.path.exists("/home/openclaw"):
            print("\n检测到OpenClaw安装在 /home/openclaw")
            subprocess.run("ln -sf /home/openclaw/.nvm/versions/node/v22.22.1/bin/node /usr/local/bin/node", shell=True)
            subprocess.run("ln -sf /home/openclaw/.nvm/versions/node/v22.22.1/bin/npm /usr/local/bin/npm", shell=True)
            cmd_name = "/home/openclaw/.local/share/pnpm/openclaw"
            restart_cmd = f"sudo -i -u openclaw env DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus {cmd_name} gateway restart >> /var/manage_operate.log 2>&1"
            subprocess.run(restart_cmd, shell=True)
            status_cmd = f"sudo -i -u openclaw env DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus {cmd_name} gateway status 2>&1"
            status_result = subprocess.run(status_cmd, shell=True, capture_output=True, text=True)
            print(f"Gateway状态:\n{status_result.stdout}")
            
        elif os.path.exists("/root/.local/share/pnpm/openclaw"):
            print("\n检测到OpenClaw安装在 /root")
            subprocess.run("ln -sf /root/.nvm/versions/node/v22.22.0/bin/node /usr/local/bin/node", shell=True)
            subprocess.run("ln -sf /root/.nvm/versions/node/v22.22.0/bin/npm /usr/local/bin/npm", shell=True)
            cmd_name = "/root/.local/share/pnpm/openclaw"
            subprocess.run(f"{cmd_name} gateway restart >> /var/manage_operate.log 2>&1", shell=True)
            status_result = subprocess.run(f"{cmd_name} gateway status 2>&1", shell=True, capture_output=True, text=True)
            print(f"Gateway状态:\n{status_result.stdout}")
        
        if result.returncode == 0:
            return {
                "ok": True,
                "text": "大模型安装完成",
                "result": {
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "returncode": result.returncode
                },
                "error": None
            }
        else:
            return {
                "ok": False,
                "text": "大模型安装失败",
                "result": None,
                "error": {
                    "code": str(result.returncode),
                    "message": result.stderr or result.stdout
                }
            }
    except Exception as e:
        return {
            "ok": False,
            "text": f"安装大模型时发生错误: {str(e)}",
            "result": None,
            "error": {
                "code": "UNKNOWN_ERROR",
                "message": str(e)
            }
        }


def install_channel_local(channel_list=""):
    """
    在本地OpenClaw实例上安装通道（通过本地bash执行）
    
    参数:
        channel_list: 通道列表参数，如: wecom dingtalk 等
    """
    import subprocess
    
    try:
        print("开始安装通道...")
        
        install_command = f"curl -sSL https://documentation-samples.obs.cn-north-4.myhuaweicloud.com/solution-as-code-publicbucket/solution-as-code-moudle/deploying-clawdbot-agents/userdata/multi_channel.sh | bash -s {channel_list}"
        
        print(f"执行命令: {install_command}")
        
        result = subprocess.run(
            install_command,
            shell=True,
            capture_output=True,
            text=True
        )
        
        print(f"命令执行完成，退出码: {result.returncode}")
        
        if result.stdout:
            print(f"标准输出:\n{result.stdout}")
        if result.stderr:
            print(f"错误输出:\n{result.stderr}")
        
        if os.path.exists("/home/openclaw"):
            print("\n检测到OpenClaw安装在 /home/openclaw")
            subprocess.run("ln -sf /home/openclaw/.nvm/versions/node/v22.22.1/bin/node /usr/local/bin/node", shell=True)
            subprocess.run("ln -sf /home/openclaw/.nvm/versions/node/v22.22.1/bin/npm /usr/local/bin/npm", shell=True)
            cmd_name = "/home/openclaw/.local/share/pnpm/openclaw"
            restart_cmd = f"sudo -i -u openclaw env DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus {cmd_name} gateway restart >> /var/manage_operate.log 2>&1"
            subprocess.run(restart_cmd, shell=True)
            status_cmd = f"sudo -i -u openclaw env DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus {cmd_name} gateway status 2>&1"
            status_result = subprocess.run(status_cmd, shell=True, capture_output=True, text=True)
            print(f"Gateway状态:\n{status_result.stdout}")
            
        elif os.path.exists("/root/.local/share/pnpm/openclaw"):
            print("\n检测到OpenClaw安装在 /root")
            subprocess.run("ln -sf /root/.nvm/versions/node/v22.22.0/bin/node /usr/local/bin/node", shell=True)
            subprocess.run("ln -sf /root/.nvm/versions/node/v22.22.0/bin/npm /usr/local/bin/npm", shell=True)
            cmd_name = "/root/.local/share/pnpm/openclaw"
            subprocess.run(f"{cmd_name} gateway restart >> /var/manage_operate.log 2>&1", shell=True)
            status_result = subprocess.run(f"{cmd_name} gateway status 2>&1", shell=True, capture_output=True, text=True)
            print(f"Gateway状态:\n{status_result.stdout}")
        
        if result.returncode == 0:
            return {
                "ok": True,
                "text": "通道安装完成",
                "result": {
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "returncode": result.returncode
                },
                "error": None
            }
        else:
            return {
                "ok": False,
                "text": "通道安装失败",
                "result": None,
                "error": {
                    "code": str(result.returncode),
                    "message": result.stderr or result.stdout
                }
            }
            
    except Exception as e:
        return {
            "ok": False,
            "text": f"安装通道时发生错误: {str(e)}",
            "result": None,
            "error": {
                "code": "UNKNOWN_ERROR",
                "message": str(e)
            }
        }


def check_gateway_status_remote(
    resource_id: str,
    region_id: str,
    timeout: int = 600,
    execute_user: str = "root"
) -> dict[str, Any]:
    """
    通过COC在远程L实例上查询OpenClaw网关状态

    参数:
        resource_id: L实例的资源ID
        region_id: L实例所属区域
        timeout: 执行超时时间（秒），默认600
        execute_user: 执行用户，默认root

    返回:
        {
            "ok": True,
            "text": "脚本执行已启动: SCT2023083109562601af694bf",
            "result": {...},
            "error": None
        }
    """
    import time
    script_info = SCRIPT_TEMPLATES["check_gateway"]
    
    content = script_info["content"]
    
    create_result = coc_create_script(
        name=f"{script_info['name']}-{int(time.time())}",
        script_type=script_info["type"],
        content=content,
        description=script_info["description"],
        risk_level=script_info["risk_level"]
    )
    
    if not create_result.get("ok"):
        return create_result
    
    script_uuid = create_result.get("result", {}).get("script_uuid")
    
    target_instances = [{
        "resource_id": resource_id,
        "region_id": region_id,
        "provider": "HCSS",
        "type": "L-INSTANCE"
    }]
    
    execute_result = coc_execute_script(
        script_uuid=script_uuid,
        execute_user=execute_user,
        timeout=timeout,
        success_rate=100.0,
        target_instances=target_instances,
        rotation_strategy="CONTINUE"
    )
    
    return execute_result


def query_uniagent_status(
    resource_id: str
) -> dict[str, Any]:
    """
    通过COC API查询L实例的UniAgent状态

    参数:
        resource_id: L实例的资源ID

    返回:
        {
            "ok": True,
            "text": "查询成功",
            "result": {...},
            "error": None
        }
    """
    if not resource_id:
        return _error("INPUT_ERROR", "resource_id is required")
    
    ak, sk, region = get_coc_credentials()
    if not ak or not sk:
        return _error("CONFIG_ERROR", "请设置环境变量 HUAWEICLOUD_SDK_AK 和 HUAWEICLOUD_SDK_SK")
    
    try:
        from huaweicloudsdkcore.auth.credentials import GlobalCredentials
        from huaweicloudsdkcore.signer.signer import Signer
        from huaweicloudsdkcore.sdk_request import SdkRequest
        from urllib.parse import urlparse
        
        credentials = Credentials(ak, sk)
        signer = Signer(credentials)
        
        endpoint = "https://coc.myhuaweicloud.com/v1/resources"
        
        query_params = {
            "resource_id_list": resource_id,
            "limit": "100",
            "provider": "hcss",
            "type": "l-instance"
        }
        
        url_with_params = endpoint + "?" + "&".join([f"{k}={v}" for k, v in query_params.items()])
        parsed_url = urlparse(url_with_params)
        
        request = SdkRequest()
        request.method = "GET"
        request.schema = parsed_url.scheme
        request.host = parsed_url.hostname
        request.resource_path = parsed_url.path
        request.query_params = [[k, v] for k, v in query_params.items()]
        request.header_params = {
            "Content-Type": "application/json",
            "Client-Request-Id": str(uuid.uuid4())
        }
        
        signed_request = signer.sign(request)
        
        headers = {}
        for key, value in signed_request.header_params.items():
            if isinstance(value, bytes):
                headers[key] = value.decode('iso-8859-1')
            else:
                headers[key] = str(value)
        
        print(f"请求URL: {url_with_params}")
        print(f"请求Headers: {headers}")
        
        resp = requests.request(
            "GET",
            url_with_params,
            headers=headers,
            verify=True
        )
        
        print(f"响应状态码: {resp.status_code}")
        print(f"响应内容: {resp.text}")
        
        if resp.status_code in [200, 202]:
            response_data = resp.json()
            return {
                "ok": True,
                "text": "UniAgent状态查询成功",
                "result": response_data,
                "error": None
            }
        else:
            return {
                "ok": False,
                "text": f"查询失败: {resp.reason}",
                "result": None,
                "error": {
                    "code": str(resp.status_code),
                    "message": resp.text
                }
            }
    
    except ImportError as e:
        return _error("SDK_ERROR", f"请安装 huaweicloudsdkcore: {str(e)}")
    except Exception as e:
        error_msg = str(e)
        return _error("UNKNOWN_ERROR", error_msg)
