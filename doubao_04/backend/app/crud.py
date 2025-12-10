from sqlalchemy.orm import Session
from passlib.context import CryptContext
from .models import SmsPlatform, User, Role, Menu, UserRole, RoleMenu
from .schemas import (
    SmsPlatformCreate, SmsPlatformUpdate,
    UserCreate, UserUpdate,
    RoleCreate, RoleUpdate,
    MenuCreate, MenuUpdate,
    RoleMenuAssign, UserRoleAssign
)

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str):
    """加密密码"""
    return pwd_context.hash(password)


# 短信平台CRUD
def get_sms_platform(db: Session, platform_id: int):
    """根据ID获取短信平台"""
    return db.query(SmsPlatform).filter(SmsPlatform.id == platform_id).first()

def get_sms_platform_by_name(db: Session, name: str):
    """根据名称获取短信平台"""
    return db.query(SmsPlatform).filter(SmsPlatform.name == name).first()

def get_sms_platforms(
    db: Session,
    name: str = None,
    status: int = None,
    page: int = 1,
    page_size: int = 10
):
    """获取短信平台列表（支持分页和搜索）"""
    query = db.query(SmsPlatform)

    # 搜索条件
    if name:
        query = query.filter(SmsPlatform.name.contains(name))
    if status is not None:
        query = query.filter(SmsPlatform.status == status)

    # 分页
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return items, total

def create_sms_platform(db: Session, platform: SmsPlatformCreate):
    """创建短信平台"""
    db_platform = SmsPlatform(
        name=platform.name,
        api_url=str(platform.api_url),
        api_key=platform.api_key,
        status=platform.status
    )
    db.add(db_platform)
    db.commit()
    db.refresh(db_platform)
    return db_platform

def update_sms_platform(
    db: Session,
    db_platform: SmsPlatform,
    platform_update: SmsPlatformUpdate
):
    """更新短信平台"""
    update_data = platform_update.dict(exclude_unset=True)

    # 转换api_url类型
    if "api_url" in update_data:
        update_data["api_url"] = str(update_data["api_url"])

    for field, value in update_data.items():
        setattr(db_platform, field, value)

    db.commit()
    db.refresh(db_platform)
    return db_platform

def delete_sms_platform(db: Session, db_platform: SmsPlatform):
    """删除短信平台"""
    db.delete(db_platform)
    db.commit()
    return db_platform


# 用户CRUD
def get_user(db: Session, user_id: int):
    """根据ID获取用户"""
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    """根据用户名获取用户"""
    return db.query(User).filter(User.username == username).first()

def get_users(
    db: Session,
    username: str = None,
    nickname: str = None,
    status: int = None,
    page: int = 1,
    page_size: int = 10
):
    """获取用户列表（支持分页和搜索）"""
    query = db.query(User)

    # 搜索条件
    if username:
        query = query.filter(User.username.contains(username))
    if nickname:
        query = query.filter(User.nickname.contains(nickname))
    if status is not None:
        query = query.filter(User.status == status)

    # 分页
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return items, total

def create_user(db: Session, user: UserCreate):
    """创建用户"""
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        nickname=user.nickname,
        password=hashed_password,
        email=user.email,
        phone=user.phone,
        avatar=user.avatar,
        status=user.status
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(
    db: Session,
    db_user: User,
    user_update: UserUpdate
):
    """更新用户"""
    update_data = user_update.dict(exclude_unset=True)

    # 处理密码加密
    if "password" in update_data:
        update_data["password"] = get_password_hash(update_data["password"])

    for field, value in update_data.items():
        setattr(db_user, field, value)

    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, db_user: User):
    """删除用户"""
    db.delete(db_user)
    db.commit()
    return db_user


# 角色CRUD
def get_role(db: Session, role_id: int):
    """根据ID获取角色"""
    return db.query(Role).filter(Role.id == role_id).first()

def get_role_by_name(db: Session, name: str):
    """根据名称获取角色"""
    return db.query(Role).filter(Role.name == name).first()

def get_role_by_code(db: Session, code: str):
    """根据编码获取角色"""
    return db.query(Role).filter(Role.code == code).first()

def get_roles(
    db: Session,
    name: str = None,
    code: str = None,
    status: int = None,
    page: int = 1,
    page_size: int = 10
):
    """获取角色列表（支持分页和搜索）"""
    query = db.query(Role)

    # 搜索条件
    if name:
        query = query.filter(Role.name.contains(name))
    if code:
        query = query.filter(Role.code.contains(code))
    if status is not None:
        query = query.filter(Role.status == status)

    # 分页
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return items, total

