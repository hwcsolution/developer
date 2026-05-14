---
name: huawei_cloud_openclaw_one_click_deployment_lite
description: >-
  One-click deployment of OpenClaw on Huawei Cloud Flexus L Instance (Lite Version).
  Creates L instances with optimized configurations for OpenClaw deployment.
  Also supports adding large models and channels to existing OpenClaw instances via COC.
  Web UI access requires manual configuration via Huawei Cloud Console.
  Trigger keywords: OpenClaw deployment, one-click deployment, Flexus L Instance, model installation, channel installation;
  OpenClaw部署, 一键部署, Flexus L实例, 模型安装, 通道安装.
---

# Huawei Cloud Flexus L Instance OpenClaw One-Click Deployment Skill (Lite Version)

## When to Use This Skill

**Trigger Keywords (Routing)**: The Chinese and English trigger keywords are listed in the YAML `description` field above.

**Use this skill for**:

- **One-click deployment**: Deploy OpenClaw AI Agent Platform on Huawei Cloud Flexus L Instance
- **Model management**: Install large models on existing OpenClaw instances via COC (with automatic prerequisite checks)
- **Channel management**: Install channels (WeCom, Feishu, DingTalk, QQ) on existing OpenClaw instances via COC (with automatic prerequisite checks)
- **Web UI access**: Requires manual configuration via Huawei Cloud Console

This skill provides a complete workflow for managing OpenClaw instances, from initial deployment to post-deployment configuration. Prerequisite checks (gateway and UniAgent status) are automatically performed before model/channel installation.

## Installation

### Install Dependencies

```bash
pip install -r requirements.txt
```

**Installation Notes**:
- Installation may take a few minutes, please be patient
- After successful installation, you can call Python code in the `scripts` directory for script creation and execution
- Use the following command to install the SDK (using Tsinghua source mirror in China):
  ```bash
  pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
  ```

**Installation Verification**:
```bash
python -c "from huaweicloudsdkcore.signer.signer import Signer; print('SDK installed successfully!')"
```

> **Important Notes**:
> 1. The Python files in the `scripts` directory already implement all the functionality. **Do not create additional py files**.
> 2. **Do not modify** the script files under `c:\soft\work\openclaw\skills\openclaw-one-click-deployment-lite\scripts`.
> 3. `https://hcss.cn-north-4.myhuaweicloud.com/` is just a fixed request host for creating OpenClaw instances, and has nothing to do with COC (Cloud Operations Center).
> 4. Please follow the provided code and documentation directly, no need to refer to Huawei Cloud official API documentation.

## How to Use This Skill

### Basic Usage

```bash
# Step 1: Deploy OpenClaw instance
python scripts/caller.py deploy --name my-openclaw --region cn-north-4

# Step 2: Install models (after deployment)
python scripts/caller.py maas --resource-id <instance_id> --region-id <region_id> --model-params <json>

# Step 3: Install channels (after deployment)
python scripts/caller.py channel --resource-id <instance_id> --region-id <region_id> --channel-list <json>
```

### Web UI Access

Web UI access requires manual security group configuration via Huawei Cloud Console:

1. Log in to Huawei Cloud Flexus Application Server L Instance Console
   - 🔗 Console URL: https://console.huaweicloud.com/smb/?/resource/list

2. Find your OpenClaw instance in the instance list

3. Click the instance name to enter the details page

4. Find "Security" or "Network" options in the left menu

5. Configure security group rules to open port 18789

**Access URL**: `http://<public_ip>:18789`

**Security Warning**: Enabling the port exposes the OpenClaw Web interface. Please assess security risks before enabling. It is recommended to enable only temporarily when needed and disable after use.

### Interactive vs Non-Interactive Mode

The skill supports two modes:

| Mode | Description | Usage |
|------|-------------|-------|
| **Interactive** | Prompts user for required parameters | `python scripts/caller.py maas` |
| **Non-Interactive** | All parameters via command line | `python scripts/caller.py maas --non-interactive ...` |

### Commands

#### 1. deploy - Deploy OpenClaw Instance

Deploy a new OpenClaw AI Agent Platform instance on Huawei Cloud Flexus L Instance with optimized configurations.

```bash
python scripts/caller.py deploy --name my-openclaw --region cn-north-4
```

| Parameter | Description | Required | Default |
|-----------|-------------|----------|---------|
| --name | Instance name | No | openclaw-{timestamp} |
| --region | Region ID | No | cn-north-4 |

#### 2. maas - Install Large Models on Existing OpenClaw Instance

Install large models on a deployed OpenClaw instance using Huawei Cloud COC (Cloud Operations Center) for script execution.

```bash
# Interactive mode (will prompt for parameters)
python scripts/caller.py maas

# Non-interactive mode (all parameters on command line)
python scripts/caller.py maas --resource-id <instance_id> --region-id <region_id> --model-params <json> --non-interactive
```

