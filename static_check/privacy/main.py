import json
import logging
import sys
from pathlib import Path
from typing import Any

# 配置日志输出，方便在 Jenkins Console Log 中查看
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - [MERGE-TOOL] - %(levelname)s - %(message)s", stream=sys.stdout
)


def merge_scan_results(scan_dir: str, output_file: str, metadata: dict[str, Any]) -> None:
    """
    合并指定目录下的扫描结果文件，并添加 CI 元数据。

    Args:
        scan_dir: 扫描结果所在的目录路径 (例如: output)
        output_file: 最终合并后的文件路径 (例如: output/final_result.json)
        metadata: 需要添加到外层的元数据字典 (buildUrl, pipelineUrl, bpiInfo)
    """

    path_obj = Path(scan_dir)

    # 1. 检查目录是否存在
    if not path_obj.exists() or not path_obj.is_dir():
        logging.error(f"扫描目录不存在: {scan_dir}")
        raise FileNotFoundError(f"Directory not found: {scan_dir}")

    # 2. 查找文件 (修正用户提到的 global() 为 glob())
    # 匹配模式: project_name-api-permission.json
    target_files = list(path_obj.glob("*-api-permission.json"))

    if not target_files:
        logging.warning(f"在 {scan_dir} 下未找到匹配 '*-api-permission.json' 的结果文件。")
        # 即使没有结果，也建议生成一个空的结构，避免下游解析报错
        final_data = {**metadata, "scan_results": []}
        _write_json(output_file, final_data)
        return

    logging.info(f"发现 {len(target_files)} 个扫描结果文件，准备合并...")

    merged_results: list[Any] = []

    # 3. 遍历并读取合并
    for file_path in target_files:
        try:
            with open(file_path, encoding="utf-8") as f:
                content = json.load(f)

                # 兼容性处理：工具输出可能是列表，也可能是单个字典对象
                if isinstance(content, list):
                    merged_results.extend(content)
                elif isinstance(content, dict):
                    # 如果单个文件包含多个 key，建议根据实际情况提取核心字段
                    # 这里默认将其作为一个整体追加
                    merged_results.append(content)
                else:
                    logging.warning(f"文件 {file_path.name} 格式不符合预期 (非 list/dict)，跳过。")

        except json.JSONDecodeError:
            logging.error(f"文件 {file_path.name} 不是有效的 JSON，已跳过。")
        except Exception as e:
            logging.error(f"读取文件 {file_path.name} 失败: {e!s}")

    # 4. 组装最终结构
    # 将元数据解包，并添加 merged_results
    # 注意：这里假设扫描结果放在 'scan_results' 字段下，保持结构清晰
    final_payload = {
        "buildUrl": metadata.get("buildUrl", ""),
        "pipelineUrl": metadata.get("pipelineUrl", ""),
        "bpiInfo": metadata.get("bpiInfo", {}),
        "total_files_scanned": len(target_files),
        "total_items": len(merged_results),
        "scan_results": merged_results,  # 这里是合并后的核心数据
    }

    # 5. 写入最终文件
    _write_json(output_file, final_payload)


def _write_json(file_path: str, data: dict[str, Any]) -> None:
    """辅助函数：写入 JSON 文件"""
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logging.info(f"成功生成合并报告: {file_path}")
    except Exception as e:
        logging.error(f"写入最终结果失败: {e!s}")
        raise


# --- 模拟在 CI 流水线中的调用 ---
if __name__ == "__main__":
    # 模拟输入参数 (在 Jenkins 中这些通常来自环境变量或 step 参数)
    output_directory = "./output"
    final_report_path = "./output/merged-api-permission-report.json"

    # 模拟 CI 传入的元数据
    ci_metadata = {
        "buildUrl": "https://jenkins.company.com/job/my-project/1024/",
        "pipelineUrl": "https://gitlab.company.com/group/project/-/pipelines/123456",
        "bpiInfo": {
            "projectName": "shopping-cart-service",
            "triggerUser": "devops_admin",
            "branch": "feature/JIRA-123",
        },
    }

    # 确保输出目录存在（仅为了测试演示，实际环境由扫描步骤创建）
    Path(output_directory).mkdir(exist_ok=True, parents=True)

    # 创建一些假文件用于测试 (可选)
    # create_dummy_files(output_directory)

    # 执行合并
    merge_scan_results(output_directory, final_report_path, ci_metadata)
