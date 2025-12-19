"""
扩展管理 API 路由

提供扩展的列表、配置、状态查询等功能
"""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List

from ..manager import extension_manager
from open_webui.utils.auth import get_admin_user, get_verified_user

router = APIRouter(prefix="/api/v1/extensions", tags=["extensions"])

class ExtensionConfigUpdate(BaseModel):
    """扩展配置更新请求"""
    enabled: Optional[bool] = Field(None, description="启用/禁用扩展")
    config: Optional[Dict[str, Any]] = Field(None, description="扩展配置")

class ExtensionTestRequest(BaseModel):
    """扩展测试请求"""
    test_data: Dict[str, Any] = Field(..., description="测试数据")

@router.get("/")
async def list_extensions(user=Depends(get_verified_user)):
    """列出所有扩展及其状态"""
    return {
        "extensions": extension_manager.get_extension_status(),
        "count": len(extension_manager.get_extension_status())
    }

@router.get("/{extension_id}")
async def get_extension(extension_id: str, user=Depends(get_verified_user)):
    """获取扩展详细信息"""
    status = extension_manager.get_extension_status()
    if extension_id not in status:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Extension {extension_id} not found"
        )
    return status[extension_id]

@router.put("/{extension_id}", dependencies=[Depends(get_admin_user)])
async def update_extension(
    extension_id: str,
    update: ExtensionConfigUpdate,
    user=Depends(get_verified_user)
):
    """更新扩展配置（仅管理员）"""
    status = extension_manager.get_extension_status()
    if extension_id not in status:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Extension {extension_id} not found"
        )

    # 更新配置（这里只是返回配置，实际的启用/禁用逻辑需要环境变量或其他机制）
    result = status[extension_id].copy()
    if update.enabled is not None:
        result['enabled'] = update.enabled

    if update.config is not None:
        result['config']['config'].update(update.config)

    return result

@router.post("/{extension_id}/reload", dependencies=[Depends(get_admin_user)])
async def reload_extension(extension_id: str, user=Depends(get_verified_user)):
    """重新加载扩展（仅管理员）"""
    extension_manager.reload_extensions()
    return {"message": f"Extension {extension_id} reloaded"}

@router.post("/reload", dependencies=[Depends(get_admin_user)])
async def reload_all_extensions(user=Depends(get_verified_user)):
    """重新加载所有扩展（仅管理员）"""
    extension_manager.reload_extensions()
    return {"message": "All extensions reloaded"}

@router.get("/{extension_id}/status")
async def get_extension_status(extension_id: str, user=Depends(get_verified_user)):
    """获取扩展运行状态"""
    active_extensions = extension_manager.get_active_extensions()
    for ext in active_extensions:
        if ext.id == extension_id:
            return {
                "extension_id": extension_id,
                "status": "active",
                "priority": ext.priority.value
            }

    return {
        "extension_id": extension_id,
        "status": "inactive",
        "reason": "not_enabled"
    }

class ProcessingOptions(BaseModel):
    """文件处理选项"""
    enable_qwen_analysis: bool = Field(False, description="启用 Qwen 代码分析")
    enable_compression: bool = Field(False, description="启用 LLMLingua 压缩")
    compression_ratio: float = Field(0.5, description="压缩比例", ge=0.1, le=0.9)
    enable_code_execution: bool = Field(False, description="启用代码执行")
    execute_in_sandbox: bool = Field(True, description="沙箱执行")

@router.post("/processing/options")
async def set_processing_options(
    options: ProcessingOptions,
    user=Depends(get_verified_user)
):
    """设置默认处理选项（保存到用户配置）"""
    # TODO: 保存到用户配置
    return {"message": "Processing options updated", "options": options.dict()}
