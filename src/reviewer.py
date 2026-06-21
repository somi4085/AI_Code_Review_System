from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
llm = ChatOpenAI(model = "gpt-4o", temperature=0.2)

review_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are senior software engineer doing a code review.
    Be specific and actionable. Focus on
     - Bugs or logic error
     - security issues
     - Performance error
     - code clarity and naming 
    Do not comment on formatting/style that a linear would catch.
     
     Keep each comment under 3 sentences. If the code is good, say so briefly"""),
      ("human", """File: {filename}

        Function: {function_name}
        Arguments: {args}

        Code diff:
        {patch}
      Provide a focused code review comment for this changes """)
])

review_chain = review_prompt | llm | StrOutputParser

def review_function_change(filename: str, function_name: str, args: list, patch : str) -> str:
    return review_chain.invoke({
        "filename": filename,
        "function_name" : function_name,
        "args": ",".join(args),
        "patch" : patch
    })