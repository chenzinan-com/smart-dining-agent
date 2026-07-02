"""
MySQL数据库客户端
只负责连接管理，增删改查使用SQLAlchemy
"""

import os
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Optional

logger = logging.getLogger(__name__)


class MySQLClient:
    """MySQL客户端单例"""

    _instance = None
    _engine = None
    _session_local = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        """创建数据库引擎"""
        if self._engine is None:
            try:
                logger.info("🔌 正在连接MySQL...")
                db_url = (
                    f"mysql+pymysql://{os.getenv('MYSQL_USER', 'root')}:"
                    f"{os.getenv('MYSQL_PASSWORD', '')}@"
                    f"{os.getenv('MYSQL_HOST', 'localhost')}:"
                    f"{os.getenv('MYSQL_PORT', '3306')}/"
                    f"{os.getenv('MYSQL_DATABASE', 'smart_dining')}"
                    f"?charset=utf8mb4"
                )

                self._engine = create_engine(
                    db_url,
                    pool_size=10,
                    max_overflow=20,
                    pool_pre_ping=True,
                    echo=False,
                )
                self._session_local = sessionmaker(
                    bind=self._engine,
                    autocommit=False,
                    autoflush=False,
                )
                logger.info(
                    f"✅ MySQL连接成功: {os.getenv('MYSQL_HOST', 'localhost')}:{os.getenv('MYSQL_PORT', '3306')}, 数据库: {os.getenv('MYSQL_DATABASE', 'smart_dining')}"
                )
            except Exception as e:
                logger.error(f"❌ MySQL连接失败: {e}")
                raise e
        return self._engine

    def get_engine(self):
        """获取数据库引擎"""
        if self._engine is None:
            logger.debug("📦 获取MySQL引擎 (首次连接)")
            self.connect()
        return self._engine

    def get_session(self) -> Session:
        """获取数据库会话"""
        if self._session_local is None:
            logger.debug("📦 获取MySQL会话 (首次连接)")
            self.connect()
        logger.debug("📦 获取MySQL会话")
        return self._session_local()

    def close(self):
        """关闭数据库连接"""
        if self._engine is not None:
            self._engine.dispose()
            self._engine = None
            self._session_local = None
            logger.info("✅ MySQL连接已关闭")


# 全局单例实例
mysql_client = MySQLClient()


def get_mysql_client() -> MySQLClient:
    """获取MySQL客户端实例的快捷函数"""
    return mysql_client


if __name__ == "__main__":
    from dotenv import load_dotenv
    from sqlalchemy import text

    load_dotenv()

    logging.basicConfig(level=logging.INFO)

    print("=" * 50)
    print("🧪 测试 MySQL 客户端连接")
    print("=" * 50)

    try:
        client = get_mysql_client()
        engine = client.get_engine()

        # 测试连接
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("   ✅ MySQL连接成功!")

        # 显示当前数据库
        with engine.connect() as conn:
            result = conn.execute(text("SELECT DATABASE()"))
            db_name = result.fetchone()[0]
            print(f"   ✅ 当前数据库: {db_name}")

        # 查看表
        with engine.connect() as conn:
            result = conn.execute(text("SHOW TABLES"))
            tables = result.fetchall()
            print(f"   ✅ 已有 {len(tables)} 张表:")
            for row in tables:
                print(f"      - {row[0]}")

    except Exception as e:
        print(f"   ❌ MySQL测试失败: {e}")

    print("\n" + "=" * 50)
    print("✅ 测试完成!")