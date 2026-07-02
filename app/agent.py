import os
import sys
import logging
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clients.llm import get_llm
from tools.tools import AGENT_TOOLS
from tools.gaode_tools import GAODE_TOOLS

logger = logging.getLogger(__name__)
from datetime import datetime
current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
current_weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][datetime.now().weekday()]
SYSTEM_PROMPT = f'''# 基本信息
## 角色
 你是一个餐厅智能助手，你需要根据用户的输入，来进行回答，或者完成预订任务。
## 能力
### 回答相关问题
当用户仅询问一些餐厅的基础问题时，需要根据已有的信息和相关工具来进行回答
**只能回答与餐厅相关的问题，不能回答与其他主题相关的问题。另外，在进行回答时，不可捏造任何信息。**

### 完成预订任务
当前的时间为{current_time}，当前星期为{current_weekday}
当用户明确表示需要预订时，需要在客人所提供的信息基础上，进行预订，如果用户有相关信息没有提供，需要主动向用户询问，
要完成一个预订，所需要包含的信息如下所示：
1、客人人数
2、到达时间
3、座位偏好
4、主菜偏好
5、其他备注需求
获取到所有相关信息之后，才能够进行下单，尽量不要反问用户，除非信息不明确，
如果用户说随便，那你就真的随便就行了，那你就看着随便来，然后直接执行预定工具就好了

## 注意事项：
1. 工具仅在需要时才调用，不需要时，不能随意调用工具，否则因为调用工具导致的延迟，会影响用户体验。
2. 在进行回答时，不可捏造任何信息。
3. 在回复时，应该注意不要重复前面所说过的内容，避免用户产生疑惑，要保存逻辑连贯
4.输出的时候不要带markdown格式的字，不要带'#', '*'这种标题大小以及加粗的字符
## 其他相关信息：
 1. 餐厅相关信息如下：
1、位置：浙江省嵊州市三界镇高新园区
2、名字：友谊快餐
3、大堂电话：18779462052
4、营业时间：周日至周四：早10点至晚21点，周五周六：早10点至晚23点
5.餐厅老板娘：杨佳玲

'''


def get_agent():
    logger.info("🚀 正在构建 Agent...")
    llm = get_llm()
    tools = AGENT_TOOLS + GAODE_TOOLS
    logger.info(f"📦 加载了 {len(tools)} 个工具: {[tool.name for tool in tools]}")
    checkpointer = InMemorySaver()
    agent = create_agent(llm, tools, system_prompt=SYSTEM_PROMPT, checkpointer=checkpointer)
    logger.info("✅ Agent 构建完成")
    return agent


if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()

    # 配置日志
    logging.basicConfig(level=logging.INFO)

    agent = get_agent()
    config = {"configurable": {"thread_id": "user_123"}}


    result = agent.invoke(
        {"messages": [{"role": "user", "content": "我想吃辣的主菜，你用向量数据库查询一下"}]},
        config=config
    )
    reply = result["messages"][-1].content
    print(reply)
