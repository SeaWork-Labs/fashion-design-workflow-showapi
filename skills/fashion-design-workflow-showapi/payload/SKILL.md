---
name: fashion-design-workflow-showapi
description: 基于自然语言描述生成专业商业质感的时尚单品或模特展示预览图；适用于电商商品图制作、服装穿搭展示、时尚设计打样预览、商品详情页配图、商业时装摄影效果生成场景
dependency:
  python: []
---

# 电商-基于单品与模特设计元素生成预览图

## 任务目标
- 基于自然语言快速生成专业、完整、具有商业质感的时尚单品或模特展示图
- 具备合规校验、设计意图解析、提示词智能构建、图像生成与轮询取图能力
- 触发场景：电商商品预览图制作、服装穿搭展示、时尚设计打样、商品详情页配图、美妆穿搭内容创作

## 能力组成

### 能力流程描述
该技能采用「合规校验 → 提示词构建 → 启动生图 → 轮询取图」四阶段流水线架构，从自然语言输入到商业级设计图输出的完整链路如下：

1. **阶段一：合规校验优化（step_0_prompt_guardian）**
   对用户输入的原始设计需求进行内容合规校验与自动优化，识别并过滤违规、敏感内容，确保后续生图请求安全合规；校验通过后，标准化需求流转至下一阶段。

2. **阶段二：构建时尚单品设计提示词（step_1_build_prompt / fashion_design_prompt_builder）**
   基于自然语言提取用户的时尚单品设计意图，解析出单品分类与使用场景（detected_intent），提取核心设计关键词（keywords），并将用户描述与固定构图模板融合，构建强约束、专业完整的最终生图提示词（final_prompt）。

3. **阶段三：启动生图任务（step_2_generate_image）**
   将阶段二输出的最终提示词与用户指定的宽高比（aspect_ratio）提交至默认生图引擎，启动图像生成任务。

4. **阶段四：轮询生图任务状态（step_3_poll_image_status）**
   以 5 秒为间隔轮询生图任务状态，最长等待 1200 秒；当任务状态为 SUCCEEDED 时，输出生成的时尚单品或模特设计图 URL（generated_image_url）。

数据流转方式：用户输入（prompt 必填、aspect_ratio 选填）依次流经四个阶段，前一阶段的输出作为后一阶段的输入（校验结果 → 提示词构建器 → 生图引擎 → 轮询模块），最终聚合输出 keywords、final_prompt、detected_intent、generated_image_url 四类结果。全程异步执行，人机协作节点为：用户提交设计需求 → 系统异步处理 → 用户轮询获取结果并落地使用。

### 技能能力组成流程图

![技能能力组成流程图](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6aa8dab73c51f23f0c030c52/snapshot/flow_chart/159d8587f0.jpg?t=1789451792)

```mermaid
flowchart TD
    A["用户输入<br/>prompt 设计需求(必填)<br/>aspect_ratio 宽高比(选填,默认1:1)"] --> B["Step 0 合规校验优化<br/>prompt_guardian"]
    B --> C["Step 1 构建时尚单品设计提示词<br/>fashion_design_prompt_builder<br/>输出 keywords / detected_intent / final_prompt"]
    C --> D["Step 2 启动生图任务<br/>提交 final_prompt + aspect_ratio"]
    D --> E["Step 3 轮询生图任务状态<br/>间隔5秒 / 上限1200秒"]
    E -->|"task_status === SUCCEEDED"| F["最终输出<br/>keywords 关键词数组<br/>final_prompt 最终提示词<br/>detected_intent 解析意图<br/>generated_image_url 设计图URL"]
    E -->|"未完成,继续轮询"| E
```

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包
- 计费说明：预估单次调用 0.22 元，实际计费按输出内容消耗 token 多少有所浮动

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6aa8dab73c51f23f0c030c52"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现图片内容。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   梳理用户的时尚单品或模特设计需求，确认图像宽高比（选填，默认 1:1，可选 1:1、3:4、4:3、16:9、9:16）。注意：一次仅限设计一个单品（成对产品视为一个）。

