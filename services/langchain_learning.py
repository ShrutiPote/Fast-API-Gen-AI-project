from unittest import result

from langchain_ollama import ChatOllama

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser




#It defines a PydanticOutputParser that uses the EmployeeInfo model to parse the output of the LLM. It also prints the format instructions for the parser, 
# which can be used to understand how to structure the output for successful parsing.
from langchain_core.output_parsers import PydanticOutputParser

from common_models.models import EmployeeInfo



parser = PydanticOutputParser(
    pydantic_object=EmployeeInfo
)

print(parser.get_format_instructions())


# without LCEL
# llm = ChatOllama(
#     model="llama3.2:latest",
#     temperature=0
# )

# response = llm.invoke("Explain Python in simple words.")

# print(response.content)


# with LCEL


# prompt = PromptTemplate(
#     input_variables=["topic"],
#     template="Explain {topic} in simple words with one example."
# )

# llm = ChatOllama(
#     model="llama3.2:latest",
#     temperature=0
# )

# output_parser = StrOutputParser()

# chain = prompt | llm | output_parser

# # result = chain.invoke({
# #     "topic": "Django REST Framework"
# # })    
# # print(result)
# for chunk in chain.stream({
#     "topic": "Django REST Framework"
# }):
#     print(chunk, end="", flush=True)




#By using templates
# 1. Create PromptTemplate
prompt = PromptTemplate(
    input_variables=["context", "question"],
    template="""
    You are an employee assistant.

    System instruction:
    Answer only using the provided employee information.
    Do not invent skills.

    Employee Information:
    {context}

    Question:
    {question}

    Answer:
    """
)

#ChatPromptTemplate is used to create a structured prompt for the LLM. It takes input variables "context" and "question" and formats them into a template that instructs the model to answer based on the provided employee information without inventing skills.
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an employee skill-matching assistant. Never invent employee skills."),
    ("human", """
    Employee Information:
    {context}

    Question:
    {question}

    Return JSON with employee_name and skills.
    """)
])
# 2. Connect to ChatOllama
llm = ChatOllama(
    model="llama3.2:latest",
    temperature=0
)

# 3. Create output parser
# output_parser = StrOutputParser()

output_parser = JsonOutputParser()

# 4. Create LCEL chain
chain = prompt | llm | output_parser

# 5. Provide employee information and question
result = chain.invoke({
    "context": """
    Rahul is a Python developer.
    He knows Python, Django, Flask, MySQL, and REST APIs.
    He has 2 years of experience.
    Shruti is a Java developer.
    She knows Java, Spring Boot, Hibernate, and PostgreSQL.
    """,
    "question": "Which employees know PostgreSQL?",
    "format_instructions": parser.get_format_instructions()
})

# 6. Print result
print(result)
print(type(result))
print(result.employee_name)
print(result.skills)
