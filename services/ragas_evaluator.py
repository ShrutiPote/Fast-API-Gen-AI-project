from openai import OpenAI
from ragas.llms import llm_factory
from ragas.embeddings import LangchainEmbeddingsWrapper
from langchain_ollama import OllamaEmbeddings
import instructor

# 1. Configure evaluator LLM
client = OpenAI(
    api_key="ollama",
    base_url="http://localhost:11434/v1"
)

evaluator_llm = llm_factory(
    "llama3.2:latest",
    provider="openai",
    client=client,
    mode=instructor.Mode.MD_JSON,
    temperature=0
)

# 2. Configure evaluator embeddings
ollama_embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

evaluator_embeddings = LangchainEmbeddingsWrapper(
    ollama_embeddings
)

if __name__ == "__main__":
    print("LLM evaluator:", evaluator_llm)
    print("Embedding evaluator:", evaluator_embeddings)

import json
from pathlib import Path
from ragas.metrics.collections import Faithfulness

# Load evaluation dataset
dataset_path = Path("documents/ragas_test_dataset.json")

with open(dataset_path, "r", encoding="utf-8") as file:
    evaluation_data = json.load(file)


def evaluate_faithfulness():
    faithfulness_metric = Faithfulness(
        llm=evaluator_llm
    )

    for index, sample in enumerate(evaluation_data, start=1):

        result = faithfulness_metric.score(
            user_input=sample["question"],
            response=sample["answer"],
            retrieved_contexts=sample["contexts"]
        )

        print(f"\nTest Case {index}")
        print("Question:", sample["question"])
        print("Answer:", sample["answer"])
        print("Faithfulness Score:", result.value)


if __name__ == "__main__":
    print("Starting RAGAS evaluation...")
    evaluate_faithfulness()