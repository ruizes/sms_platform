import sys
import traceback

print(f"Python版本: {sys.version}")
print(f"当前路径: {sys.path}")

try:
    print("\n尝试导入sqlalchemy...")
    from sqlalchemy import create_engine
    print("sqlalchemy导入成功")
except Exception as e:
    print("sqlalchemy导入失败:")
    traceback.print_exc()

try:
    print("\n尝试导入passlib...")
    from passlib.context import CryptContext
    print("passlib导入成功")
except Exception as e:
    print("passlib导入失败:")
    traceback.print_exc()

try:
    print("\n尝试导入pydantic...")
    from pydantic import BaseModel
    print("pydantic导入成功")
except Exception as e:
    print("pydantic导入失败:")
    traceback.print_exc()

try:
    print("\n尝试导入fastapi...")
    from fastapi import FastAPI
    print("fastapi导入成功")
except Exception as e:
    print("fastapi导入失败:")
    traceback.print_exc()
