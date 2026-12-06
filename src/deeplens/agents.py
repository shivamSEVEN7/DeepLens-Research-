from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from deeplens.tools import web_search, scrape_url

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", timeout=120, max_retries=3)


def build_search_agent():
    return create_agent(model=llm, tools=[web_search])


def build_reader_agent():
    return create_agent(model=llm, tools=[scrape_url])


writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Previous draft (if any):
{previous_report}

Reviewer feedback to address (if any):
{feedback}

If there is a previous draft and feedback, produce an improved version that fixes
every point in the feedback. If both say "None", write the first draft.

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional."""),
])

writer_chain = writer_prompt | llm | StrOutputParser()


class CriticVerdict(BaseModel):
    score: int = Field(description="Overall quality score from 1 (poor) to 10 (excellent)")
    strengths: list[str] = Field(description="What the report does well")
    improvements: list[str] = Field(description="Specific, actionable things to improve")
    verdict: str = Field(description="One-line overall verdict")


critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest, strict and specific."),
    ("human", """Review the research report below and evaluate it strictly.

Report:
{report}"""),
])

critic_chain = critic_prompt | llm.with_structured_output(CriticVerdict)