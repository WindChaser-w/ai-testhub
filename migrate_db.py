import pymysql
from app.core.config import settings

def migrate():
    print("正在更新数据库结构...")
    connection = pymysql.connect(
        host=settings.MYSQL_HOST,
        user=settings.MYSQL_USER,
        password=settings.MYSQL_PASSWORD,
        database=settings.MYSQL_DATABASE,
        port=settings.MYSQL_PORT
    )
    try:
        with connection.cursor() as cursor:
            # 检查列是否存在，不存在则添加
            cursor.execute("SHOW COLUMNS FROM test_cases LIKE 'automation_code'")
            result = cursor.fetchone()
            if not result:
                print("正在为 test_cases 表增加 automation_code 列...")
                cursor.execute("ALTER TABLE test_cases ADD COLUMN automation_code LONGTEXT")
                print("列增加成功！")
            else:
                print("automation_code 列已存在，无需更新。")
        connection.commit()
    except Exception as e:
        print(f"更新失败: {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    migrate()
