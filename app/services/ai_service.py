import json
import asyncio
from openai import OpenAI
from app.core.config import settings
from app.models.models import Task, TestCase, Document
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
import traceback

class AIService:
    def __init__(self):
        self.client = None
        # 只有当 API Key 不是示例值且不为空时，才初始化 OpenAI 客户端
        if settings.OPENAI_API_KEY and not settings.OPENAI_API_KEY.startswith("sk-xxxx"):
            self.client = OpenAI(
                api_key=settings.OPENAI_API_KEY,
                base_url=settings.OPENAI_BASE_URL
            )

    async def generate_test_cases_task(self, task_id: str, count: int, test_type: str, generate_automation: bool = False):
        db = SessionLocal()
        try:
            task = db.query(Task).filter(Task.id == task_id).first()
            if not task:
                return

            task.status = 'processing'
            task.progress = 10
            db.commit()

            document = db.query(Document).filter(Document.id == task.document_id).first()
            content = document.content_text[:2000]

            # Step 1: Extract requirements
            task.progress = 20
            db.commit()
            
            requirements = await self._extract_requirements(content)
            
            # Step 2: Generate test cases
            task.progress = 40
            db.commit()
            
            cases_data = await self._generate_cases(requirements, count, test_type)
            
            # Step 3: Save cases and generate scripts
            total_cases = len(cases_data)
            if total_cases == 0:
                raise Exception("AI 未能生成有效的测试用例，请检查文档内容或 API 额度。")

            for idx, case in enumerate(cases_data):
                # 更新细化进度 (避免除以0)
                task.progress = 40 + int((idx / total_cases) * 50)
                db.commit()
                
                automation_code = None
                if generate_automation:
                    automation_code = await self._generate_real_selenium(case)
                
                new_case = TestCase(
                    project_id=task.project_id,
                    task_id=task.id,
                    case_id=f"TC-{task.id[:4]}-{idx+1:03d}",
                    title=case.get("title", "Untitled"),
                    precondition=case.get("precondition", ""),
                    steps=case.get("steps", []),
                    expected=case.get("expected", ""),
                    test_type=case.get("test_type", test_type),
                    automation_code=automation_code
                )
                db.add(new_case)
            
            task.status = 'completed'
            task.progress = 100
            db.commit()

        except Exception as e:
            print(f"Error in task {task_id}: {str(e)}")
            traceback.print_exc()
            task.status = 'failed'
            task.error_message = str(e)
            db.commit()
        finally:
            db.close()

    async def generate_single_automation_task(self, task_id: str, case_id: int):
        db = SessionLocal()
        try:
            task = db.query(Task).filter(Task.id == task_id).first()
            if not task: return
            
            task.status = 'processing'
            task.progress = 20
            db.commit()

            test_case = db.query(TestCase).filter(TestCase.id == case_id).first()
            if not test_case: return

            case_dict = {
                "title": test_case.title,
                "steps": test_case.steps
            }

            task.progress = 50
            db.commit()

            automation_code = await self._generate_real_selenium(case_dict)
            
            test_case.automation_code = automation_code
            task.status = 'completed'
            task.progress = 100
            db.commit()
        except Exception as e:
            task.status = 'failed'
            task.error_message = str(e)
            db.commit()
        finally:
            db.close()

    async def _generate_real_selenium(self, case: dict) -> str:
        """调用 AI 真正生成 Selenium 脚本"""
        if not self.client:
            return self._generate_mock_selenium(case)

        prompt = f"""你是一个资深的自动化测试工程师。请根据以下测试用例生成专业的 Python + Selenium 自动化测试脚本：

标题：{case['title']}
步骤：
{chr(10).join([f"{i+1}. {s}" for i, s in enumerate(case['steps'])])}

要求：
1. 使用 Pytest 框架编写测试类
2. 使用 Selenium 4 语法和 ChromeOptions
3. 包含详细的注释说明
4. 包含 Setup 和 Teardown 方法
5. 包含显式等待 (WebDriverWait) 的示例
6. 结构清晰，符合 PEP8 规范

请直接输出完整的 Python 代码，不要有其他解释文字："""

        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.client.chat.completions.create(
                    model=settings.AI_MODEL,
                    messages=[{"role": "user", "content": prompt}]
                )
            )
            return response.choices[0].message.content
        except:
            return self._generate_mock_selenium(case)

    async def _extract_requirements(self, content: str) -> str:
        if not self.client:
            # Mock data
            await asyncio.sleep(1)
            return "- 用户可以注册账号\n- 用户可以用手机号登录"

        prompt = f"""你是一个资深的软件测试工程师。请从以下需求文档中提取所有功能需求点：

{content}

请以列表形式输出，每个需求点用一句话概括，格式如：
- 用户可以注册账号
- 用户可以用手机号登录"""

        # 使用 run_in_executor 防止阻塞异步事件循环
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None, 
            lambda: self.client.chat.completions.create(
                model=settings.AI_MODEL,
                messages=[{"role": "user", "content": prompt}]
            )
        )
        return response.choices[0].message.content

    async def _generate_cases(self, requirements: str, count: int, test_type: str) -> list:
        if not self.client:
            # Mock data
            await asyncio.sleep(2)
            return [
                {
                    "title": "验证正确用户名密码登录成功",
                    "precondition": "用户已注册",
                    "steps": ["打开登录页", "输入用户名", "输入密码", "点击登录"],
                    "expected": "登录成功",
                    "test_type": "function"
                }
            ] * count

        prompt = f"""你是一个资深的软件测试工程师。请根据以下需求点生成测试用例：

需求点：
{requirements}

要求：
1. 生成{count}条用例
2. 测试类型包括：{test_type}
3. 每条用例包含：用例标题、前置条件、测试步骤、预期结果、测试类型
4. 步骤用数字列表

请直接输出JSON数组，不要有其他文字：
[
  {{
    "title": "验证正确用户名密码登录成功",
    "precondition": "用户已注册",
    "steps": ["打开登录页", "输入用户名", "输入密码", "点击登录"],
    "expected": "登录成功",
    "test_type": "function"
  }}
]"""

        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.client.chat.completions.create(
                model=settings.AI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"} if "gpt-4" in settings.OPENAI_API_KEY or "deepseek" in settings.AI_MODEL else None
            )
        )
        
        content = response.choices[0].message.content
        # Basic cleanup if not using json_mode
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        
        try:
            data = json.loads(content)
            if isinstance(data, dict) and "test_cases" in data:
                return data["test_cases"]
            return data
        except:
            return []

    def _generate_mock_selenium(self, case: dict) -> str:
        """根据测试用例生成 Selenium 脚本代码"""
        title = case.get("title", "")
        steps = case.get("steps", [])
        
        code = f"""# Selenium UI 自动化脚本: {title}
from selenium import webdriver
from selenium.webdriver.common.by import By
import time

driver = webdriver.Chrome()
driver.maximize_window()

try:
    # 步骤 1: 访问页面
    # driver.get("http://your-app-url.com")
    
"""
        for i, step in enumerate(steps):
            code += f"    # 步骤 {i+2}: {step}\n    # driver.find_element(By.ID, \"element_id\").click()\n    time.sleep(1)\n"
            
        code += """
    print("测试通过！")
except Exception as e:
    print(f"测试失败: {e}")
finally:
    driver.quit()
"""
        return code

ai_service = AIService()