| Parameter | Description | Required (Non-interactive) | Default (Interactive) |
|-----------|-------------|----------------------------|------------------------|
| --resource-id | L Instance Resource ID | Yes | Prompted |
| --region-id | Region ID | Yes | Prompted |
| --model-params | Model parameters, JSON string format | Prompted | - |
| --timeout | Execution timeout in seconds | No | 600 |
| --execute-user | Execution user | No | root |
| --non-interactive | Run without interactive prompts | No | false |

**JSON Format Auto-Fix:**
The command automatically fixes JSON format by adding missing double quotes:
- Input: `{provider:huawei,api_key:sk-xxx}`
- Fixed: `{"provider": "huawei", "api_key": "sk-xxx"}`

**Parameter Validation:**
- Validates required fields: `provider`, `api_key`, `model_ids`
- `model_ids` must be a non-empty array
- Extra fields will be warned and ignored

**MaaS Model Reference Parameters:**
```json
{"provider":"huawei","api_key":"maasmaasmaasmaasmaasmaas","model_ids":["deepseek-v3.2","qwen3-235b-a22b","DeepSeek-V3-MT-A3","Kimi-K2","glm-5","DeepSeek-V3","kimi-k2.6","deepseek-r1-250528","glm-5.1","qwen3-coder-480b-a35b-instruct","longcat-flash-chat","deepseek-v4-flash"]}
```

**Custom Model Reference Parameters:**
```json
{"provider":"https://api.openai.com/v1","model_ids":["gpt-5.2"],"api_key":"your_api_key"}
```

