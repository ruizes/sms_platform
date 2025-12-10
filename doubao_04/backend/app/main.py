from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from .database import engine, get_db
from .models import Base
from .schemas import (
    SmsPlatformCreate, SmsPlatformUpdate, SmsPlatformResponse,
    SmsPlatformListResponse,
    UserCreate, UserUpdate, UserResponse, UserListResponse,
    RoleCreate, RoleUpdate, RoleResponse, RoleListResponse,
    MenuCreate, MenuUpdate, MenuResponse,
    RoleMenuAssign, UserRoleAssign
)
from .crud import (
    get_sms_platform, get_sms_platform_by_name, get_sms_platforms,
    create_sms_platform, update_sms_platform, delete_sms_platform,
    get_user, get_user_by_username, get_user_by_email, get_users,
    create_user, update_user, delete_user,
    get_role, get_role_by_name, get_role_by_code, get_roles,
    create_role, update_role, delete_role,
    get_menu, get_menu_by_name, get_menus,
    create_menu, update_menu, delete_menu,
    assign_role_menus, get_role_menus,
    assign_user_roles, get_user_roles
)

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SMS Platform API",
    description="API documentation for SMS Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

@app.get("/")
async def root():
    return {"message": "SMS Platform Backend"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# 短信平台维护接口

@app.get("/sms-platforms", response_model=SmsPlatformListResponse)
async def get_sms_platform_list(
    name: Optional[str] = Query(None, description="平台名称搜索"),
    status: Optional[int] = Query(None, ge=0, le=1, description="状态：0-禁用，1-启用"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页大小"),
    db: Session = Depends(get_db)
):
    """获取短信平台列表（支持分页和搜索）"""
    items, total = get_sms_platforms(db, name, status, page, page_size)
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }

@app.get("/sms-platforms/{platform_id}", response_model=SmsPlatformResponse)
async def get_sms_platform_detail(
    platform_id: int,
    db: Session = Depends(get_db)
):
    """获取短信平台详情"""
    db_platform = get_sms_platform(db, platform_id)
    if not db_platform:
        raise HTTPException(status_code=404, detail="短信平台不存在")
    return db_platform

@app.post("/sms-platforms", response_model=SmsPlatformResponse, status_code=201)
async def create_sms_platform_api(
    platform: SmsPlatformCreate,
    db: Session = Depends(get_db)
):
    """创建短信平台"""
    # 检查平台名称是否已存在
    existing_platform = get_sms_platform_by_name(db, platform.name)
    if existing_platform:
        raise HTTPException(status_code=400, detail="平台名称已存在")

    return create_sms_platform(db, platform)

@app.put("/sms-platforms/{platform_id}", response_model=SmsPlatformResponse)
async def update_sms_platform_api(
    platform_id: int,
    platform_update: SmsPlatformUpdate,
    db: Session = Depends(get_db)
):
    """更新短信平台"""
    db_platform = get_sms_platform(db, platform_id)
    if not db_platform:
        raise HTTPException(status_code=404, detail="短信平台不存在")

    # 如果更新名称，检查是否已存在
    if platform_update.name and platform_update.name != db_platform.name:
        existing_platform = get_sms_platform_by_name(db, platform_update.name)
        if existing_platform:
            raise HTTPException(status_code=400, detail="平台名称已存在")

    return update_sms_platform(db, db_platform, platform_update)

@app.delete("/sms-platforms/{platform_id}", response_model=SmsPlatformResponse)
async def delete_sms_platform_api(
    platform_id: int,
    db: Session = Depends(get_db)
):
    """删除短信平台"""
    db_platform = get_sms_platform(db, platform_id)
    if not db_platform:
        raise HTTPException(status_code=404, detail="短信平台不存在")

    return delete_sms_platform(db, db_platform)


# ------------------------------
# 系统管理API接口
# ------------------------------

# 用户管理接口

@app.get("/users", response_model=UserListResponse)
async def get_user_list(
    username: Optional[str] = Query(None, description="用户名搜索"),
    nickname: Optional[str] = Query(None, description="昵称搜索"),
    status: Optional[int] = Query(None, ge=0, le=1, description="状态：0-禁用，1-启用"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页大小"),
    db: Session = Depends(get_db)
):
    """获取用户列表（支持分页和搜索）"""
    items, total = get_users(db, username, nickname, status, page, page_size)
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user_detail(
    user_id: int,
    db: Session = Depends(get_db)
):
    """获取用户详情"""
    db_user = get_user(db, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return db_user

@app.post("/users", response_model=UserResponse, status_code=201)
async def create_user_api(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    """创建用户"""
    # 检查用户名是否已存在
    existing_user = get_user_by_username(db, user.username)
    if existing_user:
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    # 检查邮箱是否已存在
    if user.email:
        existing_email = get_user_by_email(db, user.email)
        if existing_email:
            raise HTTPException(status_code=400, detail="邮箱已存在")

    return create_user(db, user)

@app.put("/users/{user_id}", response_model=UserResponse)
async def update_user_api(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db)
):
    """更新用户"""
    db_user = get_user(db, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 如果更新用户名，检查是否已存在
    if user_update.username and user_update.username != db_user.username:
        existing_user = get_user_by_username(db, user_update.username)
        if existing_user:
            raise HTTPException(status_code=400, detail="用户名已存在")
    
    # 如果更新邮箱，检查是否已存在
    if user_update.email and user_update.email != db_user.email:
        existing_email = get_user_by_email(db, user_update.email)
        if existing_email:
            raise HTTPException(status_code=400, detail="邮箱已存在")

    return update_user(db, db_user, user_update)

@app.delete("/users/{user_id}", response_model=UserResponse)
async def delete_user_api(
    user_id: int,
    db: Session = Depends(get_db)
):
    """删除用户"""
    db_user = get_user(db, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="用户不存在")

    return delete_user(db, db_user)


# 角色管理接口

@app.get("/roles", response_model=RoleListResponse)
async def get_role_list(
    name: Optional[str] = Query(None, description="角色名称搜索"),
    code: Optional[str] = Query(None, description="角色编码搜索"),
    status: Optional[int] = Query(None, ge=0, le=1, description="状态：0-禁用，1-启用"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页大小"),
    db: Session = Depends(get_db)
):
    """获取角色列表（支持分页和搜索）"""
    items, total = get_roles(db, name, code, status, page, page_size)
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }

@app.get("/roles/{role_id}", response_model=RoleResponse)
async def get_role_detail(
    role_id: int,
    db: Session = Depends(get_db)
):
    """获取角色详情"""
    db_role = get_role(db, role_id)
    if not db_role:
        raise HTTPException(status_code=404, detail="角色不存在")
    return db_role

@app.post("/roles", response_model=RoleResponse, status_code=201)
async def create_role_api(
    role: RoleCreate,
    db: Session = Depends(get_db)
):
    """创建角色"""
    # 检查角色名称是否已存在
    existing_role = get_role_by_name(db, role.name)
    if existing_role:
        raise HTTPException(status_code=400, detail="角色名称已存在")
    
    # 检查角色编码是否已存在
    existing_code = get_role_by_code(db, role.code)
    if existing_code:
        raise HTTPException(status_code=400, detail="角色编码已存在")

    return create_role(db, role)

@app.put("/roles/{role_id}", response_model=RoleResponse)
async def update_role_api(
    role_id: int,
    role_update: RoleUpdate,
    db: Session = Depends(get_db)
):
    """更新角色"""
    db_role = get_role(db, role_id)
    if not db_role:
        raise HTTPException(status_code=404, detail="角色不存在")

    # 如果更新角色名称，检查是否已存在
    if role_update.name and role_update.name != db_role.name:
        existing_role = get_role_by_name(db, role_update.name)
        if existing_role:
            raise HTTPException(status_code=400, detail="角色名称已存在")
    
    # 如果更新角色编码，检查是否已存在
    if role_update.code and role_update.code != db_role.code:
        existing_code = get_role_by_code(db, role_update.code)
        if existing_code:
            raise HTTPException(status_code=400, detail="角色编码已存在")

    return update_role(db, db_role, role_update)

@app.delete("/roles/{role_id}", response_model=RoleResponse)
async def delete_role_api(
    role_id: int,
    db: Session = Depends(get_db)
):
    """删除角色"""
    db_role = get_role(db, role_id)
    if not db_role:
        raise HTTPException(status_code=404, detail="角色不存在")

    return delete_role(db, db_role)


# 菜单管理接口

@app.get("/menus", response_model=List[MenuResponse])
async def get_menu_list(
    name: Optional[str] = Query(None, description="菜单名称搜索"),
    parent_id: Optional[int] = Query(None, description="父菜单ID"),
    type: Optional[int] = Query(None, ge=0, le=2, description="菜单类型：0-目录，1-菜单，2-按钮"),
    status: Optional[int] = Query(None, ge=0, le=1, description="状态：0-禁用，1-启用"),
    db: Session = Depends(get_db)
):
    """获取菜单列表"""
    return get_menus(db, name, parent_id, type, status)

@app.get("/menus/{menu_id}", response_model=MenuResponse)
async def get_menu_detail(
    menu_id: int,
    db: Session = Depends(get_db)
):
    """获取菜单详情"""
    db_menu = get_menu(db, menu_id)
    if not db_menu:
        raise HTTPException(status_code=404, detail="菜单不存在")
    return db_menu

@app.post("/menus", response_model=MenuResponse, status_code=201)
async def create_menu_api(
    menu: MenuCreate,
    db: Session = Depends(get_db)
):
    """创建菜单"""
    # 检查同一父菜单下名称是否已存在
    existing_menu = get_menu_by_name(db, menu.name, menu.parent_id)
    if existing_menu:
        raise HTTPException(status_code=400, detail="同一父菜单下菜单名称已存在")

    return create_menu(db, menu)

@app.put("/menus/{menu_id}", response_model=MenuResponse)
async def update_menu_api(
    menu_id: int,
    menu_update: MenuUpdate,
    db: Session = Depends(get_db)
):
    """更新菜单"""
    db_menu = get_menu(db, menu_id)
    if not db_menu:
        raise HTTPException(status_code=404, detail="菜单不存在")

    # 如果更新菜单名称，检查同一父菜单下是否已存在
    if menu_update.name and menu_update.name != db_menu.name:
        existing_menu = get_menu_by_name(db, menu_update.name, menu_update.parent_id if menu_update.parent_id is not None else db_menu.parent_id)
        if existing_menu:
            raise HTTPException(status_code=400, detail="同一父菜单下菜单名称已存在")

    return update_menu(db, db_menu, menu_update)

@app.delete("/menus/{menu_id}", response_model=MenuResponse)
async def delete_menu_api(
    menu_id: int,
    db: Session = Depends(get_db)
):
    """删除菜单"""
    db_menu = get_menu(db, menu_id)
    if not db_menu:
        raise HTTPException(status_code=404, detail="菜单不存在")

    return delete_menu(db, db_menu)


# 角色菜单关系接口

@app.get("/roles/{role_id}/menus")
async def get_role_menu_api(
    role_id: int,
    db: Session = Depends(get_db)
):
    """获取角色已分配的菜单"""
    db_role = get_role(db, role_id)
    if not db_role:
        raise HTTPException(status_code=404, detail="角色不存在")
    
    menu_ids = get_role_menus(db, role_id)
    return {"menu_ids": menu_ids}

@app.post("/roles/{role_id}/menus")
async def assign_role_menu_api(
    role_id: int,
    role_menu_assign: RoleMenuAssign,
    db: Session = Depends(get_db)
):
    """给角色分配菜单"""
    db_role = get_role(db, role_id)
    if not db_role:
        raise HTTPException(status_code=404, detail="角色不存在")
    
    # 验证菜单是否存在
    for menu_id in role_menu_assign.menu_ids:
        db_menu = get_menu(db, menu_id)
        if not db_menu:
            raise HTTPException(status_code=400, detail=f"菜单ID {menu_id} 不存在")
    
    return assign_role_menus(db, role_id, role_menu_assign.menu_ids)


# 用户角色关系接口

@app.get("/users/{user_id}/roles")
async def get_user_role_api(
    user_id: int,
    db: Session = Depends(get_db)
):
    """获取用户已分配的角色"""
    db_user = get_user(db, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    role_ids = get_user_roles(db, user_id)
    return {"role_ids": role_ids}

@app.post("/users/{user_id}/roles")
async def assign_user_role_api(
    user_id: int,
    user_role_assign: UserRoleAssign,
    db: Session = Depends(get_db)
):
    """给用户分配角色"""
    db_user = get_user(db, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 验证角色是否存在
    for role_id in user_role_assign.role_ids:
        db_role = get_role(db, role_id)
        if not db_role:
            raise HTTPException(status_code=400, detail=f"角色ID {role_id} 不存在")
    
    return assign_user_roles(db, user_id, user_role_assign.role_ids)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
