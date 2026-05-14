---
name: huawei_cloud_openclaw_one_click_deployment_lite
description: >-
  一键部署OpenClaw到华为云Flexus L实例（简化版）。使用优化配置创建OpenClaw专用L实例。
  同时支持通过COC在已部署的OpenClaw实例上添加大模型和通道。
  Web UI访问需手动到华为云控制台开启。
  触发关键词: OpenClaw部署, 一键部署, Flexus L实例, 模型安装, 通道安装;
  OpenClaw deployment, one-click deployment, Flexus L Instance, model installation, channel installation.
---

# 华为云Flexus L实例OpenClaw一键部署技能（简化版）

## 何时使用此技能

**触发关键词 (路由)**: OpenClaw部署, 一键部署, Flexus L实例, 模型安装, 通道安装;
  OpenClaw deployment, one-click deployment, Flexus L Instance, model installation, channel installation.

**使用此技能**:

- 一键部署 OpenClaw AI Agent 平台到华为云 Flexus L 实例
- 通过COC在远程L实例上安装大模型（安装前自动检查网关和UniAgent状态）
- 通过COC在远程L实例上安装通道（安装前自动检查网关和UniAgent状态）
- Web UI访问需手动到华为云控制台开启

## 安装

### 安装依赖

```bash
pip install -r requirements.txt
```

**安装说明**：
- 安装过程可能需要几分钟，请耐心等待
- 安装成功后，才能调用 `scripts` 目录中的 Python 代码进行脚本创建和执行
- 使用以下命令安装SDK（使用国内清华源镜像）：
  ```bash
  pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
  ```

**安装完成验证**：
```bash
python -c "from huaweicloudsdkcore.signer.signer import Signer; print('SDK安装成功!')"
```

> **重要提示**：
> 1. `scripts` 目录下的 Python 文件已经实现了所有功能，**请勿额外创建其他 py 文件**。
> 2. **请勿修改** `c:\soft\work\openclaw\skills\openclaw-one-click-deployment-lite\scripts` 目录下的脚本文件。
> 3. `https://hcss.cn-north-4.myhuaweicloud.com/` 只是调用创建 OpenClaw 的固定请求 host，与 COC（云运维中心）无关。
> 4. 请直接根据提供的代码和说明文档操作，无需查看华为云官方 API 文档。

## 如何使用此技能

### 基本用法

```bash
# 步骤1：部署OpenClaw实例
python scripts/caller.py deploy --name my-openclaw --region cn-north-4

# 步骤2：安装模型（部署后）
python scripts/caller.py maas --resource-id <instance_id> --region-id <region_id> --model-params <json>

# 步骤3：安装通道（部署后）
python scripts/caller.py channel --resource-id <instance_id> --region-id <region_id> --channel-list <json>
```

### Web UI访问

Web UI访问需手动到华为云控制台配置安全组规则：

1. 登录华为云 Flexus 应用服务器 L 实例控制台
   - 🔗 控制台链接: https://console.huaweicloud.com/smb/?/resource/list

2. 在实例列表中找到您的 OpenClaw 实例

3. 点击实例名称进入详情页

4. 在左侧菜单中找到「安全」或「网络」相关选项

5. 配置安全组规则，开放端口 18789

**访问地址**: `http://<实例公网IP>:18789`

**安全风险提示**：开启端口后OpenClaw Web界面可访问，请评估安全风险后确定开启。建议仅在访问时临时开启，用完即关。

### 交互式与非交互式模式

该技能支持两种模式：

| 模式 | 说明 | 用法 |
|------|------|------|
| **交互式** | 逐步提示用户输入参数 | `python scripts/caller.py maas` |
| **非交互式** | 所有参数通过命令行提供 | `python scripts/caller.py maas --non-interactive ...` |

### 命令说明

#### 1. deploy - 部署OpenClaw实例

```bash
python scripts/caller.py deploy --name my-openclaw --region cn-north-4
```

| 参数 | 描述 | 必填 | 默认值 |
|-----------|-------------|----------|---------|
| --name | 实例名称 | 否 | openclaw-{timestamp} |
| --region | 区域ID | 否 | cn-north-4 |

#### 2. maas - 通过COC在远程L实例上安装大模型

该命令使用华为云COC（云运维中心）在远程L实例上安装大模型。

```bash
# 交互式模式（会逐步提示参数）
python scripts/caller.py maas

# 非交互式模式（所有参数通过命令行）
python scripts/caller.py maas --resource-id <instance_id> --region-id <region_id> --model-params <json> --non-interactive
```