def create_role(db: Session, role: RoleCreate):
    """创建角色"""
    db_role = Role(
        name=role.name,
        code=role.code,
        description=role.description,
        status=role.status,
        sort=role.sort
    )
    db.add(db_role)
    db.commit()
    db.refresh(db_role)
    return db_role

def update_role(
    db: Session,
    db_role: Role,
    role_update: RoleUpdate
):
    """更新角色"""
    update_data = role_update.dict(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_role, field, value)

    db.commit()
    db.refresh(db_role)
    return db_role

def delete_role(db: Session, db_role: Role):
    """删除角色"""
    db.delete(db_role)
    db.commit()
    return db_role


# 菜单CRUD
def get_menu(db: Session, menu_id: int):
    """根据ID获取菜单"""
    return db.query(Menu).filter(Menu.id == menu_id).first()

def get_menus(
    db: Session,
    name: str = None,
    type: int = None,
    visible: int = None,
    page: int = 1,
    page_size: int = 10
):
    """获取菜单列表（支持分页和搜索）"""
    query = db.query(Menu)

    # 搜索条件
    if name:
        query = query.filter(Menu.name.contains(name))
    if type is not None:
        query = query.filter(Menu.type == type)
    if visible is not None:
        query = query.filter(Menu.visible == visible)

    # 分页
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return items, total

def get_menu_tree(db: Session):
    """获取菜单树形结构"""
    menus = db.query(Menu).order_by(Menu.sort).all()
    
    # 构建树形结构
    def build_tree(menus, parent_id=0):
        tree = []
        for menu in menus:
            if menu.parent_id == parent_id:
                children = build_tree(menus, menu.id)
                if children:
                    menu.children = children
                tree.append(menu)
        return tree
    
    return build_tree(menus)

def create_menu(db: Session, menu: MenuCreate):
    """创建菜单"""
    db_menu = Menu(
        parent_id=menu.parent_id,
        name=menu.name,
        path=menu.path,
        component=menu.component,
        perms=menu.perms,
        type=menu.type,
        icon=menu.icon,
        sort=menu.sort,
        visible=menu.visible,
        keep_alive=menu.keep_alive,
        frame_src=menu.frame_src,
        is_frame=menu.is_frame
    )
    db.add(db_menu)
    db.commit()
    db.refresh(db_menu)
    return db_menu

def update_menu(
    db: Session,
    db_menu: Menu,
    menu_update: MenuUpdate
):
    """更新菜单"""
    update_data = menu_update.dict(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_menu, field, value)

    db.commit()
    db.refresh(db_menu)
    return db_menu

def delete_menu(db: Session, db_menu: Menu):
    """删除菜单"""
    db.delete(db_menu)
    db.commit()
    return db_menu


# 角色菜单关系管理
def assign_role_menus(db: Session, role_id: int, menu_ids: list[int]):
    """给角色分配菜单"""
    # 先删除现有的角色菜单关系
    db.query(RoleMenu).filter(RoleMenu.role_id == role_id).delete()
    
    # 添加新的角色菜单关系
    for menu_id in menu_ids:
        role_menu = RoleMenu(role_id=role_id, menu_id=menu_id)
        db.add(role_menu)
    
    db.commit()
    return {"message": "菜单分配成功"}

def get_role_menus(db: Session, role_id: int):
    """获取角色已分配的菜单ID列表"""
    role_menus = db.query(RoleMenu).filter(RoleMenu.role_id == role_id).all()
    return [rm.menu_id for rm in role_menus]


# 角色用户关系管理
def assign_user_roles(db: Session, user_id: int, role_ids: list[int]):
    """给用户分配角色"""
    # 先删除现有的用户角色关系
    db.query(UserRole).filter(UserRole.user_id == user_id).delete()
    
    # 添加新的用户角色关系
    for role_id in role_ids:
        user_role = UserRole(user_id=user_id, role_id=role_id)
        db.add(user_role)
    
    db.commit()
    return {"message": "角色分配成功"}

def get_user_roles(db: Session, user_id: int):
    """获取用户已分配的角色ID列表"""
    user_roles = db.query(UserRole).filter(UserRole.user_id == user_id).all()
    return [ur.role_id for ur in user_roles]