**Important Notes:**
- Custom models only support OpenAI compatible API addresses, e.g.: `https://api.openai.com/v1`
- Please obtain the API address from your model provider
- Reference: [Custom Model Configuration](https://support.huaweicloud.com/bestpractice-flexusl/flexusl_bp_0006.html)

#### 3. channel - Install Channels on Existing OpenClaw Instance

Install messaging channels on a deployed OpenClaw instance using Huawei Cloud COC (Cloud Operations Center) for script execution.

```bash
# Interactive mode (will prompt for parameters)
python scripts/caller.py channel

# Non-interactive mode (all parameters on command line)
python scripts/caller.py channel --resource-id <instance_id> --region-id <region_id> --channel-list <json> --non-interactive
```

| Parameter | Description | Required (Non-interactive) | Default (Interactive) |
|-----------|-------------|----------------------------|------------------------|
| --resource-id | L Instance Resource ID | Yes | Prompted |
| --region-id | Region ID | Yes | Prompted |
| --channel-list | Channel configuration, JSON array string format | Prompted | - |
| --timeout | Execution timeout in seconds | No | 600 |
| --execute-user | Execution user | No | root |
| --non-interactive | Run without interactive prompts | No | false |

**JSON Format Auto-Fix:**
The command automatically fixes JSON format by adding missing double quotes:
- Input: `[{channel:wecom,account_id:bot-xxx}]`
- Fixed: `{"channel": "wecom", "account_id": "bot-xxx"}`

**Parameter Description:**
- When adding bots, parameters are fixed. Only the following five required fields are supported: `channel`, `account_id`, `bot_name`, `id`, `secret`
- Valid channel types: `wecom` (WeCom), `feishu`, `dingtalk`, `qqbot`
- Extra fields will be warned and ignored. Do not add other additional parameters

**WeCom Channel Reference Parameters:**
```json
[{"channel":"wecom","account_id":"bot-t564","bot_name":"bot-t564","id":"1111111","secret":"11111111"}]
```

**Feishu Channel Reference Parameters:**
```json
[{"channel":"feishu","account_id":"bot-wm1m","bot_name":"bot-wm1m","id":"2222222","secret":"2222222222"}]
```

**DingTalk Channel Reference Parameters:**
```json
[{"channel":"dingtalk","account_id":"bot-9759","bot_name":"bot-9759","id":"33333","secret":"333333"}]
```

**QQ Channel Reference Parameters:**
```json
[{"channel":"qqbot","account_id":"bot-i17d","bot_name":"bot-i17d","id":"4444444","secret":"44444444444444444"}]
```

**Bot Quantity Limits:**
- OpenClaw supports a maximum of **10 bots**
- WeCom and QQ bots are limited to **1 each**
- Other channels (Feishu, DingTalk, etc.) have no quantity limits

### Default Configuration

- **Image**: OpenClaw 2026.1.30
- **Plan Spec**: Auto-selected based on region (hf.small.1.linux for Beijing/Shanghai/Guangzhou, ahf.small.1.linux for Guiyang)
- **Charging Mode**: prePaid (monthly subscription)
- **EVS Disk**: 50GB
- **CBR Backup**: 50GB
- **HSS Host Security**: Enabled

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| HUAWEICLOUD_SDK_AK | Huawei Cloud Access Key | Yes |
| HUAWEICLOUD_SDK_SK | Huawei Cloud Secret Key | Yes |
| HUAWEICLOUD_REGION | Region ID | No |

> **Project ID Auto-Obtain**: When creating an OpenClaw L Instance, the system **automatically calls the Huawei Cloud IAM API** based on the user-specified region to obtain the corresponding Project ID, and adds it to the request header `X-Project-Id`. The Project ID is automatically matched with the target region to ensure the request is sent to the correct project. Users do not need to manually configure the Project ID.
> 
> > **Important Clarification**: Huawei Cloud AK/SK are **global credentials** and are not bound to specific regions. The same AK/SK can be used to access resources in all Huawei Cloud regions. There is no need to create separate AK/SK for each region. Access to different regions is distinguished by **Project ID**, which the system automatically obtains based on the target region.

### Supported Regions

OpenClaw deployment supports the following four regions:

| Region ID | Region Name |
|-----------|-------------|
| cn-north-4 | China North-Beijing-4 (default) |
| cn-east-3 | China East-Shanghai-1 |
| cn-south-1 | China South-Guangzhou |
| cn-southwest-2 | China Southwest-Guiyang-1 |

> **Important Note**: When creating an OpenClaw L Instance, **there is no need to dynamically set the endpoint based on the target region**. Requests are sent to the fixed endpoint `hcss.cn-north-4.myhuaweicloud.com`. The region parameter is only used to select different instance specifications:
> - Guiyang region (`cn-southwest-2`) uses spec `ahf.small.1.linux`
> - Other regions (Beijing/Shanghai/Guangzhou) use spec `hf.small.1.linux`
> 
> **Status Code Notes**: When creating instances or querying status, the following status codes all indicate success:
> - `200`: Request successful, returns complete data
> - `201`: Resource created successfully
> - `202`: Request accepted, processing asynchronously (also a success status)
> 
> **Region Selection Note**: When creating an OpenClaw L Instance, the **user-specified region will be strictly used** for deployment. If the user specifies a region via the `--region` parameter, the instance will be created in that region; if no region parameter is specified, the default region `cn-north-4` will be used.
> 
> > **Instance Creation Guarantee**: The system will only create **one** OpenClaw L instance in the **single region** specified (or default) by the user. It will not create instances in other regions without permission, nor will it create multiple instances. A configuration preview will be displayed for user confirmation before deployment begins.

### Region Concept Explanation

COC involves two different region concepts that must be clearly distinguished:

#### 1. COC Service Region (Environment Variable `HUAWEICLOUD_REGION`)

**This is the region where the COC API service itself is located, i.e., which regional COC service endpoint to connect to when calling the API.**

**The regions supported by the COC service are dynamically determined by the SDK**. Currently supported regions include:

| Region ID | Region Name |
|-----------|-------------|
| cn-north-4 | China North-Beijing-4 (default) |
| ap-southeast-3 | Asia Pacific-Singapore |
| eu-west-101 | Europe-Frankfurt |

> **Note**: The COC service region must be one of the regions supported by the SDK. The valid region list is dynamically obtained from the SDK and does not require manual configuration.

---

#### 2. Target Instance Region (`region_id` specified when executing the script)

**This is the region where the target L instance is located, i.e., to which regional host the script will be executed.**

**Target instances can be located in any Huawei Cloud global region:**

**Mainland China Regions**:
| Region ID | Region Name |
|-----------|-------------|
| cn-north-4 | China North-Beijing-4 |
| cn-north-9 | China North-Ulanqab-1 |
| cn-east-3 | China East-Shanghai-1 |
| cn-south-1 | China South-Guangzhou |
| cn-south-4 | China South-Guangzhou-Friendly User Environment |
| cn-southwest-2 | China Southwest-Guiyang-1 |
| cn-east-5 | China East-Qingdao |
| cn-east-4 | China East-2 |
| cn-north-11 | China North-Ulanqab-201 |
| cn-north-12 | China North-Ulanqab-202 |

**Outside Mainland China Regions**:
| Region ID | Region Name |
|-----------|-------------|
| ap-southeast-1 | China-Hong Kong |
| ap-southeast-2 | Asia Pacific-Bangkok |
| ap-southeast-3 | Asia Pacific-Singapore |
| ap-southeast-4 | Asia Pacific-Jakarta |
| ap-southeast-5 | Asia Pacific-Manila |
| af-south-1 | Africa-Johannesburg |
| af-north-1 | Africa-Cairo |
| la-north-2 | Latin America-Mexico City-2 |
| sa-brazil-1 | Latin America-Sao Paulo-1 |
| la-south-2 | Latin America-Santiago |
| tr-west-1 | Turkey-Istanbul |
| me-east-1 | Middle East-Riyadh |

---

> **Tip**: When entering regions interactively, you can input either the region ID (e.g., `cn-north-4`) or the Chinese name (e.g., `华北-北京四`).

> **Important**: The COC service region and the target instance region can be different. For example: The COC service region is `cn-north-4`, but scripts can be executed on L instances located in `ap-southeast-1` (Hong Kong).

## Code Structure

The skill follows a modular architecture for better maintainability:

```
scripts/
├── caller.py          # Main entry point - command line argument parsing
├── lib.py             # Core library - L instance creation, COC operations
├── utils.py           # Utility functions - input prompts, credential setup
├── deploy.py          # Deployment module - OpenClaw instance creation
├── models.py          # Model module - remote model installation via COC (with prereq checks)
├── channels.py        # Channel module - remote channel installation via COC (with prereq checks)
├── gateway.py         # Gateway module - gateway status check (used by prereq checks)
└── uniagent.py        # UniAgent module - UniAgent status check (used by prereq checks)
```

### File Responsibilities

| File | Description | Key Functions |
|------|-------------|---------------|
| **caller.py** | Main CLI entry point | Argument parsing, command routing, Web UI instructions |
| **lib.py** | Core business logic | Instance creation, COC script management |
| **utils.py** | Shared utilities | User prompts, credential setup, region info |
| **deploy.py** | Deployment commands | `do_deploy_openclaw()` |
| **models.py** | Model installation (remote) | `do_install_maas()`, `_check_prerequisites()` |
| **channels.py** | Channel installation (remote) | `do_install_channel()`, `_check_prerequisites()` |
| **gateway.py** | Gateway status check | `do_check_gateway()` (used by prereq checks) |
| **uniagent.py** | UniAgent status check | `do_check_uniagent()` (used by prereq checks) |

## Test the Skill

### Prerequisites

For deployment:
- Huawei Cloud account with proper permissions
- Valid AK/SK credentials

For model/channel installation:
- **resource-id**: L Instance Resource ID (from Huawei Cloud Console)
- **region-id**: Region ID where the instance is located
- Existing OpenClaw instance deployed

### Environment Variables

Before executing remote operations, set up Huawei Cloud credentials:

```bash
# Linux/Mac
export HUAWEICLOUD_SDK_AK="your_access_key"
export HUAWEICLOUD_SDK_SK="your_secret_key"

# Windows PowerShell
$env:HUAWEICLOUD_SDK_AK="your_access_key"
$env:HUAWEICLOUD_SDK_SK="your_secret_key"
```

### Step 1: Deploy OpenClaw Instance
```bash
python scripts/caller.py deploy --name test-openclaw --region cn-north-4
```

### Step 2: Install Large Models via COC
```bash
# Interactive mode - will prompt for parameters
python scripts/caller.py maas

# Non-interactive mode - all parameters via command line
python scripts/caller.py maas --resource-id <your_instance_id> --region-id cn-north-4 --model-params '{"provider":"huawei","api_key":"your_api_key","model_ids":["model1"]}' --non-interactive
```

### Step 3: Install Channels via COC
```bash
# Interactive mode - will prompt for parameters
python scripts/caller.py channel

# Non-interactive mode - all parameters via command line
python scripts/caller.py channel --resource-id <your_instance_id> --region-id cn-north-4 --channel-list '[{"channel":"wecom","account_id":"bot-xxx","bot_name":"bot-xxx","id":"xxx","secret":"xxx"}]' --non-interactive
```

### Step 4: Enable Web UI Access Manually
Please refer to the "Web UI Access" section to configure security group rules via Huawei Cloud Console.

### Complete Workflow
```
1. Deploy → Get instance_id → 2. Install Models → 3. Install Channels → 4. Manual Web UI Enable via Console → Done
```

## Feature Summary

| Feature | Description | Status |
|---------|-------------|--------|
| **One-Click Deployment** | Deploy OpenClaw on Flexus L Instance | ✅ |
| **Model Installation** | Add large models to existing instances (with prereq checks) | ✅ |
| **Channel Installation** | Add messaging channels to existing instances (with prereq checks) | ✅ |
| **Web UI Access** | Requires manual security group configuration via console | ✅ |
| **Prerequisite Checks** | Automatic gateway and UniAgent status checks before installation | ✅ |
| **JSON Auto-Fix** | Automatically fix missing quotes in JSON | ✅ |
| **Parameter Validation** | Validate required fields before execution | ✅ |
| **Interactive Mode** | Step-by-step parameter prompts | ✅ |
| **Non-Interactive Mode** | Scriptable command line operations | ✅ |