| 参数 | 描述 | 非交互式必填 | 交互式默认值 |
|-----------|-------------|-------------|-------------|
| --resource-id | L实例资源ID | 是 | 提示输入 |
| --region-id | 区域ID | 是 | 提示输入 |
| --model-params | 模型参数，JSON字符串格式 | 提示输入 | - |
| --timeout | 执行超时时间（秒） | 否 | 600 |
| --execute-user | 执行用户 | 否 | root |
| --non-interactive | 非交互式模式运行 | 否 | false |

**JSON格式自动修复：**
命令自动为缺失引号的键和值添加双引号：
- 输入：`{provider:huawei,api_key:sk-xxx}`
- 修复后：`{"provider": "huawei", "api_key": "sk-xxx"}`

**参数验证：**
- 验证必填字段：`provider`、`api_key`、`model_ids`
- `model_ids` 必须是非空数组
- 多余字段会发出警告并被忽略

**MaaS模型参考参数：**
```json
{"provider":"huawei","api_key":"maasmaasmaasmaasmaasmaas","model_ids":["deepseek-v3.2","qwen3-235b-a22b","DeepSeek-V3-MT-A3","Kimi-K2","glm-5","DeepSeek-V3","kimi-k2.6","deepseek-r1-250528","glm-5.1","qwen3-coder-480b-a35b-instruct","longcat-flash-chat","deepseek-v4-flash"]}
```

**自定义模型参考参数：**
```json
{"provider":"https://api.openai.com/v1","model_ids":["gpt-5.2"],"api_key":"your_api_key"}
```

