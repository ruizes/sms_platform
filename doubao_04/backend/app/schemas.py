from pydantic import BaseModel, Field, HttpUrl, EmailStr
from typing import Optional, List
from datetime import datetime

class SmsPlatformBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50, description="平台名称")
    api_url: HttpUrl = Field(..., description="API地址")
    api_key: str = Field(..., description="API密钥")
    status: int = Field(1, ge=0, le=1, description="状态：0-禁用，1-启用")

class SmsPlatformCreate(SmsPlatformBase):
    pass

class SmsPlatformUpdate(SmsPlatformBase):
    name: Optional[str] = Field(None, min_length=2, max_length=50, description="平台名称")
    api_url: Optional[HttpUrl] = Field(None, description="API地址")
    api_key: Optional[str] = Field(None, description="API密钥")
    status: Optional[int] = Field(None, ge=0, le=1, description="状态：0-禁用，1-启用")

class SmsPlatformResponse(SmsPlatformBase):
    id: int = Field(..., description="平台ID")
    create_time: datetime = Field(..., description="创建时间")
    update_time: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        orm_mode = True

class SmsPlatformListResponse(BaseModel):
    items: list[SmsPlatformResponse] = Field(..., description="平台列表")
    total: int = Field(..., description="总数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页大小")


# 系统管理相关Schema

# 角色相关
class RoleBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50, description="角色名称")
    code: str = Field(..., min_length=2, max_length=50, description="角色编码")
    description: Optional[str] = Field(None, max_length=200, description="角色描述")
    status: int = Field(1, ge=0, le=1, description="状态：0-禁用，1-启用")
    sort: int = Field(0, ge=0, description="排序号")

class RoleCreate(RoleBase):
    pass

class RoleUpdate(RoleBase):
    name: Optional[str] = Field(None, min_length=2, max_length=50, description="角色名称")
    code: Optional[str] = Field(None, min_length=2, max_length=50, description="角色编码")
    description: Optional[str] = Field(None, max_length=200, description="角色描述")
    status: Optional[int] = Field(None, ge=0, le=1, description="状态：0-禁用，1-启用")
    sort: Optional[int] = Field(None, ge=0, description="排序号")

class RoleResponse(RoleBase):
    id: int = Field(..., description="角色ID")
    create_time: datetime = Field(..., description="创建时间")
    update_time: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        orm_mode = True

class RoleListResponse(BaseModel):
    items: list[RoleResponse] = Field(..., description="角色列表")
    total: int = Field(..., description="总数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页大小")

# 菜单相关
class MenuBase(BaseModel):
    parent_id: int = Field(0, ge=0, description="父菜单ID")
    name: str = Field(..., min_length=1, max_length=50, description="菜单名称")
    path: Optional[str] = Field(None, max_length=200, description="路由地址")
    component: Optional[str] = Field(None, max_length=200, description="组件路径")
    perms: Optional[str] = Field(None, max_length=100, description="权限标识")
    type: int = Field(..., ge=0, le=2, description="菜单类型：0-目录，1-菜单，2-按钮")
    icon: Optional[str] = Field(None, max_length=100, description="菜单图标")
    sort: int = Field(0, ge=0, description="排序号")
    visible: int = Field(1, ge=0, le=1, description="是否可见：0-隐藏，1-显示")
    keep_alive: int = Field(0, ge=0, le=1, description="是否缓存：0-不缓存，1-缓存")
    frame_src: Optional[str] = Field(None, max_length=200, description="内嵌iframe地址")
    is_frame: int = Field(1, ge=0, le=1, description="是否外链：0-否，1-是")

class MenuCreate(MenuBase):
    pass

class MenuUpdate(MenuBase):
    name: Optional[str] = Field(None, min_length=1, max_length=50, description="菜单名称")
    type: Optional[int] = Field(None, ge=0, le=2, description="菜单类型：0-目录，1-菜单，2-按钮")

class MenuResponse(MenuBase):
    id: int = Field(..., description="菜单ID")
    create_time: datetime = Field(..., description="创建时间")
    update_time: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        orm_mode = True

# 用户相关
class UserBase(BaseModel):
    username: str = Field(..., min_length=2, max_length=50, description="用户名")
    nickname: str = Field(..., min_length=2, max_length=50, description="昵称")
    email: Optional[EmailStr] = Field(None, description="邮箱")
    phone: Optional[str] = Field(None, max_length=20, description="手机号")
    avatar: Optional[str] = Field(None, max_length=255, description="头像地址")
    status: int = Field(1, ge=0, le=1, description="状态：0-禁用，1-启用")

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=20, description="密码")

class UserUpdate(UserBase):
    username: Optional[str] = Field(None, min_length=2, max_length=50, description="用户名")
    nickname: Optional[str] = Field(None, min_length=2, max_length=50, description="昵称")
    password: Optional[str] = Field(None, min_length=6, max_length=20, description="密码")
    status: Optional[int] = Field(None, ge=0, le=1, description="状态：0-禁用，1-启用")

class UserResponse(UserBase):
    id: int = Field(..., description="用户ID")
    create_time: datetime = Field(..., description="创建时间")
    update_time: Optional[datetime] = Field(None, description="更新时间")

    class Config:
        orm_mode = True

class UserListResponse(BaseModel):
    items: list[UserResponse] = Field(..., description="用户列表")
    total: int = Field(..., description="总数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页大小")

# 角色菜单关系
class RoleMenuAssign(BaseModel):
    menu_ids: List[int] = Field(..., description="菜单ID列表")

# 角色用户关系
class UserRoleAssign(BaseModel):
    role_ids: List[int] = Field(..., description="角色ID列表")
