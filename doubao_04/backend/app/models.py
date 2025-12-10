from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base

class SmsPlatform(Base):
    __tablename__ = "sms_platforms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False, unique=True, index=True)
    api_url = Column(String(200), nullable=False)
    api_key = Column(String(100), nullable=False)
    status = Column(Integer, nullable=False, default=1)
    create_time = Column(DateTime(timezone=True), server_default=func.now())
    update_time = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<SmsPlatform(id={self.id}, name={self.name}, status={self.status})>"


# 系统管理相关模型

class User(Base):
    __tablename__ = "sys_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), nullable=False, unique=True, index=True)
    nickname = Column(String(50), nullable=False)
    email = Column(String(100), nullable=True, unique=True)
    phone = Column(String(20), nullable=True)
    password = Column(String(200), nullable=False)
    avatar = Column(String(200), nullable=True)
    status = Column(Integer, nullable=False, default=1)
    is_superuser = Column(Boolean, nullable=False, default=False)
    create_time = Column(DateTime(timezone=True), server_default=func.now())
    update_time = Column(DateTime(timezone=True), onupdate=func.now())

    roles = relationship("Role", secondary="sys_user_roles", back_populates="users")

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, nickname={self.nickname})>"


class Role(Base):
    __tablename__ = "sys_roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False, unique=True, index=True)
    code = Column(String(50), nullable=False, unique=True, index=True)
    description = Column(String(200), nullable=True)
    status = Column(Integer, nullable=False, default=1)
    create_time = Column(DateTime(timezone=True), server_default=func.now())
    update_time = Column(DateTime(timezone=True), onupdate=func.now())

    users = relationship("User", secondary="sys_user_roles", back_populates="roles")
    menus = relationship("Menu", secondary="sys_role_menus", back_populates="roles")

    def __repr__(self):
        return f"<Role(id={self.id}, name={self.name}, code={self.code})>"


class Menu(Base):
    __tablename__ = "sys_menus"

    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(Integer, default=0, comment="父菜单ID")
    name = Column(String(50), nullable=False, index=True)
    path = Column(String(200), nullable=True)
    component = Column(String(200), nullable=True)
    redirect = Column(String(200), nullable=True)
    icon = Column(String(100), nullable=True)
    sort = Column(Integer, default=0, comment="排序")
    type = Column(Integer, nullable=False, comment="菜单类型：0-目录，1-菜单，2-按钮")
    permission = Column(String(100), nullable=True, comment="权限标识")
    status = Column(Integer, nullable=False, default=1)
    is_visible = Column(Boolean, nullable=False, default=True, comment="是否可见")
    keep_alive = Column(Boolean, nullable=False, default=False, comment="是否缓存")
    create_time = Column(DateTime(timezone=True), server_default=func.now())
    update_time = Column(DateTime(timezone=True), onupdate=func.now())

    roles = relationship("Role", secondary="sys_role_menus", back_populates="menus")

    def __repr__(self):
        return f"<Menu(id={self.id}, name={self.name}, path={self.path})>"


class UserRole(Base):
    __tablename__ = "sys_user_roles"

    user_id = Column(Integer, ForeignKey("sys_users.id"), primary_key=True)
    role_id = Column(Integer, ForeignKey("sys_roles.id"), primary_key=True)


class RoleMenu(Base):
    __tablename__ = "sys_role_menus"

    role_id = Column(Integer, ForeignKey("sys_roles.id"), primary_key=True)
    menu_id = Column(Integer, ForeignKey("sys_menus.id"), primary_key=True)
