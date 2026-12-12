
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

# Initialize Groq model
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    max_tokens=None,
    reasoning_format="parsed",
    max_retries=2
)

# Dynamic prompt
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a helpful AI assistant.

        Follow these instructions:
        {instruction}
        """
    ),
    (
        "human",
        "{question}"
    )
])

# Output parser
output_parser = StrOutputParser()

# Create LCEL chain
chain = prompt | llm | output_parser


# Dynamic input
# instruction = "You are a Python tutor. Explain concepts in simple words with examples."

# question = "What is Python?"

# result = chain.invoke({
#     "instruction": instruction,
#     "question": question
# })



#Multiple question 
instruction = ""
questions = [
    "What is Python?",
    "Calculate 25% of 840.",
    "Explain Django ORM.",
    "Write a palindrome function.",
    "What is the difference between SQL and NoSQL?"
]

for question in questions:
    response = llm.invoke([
        ("system", "You are a helpful assistant."),
        ("human", question)
    ])

    print(response.content)