**重要说明：**
- 自定义模型仅支持OpenAI兼容协议的API地址，例如：`https://api.openai.com/v1`
- 请向模型供应商获取API地址
- 参考文档：[自定义模型配置](https://support.huaweicloud.com/bestpractice-flexusl/flexusl_bp_0006.html)

#### 3. channel - 通过COC在远程L实例上安装通道

该命令使用华为云COC（云运维中心）在远程L实例上安装通道。

```bash
# 交互式模式（会逐步提示参数）
python scripts/caller.py channel

# 非交互式模式（所有参数通过命令行）
python scripts/caller.py channel --resource-id <instance_id> --region-id <region_id> --channel-list <json> --non-interactive
```

| 参数 | 描述 | 非交互式必填 | 交互式默认值 |
|-----------|-------------|-------------|-------------|
| --resource-id | L实例资源ID | 是 | 提示输入 |
| --region-id | 区域ID | 是 | 提示输入 |
| --channel-list | 通道配置，JSON数组字符串格式 | 提示输入 | - |
| --timeout | 执行超时时间（秒） | 否 | 600 |
| --execute-user | 执行用户 | 否 | root |
| --non-interactive | 非交互式模式运行 | 否 | false |

**JSON格式自动修复：**
命令自动为缺失引号的键和值添加双引号：
- 输入：`[{channel:wecom,account_id:bot-xxx}]`
- 修复后：`[{"channel": "wecom", "account_id": "bot-xxx"}]`

**参数说明：**
- 添加机器人时，参数是固定的，只有以下五个必填字段：`channel`、`account_id`、`bot_name`、`id`、`secret`
- 合法的channel类型：`wecom`（企业微信）、`feishu`（飞书）、`dingtalk`（钉钉）、`qqbot`（QQ）
- 多余字段会发出警告并被忽略，请勿添加其他额外参数

**企业微信(WeCom)通道参考参数：**
```json
[{"channel":"wecom","account_id":"bot-t564","bot_name":"bot-t564","id":"1111111","secret":"11111111"}]
```

**飞书(Feishu)通道参考参数：**
```json
[{"channel":"feishu","account_id":"bot-wm1m","bot_name":"bot-wm1m","id":"2222222","secret":"2222222222"}]
```

**钉钉(DingTalk)通道参考参数：**
```json
[{"channel":"dingtalk","account_id":"bot-9759","bot_name":"bot-9759","id":"33333","secret":"333333"}]
```

**QQ通道参考参数：**
```json
[{"channel":"qqbot","account_id":"bot-i17d","bot_name":"bot-i17d","id":"4444444","secret":"44444444444444444"}]
```

**机器人数量限制说明：**
- OpenClaw最多支持 **10个机器人**
- 企业微信(WeCom)和QQ机器人各限 **1个**
- 其他通道（飞书、钉钉等）不限数量

### 默认配置

- **镜像**: OpenClaw 2026.1.30
- **规格**: 根据区域自动选择（北京/上海/广州使用 hf.small.1.linux，贵阳使用 ahf.small.1.linux）
- **计费方式**: 包年包月（月付）(prePaid)
- **EVS磁盘**: 50GB
- **CBR备份**: 50GB
- **HSS主机安全**: 开启

### 环境变量

| 变量 | 描述 | 必填 |
|----------|-------------|----------|
| HUAWEICLOUD_SDK_AK | 华为云访问密钥 | 是 |
| HUAWEICLOUD_SDK_SK | 华为云安全密钥 | 是 |
| HUAWEICLOUD_REGION | 区域ID | 否 |

> **Project ID 自动获取说明**：创建 OpenClaw L 实例时，系统会根据用户指定的区域**自动调用华为云 IAM API** 获取对应的 Project ID，并将其添加到请求头 `X-Project-Id` 中。Project ID 会与目标区域自动匹配，确保请求发送到正确的项目。用户无需手动配置 Project ID。
> 
> > **重要澄清**：华为云 AK/SK 是**全局凭证**，并不绑定到特定区域。同一个 AK/SK 可以用于访问华为云所有区域的资源，无需为每个区域单独创建 AK/SK。不同区域的访问通过 **Project ID** 来区分，系统会自动根据目标区域获取对应的 Project ID。

### 支持的区域

OpenClaw部署支持以下四个区域：

| 区域ID | 区域名称 |
|-----------|-------------|
| cn-north-4 | 华北-北京四（默认） |
| cn-east-3 | 华东-上海一 |
| cn-south-1 | 华南-广州 |
| cn-southwest-2 | 西南-贵阳一 |

> **重要说明**：创建 OpenClaw L 实例时，**不需要根据目标区域动态设置 endpoint**，请求固定发送到 `hcss.cn-north-4.myhuaweicloud.com`。区域参数仅用于选择不同的实例规格：
> - 贵阳区域 (`cn-southwest-2`) 使用规格 `ahf.small.1.linux`
> - 其他区域（北京/上海/广州）使用规格 `hf.small.1.linux`
> 
> **状态码说明**：创建实例和查询状态时，以下状态码均表示成功：
> - `200`：请求成功，返回完整数据
> - `201`：资源创建成功
> - `202`：请求已接受，异步处理中（也是成功状态）
> 
> **区域选择说明**：创建 OpenClaw L 实例时，**将严格使用用户指定的区域**进行部署。如果用户通过 `--region` 参数指定了区域，则在该区域创建实例；如果未指定区域参数，才会使用默认区域 `cn-north-4`。
> 
> > **实例创建保证**：系统只会在用户指定（或默认）的**单个区域**创建**一个** OpenClaw L 实例，不会私自创建其他区域的实例，也不会创建多个实例。部署前会显示配置预览供用户确认，确认后才会执行创建操作。

### 区域概念说明

COC涉及两个不同的区域概念，请务必区分清楚：

#### 1. COC服务区域（环境变量 `HUAWEICLOUD_REGION`）

**这是COC API服务本身所在的区域，即调用API时连接到哪个区域的COC服务端点。**

**COC服务支持的区域由SDK动态决定**，当前SDK支持的区域包括：

| 区域简写 | 区域中文名称 |
|----------|--------------|
| cn-north-4 | 华北-北京四（默认） |
| ap-southeast-3 | 亚太-新加坡 |
| eu-west-101 | 欧洲-法兰克福 |

> **注意**：COC服务区域必须是SDK支持的区域之一。有效的区域列表会从SDK动态获取，无需手动配置。

---

#### 2. 目标实例区域（执行脚本时指定的 `region_id`）

**这是目标L实例所在的区域，即脚本要执行到哪个区域的主机上。**

**目标实例可以位于华为云全球任意区域：**

**中国大陆区域**：
| 区域简写 | 区域中文名称 |
|----------|--------------|
| cn-north-4 | 华北-北京四 |
| cn-north-9 | 华北-乌兰察布一 |
| cn-east-3 | 华东-上海一 |
| cn-south-1 | 华南-广州 |
| cn-south-4 | 华南-广州-友好用户环境 |
| cn-southwest-2 | 西南-贵阳一 |
| cn-east-5 | 华东-青岛 |
| cn-east-4 | 华东二 |
| cn-north-11 | 华北-乌兰察布二零一 |
| cn-north-12 | 华北-乌兰察布二零二 |

**中国大陆境外区域**：
| 区域简写 | 区域中文名称 |
|----------|--------------|
| ap-southeast-1 | 中国-香港 |
| ap-southeast-2 | 亚太-曼谷 |
| ap-southeast-3 | 亚太-新加坡 |
| ap-southeast-4 | 亚太-雅加达 |
| ap-southeast-5 | 亚太-马尼拉 |
| af-south-1 | 非洲-约翰内斯堡 |
| af-north-1 | 非洲-开罗 |
| la-north-2 | 拉美-墨西哥城二 |
| sa-brazil-1 | 拉美-圣保罗一 |
| la-south-2 | 拉美-圣地亚哥 |
| tr-west-1 | 土耳其-伊斯坦布尔 |
| me-east-1 | 中东-利雅得 |

---

> **提示**：交互式输入区域时，支持输入区域简写（如 `cn-north-4`）或中文名称（如 `华北-北京四`）

> **重要**：COC服务区域和目标实例区域可以不同。例如：COC服务区域选择 `cn-north-4`，但可以执行脚本到位于 `ap-southeast-1`（香港）的L实例。

## 代码结构

该技能采用模块化架构，便于后期维护：

```
scripts/
├── caller.py          # 主入口 - 命令行参数解析
├── lib.py             # 核心库 - L实例创建、COC操作
├── utils.py           # 工具函数 - 输入提示、凭证配置
├── deploy.py          # 部署模块 - OpenClaw实例创建
├── models.py          # 模型模块 - 远程COC安装大模型（含前置检查）
├── channels.py        # 通道模块 - 远程COC安装通道（含前置检查）
├── gateway.py         # 网关模块 - 网关状态查询（前置检查使用）
└── uniagent.py        # UniAgent模块 - UniAgent状态查询（前置检查使用）
```

### 文件职责

| 文件 | 描述 | 主要函数 |
|------|------|----------|
| **caller.py** | 主CLI入口 | 参数解析、命令路由、Web UI访问说明 |
| **lib.py** | 核心业务逻辑 | 实例创建、COC脚本管理 |
| **utils.py** | 共享工具函数 | 用户提示、凭证配置、区域信息 |
| **deploy.py** | 部署命令 | `do_deploy_openclaw()` |
| **models.py** | 模型安装（远程） | `do_install_maas()`, `_check_prerequisites()` |
| **channels.py** | 通道安装（远程） | `do_install_channel()`, `_check_prerequisites()` |
| **gateway.py** | 网关状态查询 | `do_check_gateway()`（仅供前置检查调用） |
| **uniagent.py** | UniAgent状态查询 | `do_check_uniagent()`（仅供前置检查调用） |

## 测试技能

### 前提条件

创建OpenClaw实例后，需要获取：
- **resource-id**: L实例资源ID（从华为云控制台获取）
- **region-id**: 实例所在区域

### 环境变量配置

在执行远程操作前，需要设置华为云凭证：

```bash
# Linux/Mac
export HUAWEICLOUD_SDK_AK="your_access_key"
export HUAWEICLOUD_SDK_SK="your_secret_key"

# Windows PowerShell
$env:HUAWEICLOUD_SDK_AK="your_access_key"
$env:HUAWEICLOUD_SDK_SK="your_secret_key"
```

### 步骤1：部署OpenClaw实例
```bash
python scripts/caller.py deploy --name test-openclaw --region cn-north-4
```

### 步骤2：通过COC安装大模型
```bash
# 交互式模式 - 会逐步提示参数
python scripts/caller.py maas

# 非交互式模式 - 所有参数通过命令行
python scripts/caller.py maas --resource-id <你的实例ID> --region-id cn-north-4 --model-params '{"provider":"huawei","api_key":"your_api_key","model_ids":["model1"]}' --non-interactive
```

### 步骤3：通过COC安装通道
```bash
# 交互式模式 - 会逐步提示参数
python scripts/caller.py channel

# 非交互式模式 - 所有参数通过命令行
python scripts/caller.py channel --resource-id <你的实例ID> --region-id cn-north-4 --channel-list '[{"channel":"wecom","account_id":"bot-xxx","bot_name":"bot-xxx","id":"xxx","secret":"xxx"}]' --non-interactive
```

### 步骤4：手动开启Web UI访问
请参考「Web UI访问」章节，到华为云控制台配置安全组规则。

### 完整工作流程
```
1. 部署实例 → 获取instance_id → 2. 安装模型 → 3. 安装通道 → 4. 手动到控制台开启Web UI → 完成
```

## 功能汇总

| 功能 | 描述 | 状态 |
|------|------|------|
| **一键部署** | 在Flexus L实例上部署OpenClaw | ✅ |
| **模型安装** | 在已部署实例上添加大模型（含前置状态检查） | ✅ |
| **通道安装** | 在已部署实例上添加消息通道（含前置状态检查） | ✅ |
| **Web UI访问** | 需手动到华为云控制台配置安全组规则开启 | ✅ |
| **前置条件检查** | 安装前自动检查网关和UniAgent状态 | ✅ |
| **JSON自动修复** | 自动修复JSON中缺失的引号 | ✅ |
| **参数验证** | 执行前验证必填字段 | ✅ |
| **交互式模式** | 逐步提示参数输入 | ✅ |
| **非交互式模式** | 支持脚本化命令行操作 | ✅ |
