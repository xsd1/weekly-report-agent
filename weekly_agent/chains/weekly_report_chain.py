from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain.llms import OpenAI


def create_weekly_report_chain(api_key: str, model: str = "gpt-4"):
    llm = OpenAI(api_key=api_key, model=model)
    prompt = PromptTemplate(
        input_variables=["start_date", "end_date", "items", "notes"],
        template=(
            "时间范围：{start_date} ~ {end_date}\n"
            "以下是本期收集到的结构化工作项数据：\n{items}\n\n"
            "补充备注（可能为空）：\n{notes}\n\n"
            "请基于上述信息生成一份团队周报，要求："
            "用中文，结构清晰，包含整体进展、主要项目进展、问题与风险、下周计划四个部分，"
            "不要捏造不存在的项目或数据。"
        ),
    )
    return LLMChain(llm=llm, prompt=prompt)


def generate_weekly_report(chain: LLMChain, context: dict) -> str:
    items_text = "\n".join(
        f"- {item['id']}: {item['title']} ({item['type']}, {item['project']})"
        for item in context["items"]
    )
    notes_text = "\n".join(f"- {note}" for note in context["notes"])
    return chain.run(
        start_date=context["start_date"],
        end_date=context["end_date"],
        items=items_text,
        notes=notes_text,
    )