2. **异步提交生成任务**
   调用脚本异步执行设计图生成任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --prompt "气质亚裔女模特，盘发，优雅站姿，侧逆光，缎面礼服穿搭，商业时装摄影，光影细腻，突出服饰光泽与剪裁" --aspect-ratio 3:4 --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```

4. **等待结果完成**
   必须轮询直到完成。

5. **结果解析与落地应用**
   提取 keywords（设计关键词）、detected_intent（解析意图）、final_prompt（最终提示词）与 generated_image_url（设计图URL），将设计图用于电商主图、详情页配图或设计打样预览；如需调整，可基于 final_prompt 微调描述后重新生成。

6. **生成html页面**
   生成一个简单的html页面来融合返回的主要信息，特别是图片。

## 使用示例
### 示例1：电商商品主图生成
- 输入：白色极简风女士手提包，悬浮展示，柔光棚拍，突出皮质纹理与金属配件细节
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：单品设计关键词 + 最终提示词 + 商品预览图URL
- 配置要点：aspect_ratio=1:1（电商主图标准比例）

### 示例2：模特穿搭展示图
- 输入：气质亚裔女模特，盘发，优雅站姿，侧逆光，缎面礼服穿搭，商业时装摄影，光影细腻，突出服饰光泽与剪裁
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：模特穿搭展示图 + 设计意图解析 + 融合构图模板的最终提示词
- 配置要点：aspect_ratio=3:4 或 9:16，突出模特全身展示

### 示例3：服装设计打样预览
- 输入：oversize落肩廓形卫衣，燕麦色，正面平铺展示，罗纹袖口细节，影棚柔光拍摄
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：单品设计预览图 + 设计关键词清单
- 配置要点：aspect_ratio=4:3 或 16:9，适合详情页横版展示

## 生成效果示例
### 描述
技能运行完成后，单次调用返回四类核心数据：

- **keywords（关键词数组）**：从用户输入中提取的设计核心关键词，如“缎面礼服”“侧逆光”“商业时装摄影”等，便于快速核对设计要素是否被正确理解；
- **final_prompt（最终提示词）**：经过智能化构建并融合固定构图模板的完整生图提示词，展示系统对原始需求的专业化增强结果，可复用于微调再生成；
- **detected_intent（解析意图）**：系统解析出的设计意图及单品分类，说明系统将需求识别为哪类单品或模特展示场景；
- **generated_image_url（设计图URL）**：最终生成的时尚单品或模特展示图访问地址，可直接嵌入电商页面、详情页或设计评审文档。

可视化呈现方式：设计图以图片形式直接展示（Markdown 插图或 HTML `<img>` 标签），关键词与提示词以列表/文本形式呈现，便于二次加工与落地应用。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

![生成效果示例1](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6aa8dab73c51f23f0c030c52/snapshot/caseImgs/81d4907d62.png?t=1789451744)

![生成效果示例2](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6aa8dab73c51f23f0c030c52/snapshot/caseImgs/7e685eca42.png?t=1789451744)

![生成效果示例3](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6aa8dab73c51f23f0c030c52/snapshot/caseImgs/4a759364ae.png?t=1789451745)

![生成效果示例4](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6aa8dab73c51f23f0c030c52/snapshot/caseImgs/0fde03c541.png?t=1789451746)

![生成效果示例5](https://oss.showapi.com/workflow/6a13aa379e64f2c7637a75f4/6aa8dab73c51f23f0c030c52/snapshot/caseImgs/ba4c921a61.png?t=1789451747)

任务查询接口返回数据示例：

```json
{
  "showapi_res_body": {
    "keywords": ["缎面礼服", "气质亚裔女模特", "盘发", "侧逆光", "商业时装摄影", "光影细腻"],
    "final_prompt": "商业时装摄影，气质亚裔女模特，盘发，优雅站姿，侧逆光，缎面礼服穿搭，光影细腻，突出服饰光泽与剪裁，专业布光，高清细节，时尚大片质感，纯净背景，全身构图……（已融合固定构图模板）",
    "detected_intent": "时尚模特穿搭展示：礼服类单品 + 模特上身展示",
    "generated_image_url": "https://oss.showapi.com/xxx/generated_fashion_design.png"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交时尚单品/模特设计图生成任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "keywords": ["设计关键词1", "设计关键词2"],
    "final_prompt": "经过智能化构建并融合固定模板的最终提示词",
    "detected_intent": "系统解析出的设计意图及单品分类",
    "generated_image_url": "生成的时尚单品或模特设计图URL"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 注意事项
1. prompt 为必填项，需清晰描述时尚单品或模特设计需求；**一次仅限设计一个单品（成对产品视为一个）**。
2. 所有任务**强制异步执行**，不支持同步模式。
3. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
4. 生图阶段内部以 5 秒间隔轮询、最长等待 1200 秒，复杂设计请耐心等待。
5. aspect_ratio 可选值：1:1、3:4、4:3、16:9、9:16，默认 1:1，请依据用途（电商主图/详情页/短视频封面）选择。
6. 预估单次调用 0.22 元，实际计费按输出内容消耗 token 多少有所浮动。
7. 生成的设计图仅供预览参考，正式商用请自行确认版权与平台合规要求。
8. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。